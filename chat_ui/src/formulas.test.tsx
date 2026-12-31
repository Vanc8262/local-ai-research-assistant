import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import config from "../vite.config";
import { Markdown } from "./Markdown";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

const show = (text: string) => render(<Markdown text={text} />).container;
/** The source of each formula that is drawn, as its MathML has it. */
const drawn = (part: Element) => [...part.querySelectorAll(".katex annotation")].map((source) => source.textContent);
/** The text with a • for each formula. */
function around(part: Element): string {
  const copy = part.cloneNode(true) as Element;
  copy.querySelectorAll(".katex").forEach((formula) => formula.replaceWith("•"));
  return copy.textContent!;
}

test.each([
  ["It takes $O(n \\log n)$ time.", ["O(n \\log n)"], "It takes • time."],
  ["It takes \\(O(n \\log n)\\) time.", ["O(n \\log n)"], "It takes • time."],
  ["So \\[x^2\\] and $$y_1 * y_2$$ hold.", ["x^2", "y_1 * y_2"], "So • and • hold."],
  ["$a_1$, $b_2$: the $n$th, ($x$), \"$y$\".", ["a_1", "b_2", "n", "x", "y"], "•, •: the •th, (•), \"•\"."],
  ["$2 \\times 3$ and $5x$ and $7 \\bmod 3$ and $2 log n$", ["2 \\times 3", "5x", "7 \\bmod 3", "2 log n"], "• and • and • and •"],
  ["$1 \\text{ to } 2$ and $a\\$b$", ["1 \\text{ to } 2", "a\\$b"], "• and •"],
  ["$a +\nb$ goes on", ["a +\nb"], "• goes on"],
  ["It costs 5$, or $n$ dollars.", ["n"], "It costs 5$, or • dollars."],
  ["$5 for $n$ and $x$.", ["n", "x"], "$5 for • and •."],
  ["A 3$\\times$3 grid at 5$\\sigma$.", ["\\times", "\\sigma"], "A 3•3 grid at 5•."],
  ["At 5$^\\circ$C, 10$^{5}$ or 2$_{10}$, for 5$ or 6$.", ["^\\circ", "^{5}", "_{10}"], "At 5•C, 10• or 2•, for 5$ or 6$."],
  ["The $(n-1)$th, $O(n)$s, $a_{i}$th and $n!$ths.", ["(n-1)", "O(n)", "a_{i}", "n!"], "The •th, •s, •th and •ths."],
  ["The result is $$\nx^2\n$$\nand more.", ["x^2"], "The result is •\nand more."],
  ["The result is $$\r\nx^2\r\n$$ and 5$\\pi$.", ["x^2", "\\pi"], "The result is • and 5•."],
  ["- so: $$\n  x\n  $$\n- and", ["x"], "\n• so: •\n• and\n".replace(/• (so|and)/g, "$1")],
  ["> so: $$\n> x\n> $$\n> and", ["x"], "\nso: •\nand\n"],
  ["So $$x$$, and \\[y\\].", ["x,", "y."], "So • and •"],
])("%s has its formulas drawn", (text, sources, rest) => {
  const part = show(text);
  expect(drawn(part)).toEqual(sources);
  expect(around(part)).toBe(rest);
});

test.each([
  "$5 and $10", "it costs $5-$10", "US$20 to US$30", "$1,200", "a lone $ here", "$", "$$", "$$5", "$5 for x and y$", "$5, or 10$ with tax",
  "5$, or 6$ with tax", "between $5 to 10$", "$ x$ and $x $", "$HOME and $PATH", "$HOME/$USER", "$PATH:$HOME", "${HOME}${USER}",
  "from $$ to $$$", "$$ or $$", "$1,200 and 1,300$", "It is $5M, $6M and $7M.", "$x and y$", "a$$$b$$$c", "($5) or ($6)",
  "cp \"$SRC\" \"$DST\"", "\"$HOME\"/\"$USER\"", "'$A','$B'", "$foo->bar($baz)", "$arr[$i]", "($20)/($HOME)", "$5→$x", "$A–$B", "$a*$b",
])("%s is text", (text) => {
  const part = show(text);
  expect(drawn(part)).toEqual([]);
  expect(part.textContent).toBe(text);
});

