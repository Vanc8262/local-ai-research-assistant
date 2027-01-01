import { MARKS } from "./answerWords";

/* Finds the numbers of sources in a model's Markdown: [2], [1, 2], [1-3], [1][2] and [[2]]. The rule is that of the app (`cited`
   in assistant/chat/grounding.py), which decides by it whether an answer is from the files. Here the parser says what is
   code or a formula. */

const NUMBER = "[1-9]\\d{0,2}"; // not 0, and not a year
const SPAN = `${NUMBER}(?:\\s*[-–]\\s*${NUMBER})?`;
// Not 1,234.
const SINGLE = `\\[(?![ \\t]*\\d{1,3}(?:,\\d{3})+[ \\t]*\\])[ \\t]*${SPAN}(?:[ \\t]*,[ \\t]*${SPAN})*[ \\t]*\\]`;
// Also in double brackets, as some models write them. Not the text of a link.
const GROUP = new RegExp(`(?:${SINGLE}|\\[[ \\t]*${SINGLE}[ \\t]*\\])(?!\\(|\\]\\()`, "g");
const NUMBERS = new RegExp(`(${NUMBER})(?:\\s*[-–]\\s*(${NUMBER}))?`, "g");
// Any other list of lists, as in data. It is read three deep, so that [[[1]]] is not taken for a [[1]] in brackets.
const NESTED = new RegExp(`(?!${GROUP.source})\\[(?=\\s*\\[)(?:[^[\\]]|\\[(?:[^[\\]]|\\[[^[\\]]*\\])*\\])*\\]`, "g");
const DEFINITION = /^[ \t>]{0,3}\[\d{1,3}\]:(?=[ \t]*<?https?:)/gm;

type Node = {
  type: string;
  value?: string;
  children?: Node[];
  position?: { start: { offset?: number }; end: { offset?: number } };
  data?: object;
};
type Options = {
  text: string; // what is parsed
  sent: number[]; // the numbers that the model was given
  onFound: (cited: number[]) => void;
};

/** A plugin for remark. A number that was sent becomes a <cite>, an element that Markdown never makes itself. */
export function sourceNumbers({ text, sent, onFound }: Options) {
  return (tree: Node) => {
    if (sent.length === 0) return onFound([]);
    const groups = new Map([...withoutCode(text, tree).matchAll(GROUP)].map((found) => [found.index, found[0]]));
    const named = [...groups.values()].flatMap((group) => [...group.matchAll(NUMBERS)])
      .map(([, first, last]) => [Number(first), Number(last ?? first)]);
    onFound(sent.filter((n) => named.some(([first, last]) => first <= n && n <= last)));
    if (groups.size > 0) mark(tree, text, groups, new Set(sent));
  };
}

const blank = (text: string) => "\0".repeat(text.length);
const placeOf = ({ position }: Node) => [position?.start.offset, position?.end.offset] as const;

/** The text with everything blanked that holds no sources, each sign still at its place. */
function withoutCode(text: string, tree: Node): string {
  const parts: string[] = [];
  let done = 0;
  function walk(node: Node) {
    const [start, end] = placeOf(node);
    if (["code", "inlineCode", "formula"].includes(node.type) && start !== undefined && end !== undefined) {
      parts.push(text.slice(done, start), blank(text.slice(start, end)));
      done = end;
    }
    node.children?.forEach(walk);
  }
  walk(tree);
  return (parts.join("") + text.slice(done)).replace(NESTED, blank).replace(DEFINITION, blank);
}

function mark(parent: Node, text: string, groups: Map<number, string>, sent: Set<number>) {
  // Where the numbers' own brackets open: in [[2]], the parser can make a link of the inner ones alone.
  const opens = new Set([...groups].flatMap(([at, group]) => [at, at + group.lastIndexOf("[")]));
  const known = new Set(groups.values()); // once for all texts, as there can be many of both
  function walk(parent: Node) {
    parent.children = joined(parent.children!.map((node) => {
      const [start, end] = placeOf(node);
      if (node.type !== "linkReference" || start === undefined) return node;
      const raw = text.slice(start, end); // the model also wrote "[2]: README.md", as in a list of sources
      return opens.has(start) && raw.replace(GROUP, "") === "" ? { ...node, type: "text", value: raw } : node;
    })).flatMap((node) => {
      if (node.type === "link" || node.type === "linkReference") return [node];
      if (node.type === "text") return split(node, text, groups, known, sent);
      if (node.children) walk(node);
      return [node];
    });
  }
  walk(parent);
}

/** The nodes, with texts that follow each other made one, so that the outer brackets of [[2]] stand with its inner ones. */
function joined(nodes: Node[]): Node[] {
  const out: Node[] = [];
  for (const node of nodes) {
    const last = out.at(-1);
    const [start, end] = placeOf(node);
    if (last?.type === "text" && node.type === "text" && start !== undefined && placeOf(last)[1] === start) {
      out[out.length - 1] = { ...last, value: last.value! + node.value!, position: { start: last.position!.start, end: { offset: end } } };
    } else out.push(node);
  }
  return out;
}

/** The text of a node, cut at its numbers. */
function split(node: Node, text: string, groups: Map<number, string>, known: Set<string>, sent: Set<number>): Node[] {
  const value = node.value!;
  const written = brackets(node, text);
  const nodes: Node[] = [];
  let done = 0;
  const add = (to: number) => { if (to > done) nodes.push({ type: "text", value: value.slice(done, to) }); };
  const next = new RegExp(GROUP);
  let opened = 0; // how many [ stand before `counted`
  let counted = 0;
  for (let found = next.exec(value); found; found = next.exec(value)) {
    const { 0: group, index } = found;
    opened += value.slice(counted, index).split("[").length - 1;
    counted = index;
    const at = written?.[opened];
    if (at === undefined ? !known.has(group) : groups.get(at) !== group) { // as in \[2]
      next.lastIndex = index + 1; // in [\[2]] the inner one counts
      continue;
    }
    const numbers = [...group.matchAll(new RegExp(NUMBER, "g"))];
    if (!numbers.some(([digits]) => sent.has(Number(digits)))) continue;
    const opens = group.lastIndexOf("["); // the outer brackets of [[2]] are not shown
    const closes = group.indexOf("]") + 1;
    add(index);
    const before = nodes.length;
    done = index + opens;
    for (const { 0: digits, index: inside } of numbers) {
      if (!sent.has(Number(digits))) continue;
      const alone = numbers.length === 1;
      const [from, shown] = alone ? [index + opens, group.slice(opens, closes)] : [index + inside, digits];
      add(from);
      nodes.push({ type: "source", data: { hName: "cite", hProperties: { dataSource: Number(digits) },
        hChildren: [{ type: "text", value: shown }] } });
      done = from + shown.length;
    }
    add(index + closes);
    done = index + group.length;
    nodes.push({ type: "sources", data: { hName: "span", hProperties: { className: [MARKS] } }, children: nodes.splice(before) });
  }
  if (nodes.length === 0) return [{ ...node, children: undefined }];
  add(value.length);
  return nodes;
}

/** Where each [ of a text stands in what the model wrote, where a \ or > may stand between. Undefined when that is not
    known: beside an address that was made a link, or with a [ written as &#91;. */
function brackets(node: Node, text: string): number[] | undefined {
  const [start, end] = placeOf(node);
  if (start === undefined || end === undefined) return undefined;
  const found = [...text.slice(start, end).matchAll(/\[/g)].map(({ index }) => start + index);
  return found.length === node.value!.split("[").length - 1 ? found : undefined;
}
