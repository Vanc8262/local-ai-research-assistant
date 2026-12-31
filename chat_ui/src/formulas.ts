/* Finds the formulas in a model's Markdown: $a$, $$a$$, \(a\) and \[a\]. This is a part of the parser and not a step before
   it, so code stays code, and Markdown takes no \, _ or * out of a formula. What could also be money or a name is text. */
import type { Extension as TreeExtension } from "mdast-util-from-markdown";
import type { Code, Construct, Effects, Extension, State, TokenizeContext } from "micromark-util-types";
import type { Processor } from "unified";

/** `raw` is all of it as the model wrote it. `tex` is what to draw, or nothing while the end is still missing. */
type Found = { raw: string; tex: string | null; block: boolean };

declare module "micromark-util-types" {
  interface TokenTypeMap {
    formula: "formula";
    formulaData: "formulaData";
  }
  interface Token {
    _formula?: Found;
  }
}

const DOLLAR = 36, BACKTICK = 96, BACKSLASH = 92;
const isLineEnd = (code: Code) => code !== null && code < -2;
const isSpace = (code: Code) => code === -2 || code === -1 || code === 32;
/** Line ends and tabs are numbers below 0, and -1 is only what fills a tab up. */
function letter(code: Code): string {
  if (code === null || code === -1) return "";
  return isLineEnd(code) ? "\n" : code === -2 ? " " : String.fromCharCode(code);
}

/** A plugin for remark. `end` is where the text ends: only there is a formula without its end one that is still being written. */
export function formulas(this: Processor, { end }: { end: number }) {
  const data = this.data() as { micromarkExtensions?: Extension[]; fromMarkdownExtensions?: TreeExtension[] };
  const inLine: Construct = { name: "formula", tokenize: tokenizer(false, end), previous: (code) => !/[$\d]/.test(letter(code)) };
  const escaped: Construct = { name: "formula", tokenize: tokenizer(false, end) };
  // concrete: a line in it that starts with "- " or "> " is no list and no quote.
  const ownLines: Construct = { name: "formula", tokenize: tokenizer(true, end), concrete: true };
  (data.micromarkExtensions ??= []).push({
    text: { [DOLLAR]: inLine, [BACKSLASH]: escaped },
    flow: { [DOLLAR]: ownLines, [BACKSLASH]: ownLines },
  });
  (data.fromMarkdownExtensions ??= []).push(TREE);
}