test("names between bold signs are text", () => {
  const part = show("**$HOME**/**$USER**");
  expect(drawn(part)).toEqual([]);
  expect(part.textContent).toBe("$HOME/$USER");
});

test.each([
  ["a:\n$$\nx\n$$.\nb", "x.", ["a:", "b"]],
  ["a:\n$$\nx\n$$ (1)\nb", "x", ["a:", "(1)", "b"]],
  ["a:\n\\[\nx\n\\], so *it* is\nb", "x,", ["a:", "so it is", "b"]],
  ["costs $$ lots\n$$\nx\n$$", "x", ["costs $$ lots"]],
])("%j is a formula in a frame, with what comes after it", (text, source, lines) => {
  const part = show(text);
  expect(drawn(part.querySelector(".formula-frame")!)).toEqual([source]);
  expect([...part.querySelectorAll("p")].map((line) => line.textContent)).toEqual(lines);
});

test("nothing in code is a formula", () => {
  const part = show("`$PATH` and $HOME and `$x$` and `\\(y\\)` and $5 `a$b`\n\n```sh\n$$\nx\n$$\n\\[y\\]\n```\n\n    $z$");
  expect(drawn(part)).toEqual([]);
  expect([...part.querySelectorAll("code")].map((code) => code.textContent)).toEqual(
    ["$PATH", "$x$", "\\(y\\)", "a$b", "$$\nx\n$$\n\\[y\\]\n", "$z$\n"]);
});

test("what only looks like a formula in brackets is as Markdown has it", () => {
  expect(show("See \\[1\\] and \\[2, 3\\] and \\[a\\](b) and \\\\(c\\\\) and \\[ \\]").textContent)
    .toBe("See [1] and [2, 3] and [a](b) and \\(c\\) and [ ]");
});

test.each([
  ["$$\nx = 1\n$$", "x = 1"],
  ["$$x = 1$$", "x = 1"],
  ["\\[\nx = 1\n\\]", "x = 1"],
  ["\\[ x\n= 1 \\]", "x\n= 1"],
  ["$$\na\n+ b\n- c\n=\n1. d\n$$", "a\n+ b\n- c\n=\n1. d"], // lines that are lists and headings elsewhere
  ["$$\\begin{aligned}\na &= b \\\\[2pt]\nc &= d\n\\end{aligned}$$", "\\begin{aligned}\na &= b \\\\[2pt]\nc &= d\n\\end{aligned}"],
])("%s on its own lines, right between two others, is one formula in a frame", (text, source) => {
  const part = show(`This holds:\n${text}\nand *more*.`);
  expect(drawn(part.querySelector(".formula-frame")!)).toEqual([source]);
  expect([...part.querySelectorAll("p")].map((line) => line.textContent)).toEqual(["This holds:", "and more."]);
  expect(part.querySelector("ul, ol, h3, h4, hr")).toBeNull();
});

test("formulas work in bold, lists, quotes, headings and tables", () => {
  const part = show(["## Cost $h$", "**$O(n \\log n)$** and **time: $b$**", "- first $c$", "- second:", "  $$", "  d", "  + e", "  $$", "- third",
    "", "> a \\(f\\)", "> $$", "> g", "> $$", "", "| Case | Time |", "|---|---|", "| $k$ | $O(n^2)$ |", "| \\(\\|x\\|\\) | $5 |"].join("\n"));
  expect(drawn(part)).toEqual(["h", "O(n \\log n)", "b", "c", "d\n+ e", "f", "g", "k", "O(n^2)", "|x|"]);
  expect(drawn(part.querySelector("strong")!)).toEqual(["O(n \\log n)"]);
  expect(part.querySelectorAll("li")).toHaveLength(3);
  expect(drawn(part.querySelector("blockquote")!)).toEqual(["f", "g"]);
  expect(screen.getAllByRole("cell").map(around)).toEqual(["•", "•", "•", "$5"]);
});

