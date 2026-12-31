/* Finds the numbers of sources in a model's Markdown: [2], [1, 2], [1-3] and [1][2]. The rule is that of the app (`cited` in
   assistant/chat/grounding.py), which decides by it whether an answer is from the files. Here the parser says what is code
   or a formula. */

const NUMBER = "[1-9]\\d{0,2}"; // not 0, and not a year
const SPAN = `${NUMBER}(?:\\s*[-–]\\s*${NUMBER})?`;
// Not 1,234 and not the text of a link.
const GROUP = new RegExp(`\\[(?![ \\t]*\\d{1,3}(?:,\\d{3})+[ \\t]*\\])[ \\t]*${SPAN}(?:[ \\t]*,[ \\t]*${SPAN})*[ \\t]*\\](?!\\(|\\]\\()`, "g");
const NUMBERS = new RegExp(`(${NUMBER})(?:\\s*[-–]\\s*(${NUMBER}))?`, "g");
const NESTED = /\[(?=\s*\[)(?:[^[\]]|\[[^[\]]*\])*\]/g; // a list of lists, as in data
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
  parent.children = parent.children!.flatMap((node) => {
    const [start, end] = placeOf(node);
    if (node.type === "linkReference" && start !== undefined) { // the model also wrote "[2]: README.md", as in a list of sources
      const raw = text.slice(start, end);
      if (groups.has(start) && raw.replace(GROUP, "") === "") return split({ ...node, type: "text", value: raw }, text, groups, sent);
    }
    if (node.type === "link" || node.type === "linkReference") return [node];
    if (node.type === "text") return split(node, text, groups, sent);
    if (node.children) mark(node, text, groups, sent);
    return [node];
  });
}

/** The text of a node, cut at its numbers. */
function split(node: Node, text: string, groups: Map<number, string>, sent: Set<number>): Node[] {
  const value = node.value!;
  const written = brackets(node, text);
  const nodes: Node[] = [];
  let done = 0;
  const add = (to: number) => { if (to > done) nodes.push({ type: "text", value: value.slice(done, to) }); };
  for (const { 0: group, index } of value.matchAll(GROUP)) {
    const at = written?.[value.slice(0, index).split("[").length - 1];
    if (at === undefined ? ![...groups.values()].includes(group) : groups.get(at) !== group) continue; // as in \[2]
    const numbers = [...group.matchAll(new RegExp(NUMBER, "g"))];
    for (const { 0: digits, index: inside } of numbers) {
      if (!sent.has(Number(digits))) continue;
      const alone = numbers.length === 1;
      const [from, shown] = alone ? [index, group] : [index + inside, digits];
      add(from);
      nodes.push({ type: "source", data: { hName: "cite", hProperties: { dataSource: Number(digits) },
        hChildren: [{ type: "text", value: shown }] } });
      done = from + shown.length;
    }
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