/** Every try ends at the next opener of its own kind or at an empty line, so many openers without an end stay cheap. */
function tokenizer(ownLines: boolean, end: number) {
  return function (this: TokenizeContext, effects: Effects, ok: State, nok: State): State {
    const context = this;
    let opener = "";
    let closer = "";
    let inside = "";
    let run = 0; // of $
    let inData = false;
    let lineIsEmpty = false;

    return (code) => {
      effects.enter("formula");
      return code === DOLLAR ? dollars(code) : take(code, bracket);
    };

    function take(code: Code, next: State): State {
      if (!inData) effects.enter("formulaData");
      inData = true;
      effects.consume(code);
      return next;
    }
    function leaveData() {
      if (inData) effects.exit("formulaData");
      inData = false;
    }

    function dollars(code: Code): State | undefined {
      if (code === DOLLAR) {
        opener += "$";
        return take(code, dollars);
      }
      closer = opener;
      return opener.length > 2 || (ownLines && opener.length < 2) ? nok(code) : body(code);
    }
    function bracket(code: Code): State | undefined {
      const sign = letter(code);
      if (sign !== "[" && (sign !== "(" || ownLines)) return nok(code);
      opener = `\\${sign}`;
      closer = sign === "[" ? "\\]" : "\\)";
      return take(code, body);
    }

    function body(code: Code): State | undefined {
      if (code === null) return unfinished(code);
      if (code === BACKTICK) return nok(code); // code is stronger
      if (isLineEnd(code)) {
        if (lineIsEmpty) return nok(code);
        if (ownLines && context.interrupt) return ok(code); // enough to know that a paragraph ends here
        leaveData();
        inside += "\n";
        lineIsEmpty = true;
        effects.enter("lineEnding");
        effects.consume(code);
        effects.exit("lineEnding");
        return lineStart;
      }
      if (!isSpace(code)) lineIsEmpty = false;
      if (code === DOLLAR && opener[0] === "$") {
        run = 0;
        return closingDollars(code);
      }
      inside += letter(code);
      return take(code, code === BACKSLASH ? afterBackslash : body);
    }
    function lineStart(code: Code): State | undefined {
      return ownLines && context.parser.lazy[context.now().line] ? nok(code) : body(code);
    }
    function afterBackslash(code: Code): State | undefined {
      const pair = `\\${letter(code)}`;
      if (pair === closer) {
        inside = inside.slice(0, -1);
        return take(code, closed);
      }
      if (pair === opener) return nok(code);
      if (code === null || isLineEnd(code) || code === BACKTICK) return body(code);
      inside += letter(code);
      return take(code, body);
    }
    function closingDollars(code: Code): State | undefined {
      if (code === DOLLAR) {
        run++;
        return take(code, closingDollars);
      }
      if (run === opener.length) return closed(code);
      if (run > opener.length || run > 1) return nok(code);
      inside += "$"; // as in $$\text{if $x$}$$
      return body(code);
    }

    function closed(code: Code): State | undefined {
      if (!isFormula(opener, inside, letter(code))) return nok(code);
      return ownLines ? restOfLine(code) : done(code, inside);
    }
    function restOfLine(code: Code): State | undefined {
      if (isSpace(code)) return take(code, restOfLine);
      return code === null || isLineEnd(code) ? done(code, inside) : nok(code);
    }
    function unfinished(code: Code): State | undefined {
      const isLast = context.now().offset >= end;
      return isLast && (opener !== "$" || /^\S.*(\\[a-z{,;!]|\^|_\{)/is.test(inside)) ? done(code, null) : nok(code);
    }
    function done(code: Code, tex: string | null): State | undefined {
      leaveData();
      const raw = opener + inside + (tex === null ? "" : closer);
      effects.exit("formula")._formula = { raw, tex, block: closer === "$$" || closer === "\\]" };
      return ok(code);
    }
  };
}

/** Words that stand in a formula as they are, when a model forgets the \ before them. */
const MATH_WORDS = /^(log|ln|lg|exp|mod|div|gcd|lcm|sin|cos|tan|max|min|sup|inf|lim|det|dim|deg|arg|ker)$/;
const SHORT_WORDS = /^(to|or|in|at|of|by|is|on|if|an|as|vs|up|us|we|it|so|no)$/i;

function isFormula(opener: string, tex: string, next: string): boolean {
  if (!tex.trim()) return false;
  if (opener === "\\(") return true;
  if (opener === "\\[") return next !== "(" && !/^[\d\s,–-]+$/.test(tex); // [1] is a source, and [a](b) a link
  if (opener === "$") {
    if (/^\s|\s$/.test(tex) || /[\d{]/.test(next)) return false;
    if (/[/:.,;=&|+@-]$/.test(tex) && /\w/.test(next)) return false; // $HOME/$USER
  }
  // $5 for x and y$
  if (!/^[a-z\s,.]+$/i.test(tex) && !(opener === "$" && /^\d/.test(tex))) return true;
  const words = tex.replace(/\\[a-z]+\s*\{[^{}]*\}/gi, " ").split(/\s+/).map((word) => word.replace(/[,.;:!?)]+$/, ""));
  return words.length < 2 || !words.some((word) => SHORT_WORDS.test(word) || (/^[a-z]{3,}$/i.test(word) && !MATH_WORDS.test(word)));
}

const TREE: TreeExtension = {
  enter: {
    formula(token) {
      const found = token._formula!;
      // In a table | ends a cell, so there \| is how to write it.
      const { inTable } = this.data as { inTable?: boolean };
      const asWritten = (text: string) => (inTable ? text.replace(/\\[\\|]/g, (pair) => (pair === "\\|" ? "|" : pair)) : text);
      const value = asWritten(found.raw);
      const hProperties = { dataTex: found.tex === null ? undefined : asWritten(found.tex).trim(), dataBlock: found.block };
      // <var> is an element that Markdown never makes itself. Markdown.tsx draws the formula in its place.
      const node = { type: "formula", value, data: { hName: "var", hProperties, hChildren: [{ type: "text", value }] } };
      this.enter(node as unknown as Parameters<typeof this.enter>[0], token);
    },
  },
  exit: {
    formula(token) {
      this.exit(token);
    },
  },
};
