import { Component, memo, type ReactNode, useLayoutEffect, useRef } from "react";
import ReactMarkdown, { type Components, type ExtraProps } from "react-markdown";
import remarkGfm from "remark-gfm";
import { Formula } from "./Formula";
import { formulas } from "./formulas";
import { sourceNumbers } from "./sourceNumbers";
import { SourceNumber } from "./Sources";

type Node = NonNullable<ExtraProps["node"]>;

type Props = {
  text: string;
  sent?: string; // the numbers of its sources, as "1 2 3"
  onCited?: (numbers: number[]) => void; // those that the text names
};

/** A model's text, shown without anything that could open or load an address. Parsed again only if it changes. */
export const Markdown = memo(function Markdown({ text: given, sent = "", onCited }: Props) {
  const cited = useRef<number[]>([]);
  useLayoutEffect(() => { if (sent) onCited?.(cited.current); }, [given, sent, onCited]);
  const text = given.replace(/^\uFEFF/, ""); // as the parser does, so its places in the text are right
  return (
    <PlainIfItFails text={text}>
      <ReactMarkdown remarkPlugins={[remarkGfm, [formulas, { text }],
        [sourceNumbers, { text, sent: sent.split(" ").filter(Boolean).map(Number), onFound: (found: number[]) => { cited.current = found; } }]]} components={COMPONENTS}
        urlTransform={asWritten}>{text}</ReactMarkdown>
    </PlainIfItFails>
  );
});

const asWritten = (url: string) => url; // no address is ever used, so also the odd ones can be read

const COMPONENTS: Components = {
  a: ({ node, href = "", children }) => {
    if (node?.properties.dataFootnoteBackref !== undefined) return null;
    const known = href === "" || href.startsWith("#") || (node && textOf(node) === href);
    return <>{children}{!known && ` (${href})`}</>;
  },
  img: ({ alt }) => <>[image: {alt || "no description"}]</>,
  table: ({ children }) => <div className="table-frame"><table>{children}</table></div>,
  var: ({ node }) => {
    const { dataTex, dataBlock } = node!.properties;
    return <Formula raw={textOf(node!)} tex={typeof dataTex === "string" ? dataTex : null} block={dataBlock === true} />;
  },
  cite: ({ node, children }) => <SourceNumber n={Number(node!.properties.dataSource)}>{children}</SourceNumber>,
  // The page has its own h1 and h2.
  h1: ({ children }) => <h3>{children}</h3>,
  h2: ({ children }) => <h4>{children}</h4>,
  h3: ({ children }) => <h5>{children}</h5>,
  h4: ({ children }) => <h6>{children}</h6>,
  h5: ({ children }) => <h6>{children}</h6>,
};

function textOf(node: Node): string {
  return node.children.map((child) => (child.type === "text" ? child.value : child.type === "element" ? textOf(child) : ""))
    .join("");
}

/** A model that repeats itself can nest quotes deeper than the parser can go. That must not take the page down. */
class PlainIfItFails extends Component<{ text: string; children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? <p className="plain">{this.props.text}</p> : this.props.children;
  }
}