test("a formula that is not finished is its source, and one that is stays as it was drawn", () => {
  const text = "**Done** $a$.\n\nIt is $O(n \\log n)$ or \\(x_1\\,y\\), so\n\n\\[\na\n- b_1 * c * d\n\\]";
  const { container, rerender } = render(<Markdown text="" />);
  const openers: [string, string][] = [["$O", " or"], ["\\(", ", so"], ["\\[", "\n\\]"]];
  let first: Element | null = null;
  let open = 0;
  for (let end = 1; end <= text.length; end++) {
    const part = text.slice(0, end);
    rerender(<Markdown text={part} />);
    first ??= container.querySelector(".katex");
    expect(container.querySelector(".katex")).toBe(first); // not drawn again
    for (const [opener, after] of openers) {
      const from = text.indexOf(opener);
      const closed = text.indexOf(after, from) - (after === "\n\\]" ? -1 : 1);
      if (end < from + 2 || end > closed || (after !== " or" && part.endsWith("\\"))) continue;
      open++;
      expect(container.textContent!.trimEnd().endsWith(part.slice(from).trimEnd()), part).toBe(true);
      expect(container.querySelector("li, em")).toBeNull();
    }
  }
  expect(open).toBeGreaterThan(30);
  expect(drawn(container)).toEqual(["a", "O(n \\log n)", "x_1\\,y", "a\n- b_1 * c * d"]);
});

test("a formula that is never closed takes no more than its paragraph", () => {
  const part = show("$$\na\n\nThen *b* and \\(c.\n\n- *d*");
  expect(drawn(part)).toEqual([]);
  expect([...part.querySelectorAll("em")].map((word) => word.textContent)).toEqual(["b", "d"]);
});

const TENFOLD = (from: string, to: string) => `\\def\\${to}{${`\\${from}`.repeat(10)}}`;

test.each(["$\\frac{a}$", "$$\\nope{x}$$", "\\(a_{b\\)", "$x^2^3$", "$\\href{http://e.test}{a}$", "$\\url{http://e.test}$",
  "$\\href{javascript:alert(1)}{a}$", "$\\includegraphics{http://e.test/x.png}$", "$\\htmlClass{ask-send}{a}$",
  "$\\htmlStyle{color: red}{a}$", "$\\htmlId{root}{a}$", "$\\htmlData{a=b}{a}$", "$\\def\\a{\\a\\a}\\a$", "$\\gdef\\a{x}\\a$",
  `$\\def\\a{b}${TENFOLD("a", "b")}${TENFOLD("b", "c")}${TENFOLD("c", "d")}${TENFOLD("d", "e")}\\e$`,
  `$x^2${"+x".repeat(20000)}$`,
])("%.60s is its source, without a link, an image or an attribute", (text) => {
  const error = vi.spyOn(console, "error");
  const part = show(`A ${text} b`);
  expect(part.textContent).toBe(`A ${text} b`);
  expect(part.querySelectorAll("a, img, .katex, [href], [src], [style], [id], [data-a], .ask-send")).toHaveLength(0);
  expect(error).not.toHaveBeenCalled();
});

const NESTED: [string, string][] = [["\\frac{", "}{y}"], ["\\sqrt{", "}"], ["\\hat{", "}"], ["\\overbrace{", "}^2"], ["{", "}"], ["x^{", "}"], ["x_{", "}"],
  ["\\left(", "\\right)"], ["\\begin{matrix}", "\\end{matrix}"], ["\\large ", ""], ["\\text{", "}"], ["\\boxed{", "}"]];
const nested = ([open, close]: [string, string], times: number) => `$${open.repeat(times)}x${close.repeat(times)}$`;

test.each(NESTED)("%s in itself is drawn a few times deep, and is its source where it could take the browser down", (...pair) => {
  expect(drawn(show(nested(pair, 6)))).toHaveLength(1);
  for (const times of [100, 180, 1000]) {
    expect(show(nested(pair, times)).querySelector(".katex")).toBeNull();
  }
});

test("a long derivation is drawn", () => {
  const line = `x_{1} &= ${"a + ".repeat(14)}b \\\\\n`;
  expect(line.length).toBeGreaterThan(65);
  expect(drawn(show(`$$\n\\begin{aligned}\n${line.repeat(18)}\\end{aligned}\n$$`))).toHaveLength(1);
});

test("a command after a line break in a formula is no command", () => {
  expect(drawn(show("$$\\begin{aligned}a&=b\\\\let c&=d\\\\def\\end{aligned}$$"))).toHaveLength(1);
  expect(drawn(show("$\\verb\\x\\\\def\\a{x}\\a$"))).toEqual([]); // \verb with \ as its quote hides one
});

test("an answer has a limit for all its formulas, and a drawn one stays when more text comes", () => {
  const long = `$x${"+x".repeat(600)}$ and `;
  const { container, rerender } = render(<Markdown text="" />);
  let before = 0;
  for (const times of [1, 5, 40, 80]) {
    rerender(<Markdown text={long.repeat(times)} />);
    const count = container.querySelectorAll(".katex").length;
    expect(count).toBeGreaterThanOrEqual(before);
    expect([...container.querySelectorAll("p > span")].slice(0, count).every((part) => part.querySelector(".katex"))).toBe(true);
    before = count;
  }
  expect(before).toBeGreaterThan(10);
  expect(before).toBeLessThan(40);
  expect(drawn(show("so $O(n)$ ".repeat(500)))).toHaveLength(500);
});

test("a formula has the page's colours only, and a size with a limit", () => {
  const part = show("$\\color{red}a \\textcolor{#f00}{b} \\colorbox{red}{c} \\fcolorbox{red}{blue}{d} \\rule{9999em}{9999em} \\left. x \\leq y \\right)$");
  expect(part.querySelectorAll(".katex")).toHaveLength(1);
  expect(part.querySelector("[mathcolor]:not([mathcolor=black]), [mathbackground]:not([mathbackground=black])")).toBeNull();
  const styles = [...part.querySelectorAll(".katex-html [style]")].map((piece) => piece.getAttribute("style")).join(";");
  expect(styles).not.toMatch(/color: |red|blue|#|(?<![\d.])\d{3,}(\.\d+)?em/);
});

test("no style is set as an attribute, which the page's security policy would block", () => {
  const set = vi.spyOn(Element.prototype, "setAttribute");
  const part = show("$\\vec{v} \\pmb{x} \\boxed{y} \\cancel{z} \\oiint \\overrightarrow{AB}$");
  expect(set.mock.calls.filter(([name]) => name === "style")).toEqual([]);
  expect(part.querySelector("svg")!.style.width).toMatch(/em$/); // the arrow
});

test("openers without an end do not make the page slow", () => {
  const started = performance.now();
  for (const piece of ["\\[ ", "\\( ", "$a ", "$$a ", "\\[\n", "$$\n", "$a \\( \\[ $$ ", "$$ $$ a\n"]) show(piece.repeat(2000));
  for (const run of [40000, 40001]) show(`$${"\\".repeat(run)}$`);
  expect(performance.now() - started).toBeLessThan(4000);
});

test("only the small fonts are shipped", () => {
  type Plugin = { name: string; transform?: (code: string, id: string) => string };
  const plugins = (config as { plugins: unknown[] }).plugins.flat() as Plugin[];
  const css = '@font-face{src:url(a.woff2) format("woff2"),url(a.woff) format("woff"),url(a.ttf) format("truetype")}';
  expect(plugins.find((plugin) => plugin.name === "only-woff2")!.transform!(css, "/katex/dist/katex.min.css"))
    .toBe('@font-face{src:url(a.woff2) format("woff2")}');
});
