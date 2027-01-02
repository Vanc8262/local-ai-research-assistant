import { createContext, type ReactNode, useContext, useEffect, useRef, useState } from "react";
import { inWords, number } from "./format";
import { thePC } from "./google";
import type { Message, Searched, Source } from "./types";

type Opened = { n: number; from: HTMLElement }; // and the button that opened it
type Shown = { sources: Source[]; opened: Opened | null; passageId: string; toggle: (n: number, from: HTMLElement) => void };

const ShownSources = createContext<Shown | null>(null);

/** Around an answer: its numbers and the list under it open the same passages, one at a time. */
export function WithSources({ message, children }: { message: Message; children: ReactNode }) {
  const [opened, setOpened] = useState<Opened | null>(null);
  const toggle = (n: number, from: HTMLElement) => setOpened((old) => (old?.n === n ? null : { n, from }));
  return (
    <ShownSources value={{ sources: message.sources, opened, passageId: `passage-${message.id}`, toggle }}>{children}</ShownSources>
  );
}

function useSource(n: number) {
  const { sources, opened, passageId, toggle } = useContext(ShownSources)!;
  const isOpen = opened?.n === n;
  return {
    source: sources.find((source) => source.n === n)!,
    props: { "aria-expanded": isOpen, "aria-controls": isOpen ? passageId : undefined,
      onClick: ({ currentTarget }: { currentTarget: HTMLElement }) => toggle(n, currentTarget) },
  };
}

/** A number in the text. */
export function SourceNumber({ n, children }: { n: number; children: ReactNode }) {
  const { source, props } = useSource(n);
  const name = `Source ${n}, ${nameOf(source)}`;
  return <button type="button" className="source-number" aria-label={name} title={name} {...props}>{children}</button>;
}

function SourceButton({ n }: { n: number }) {
  const { source, props } = useSource(n);
  return <button type="button" className="button source" {...props}><strong>{n}</strong> {nameOf(source)}</button>;
}

const SourceList = ({ sources, name }: { sources: Source[]; name: string }) => (
  <ul className="actions source-list" aria-label={name}>{sources.map(({ n }) => <li key={n}><SourceButton n={n} /></li>)}</ul>
);

/** What the passages that an answer names are from. */
export function originOf(named: Source[]): string {
  const notes = named.filter(({ place_id }) => place_id === "notes").length;
  return notes === 0 ? "From your files" : notes === named.length ? "From your notes" : "From your files and notes";
}

type Props = {
  message: Message; // one that is from the files, or for which nothing was found
  cited: number[];
};

/** Under an answer: the passages it names, the others it was given, and the one that is open. */
export function Sources({ message: { sources }, cited }: Props) {
  const { opened, toggle, passageId } = useContext(ShownSources)!;
  const named = sources.filter(({ n }) => cited.includes(n));
  const others = sources.filter(({ n }) => !cited.includes(n));
  const shown = sources.find(({ n }) => n === opened?.n);
  return (
    <>
      {named.length > 0 && <SourceList sources={named} name={originOf(named)} />}
      {others.length > 0 && (
        <details className="other-sources">
          <summary>Other passages it read</summary>
          <SourceList sources={others} name="Other passages it read" />
        </details>
      )}
      {shown && (
        <Passage key={shown.n} id={passageId} source={shown} onClose={() => {
          toggle(shown.n, opened!.from);
          opened!.from.focus();
        }} />
      )}
    </>
  );
}

/** As plain text: a file can hold anything. */
function Passage({ id, source, onClose }: { id: string; source: Source; onClose: () => void }) {
  const place = useRef<HTMLElement>(null);
  useEffect(() => { // it can be far below the number that was pressed
    place.current!.focus({ preventScroll: true });
    place.current!.scrollIntoView?.({ block: "nearest" });
  }, []);
  return (
    <section className="passage" id={id} ref={place} tabIndex={-1} aria-label={`Passage ${source.n}, ${nameOf(source)}`}>
      <div className="passage-head">
        <p><strong>{source.n}</strong> {nameOf(source)}</p>
        <button type="button" className="button" onClick={onClose}>Close</button>
      </div>
      <pre className="plain">{source.text}</pre>
    </section>
  );
}

/** "app/README.md, lines 10 to 40", or "Project notes" */
function nameOf({ place_id, place, path, page, cells, first_line: first, last_line: last }: Source): string {
  if (place_id === "notes") return path; // "Project notes", whose lines are no lines of a file
  const unit = cells ? "cell" : "line";
  const where = page !== null ? `page ${page}` : first === last ? `${unit} ${first}` : `${unit}s ${first} to ${last}`;
  return `${place}/${path}, ${where}`;
}

/** In a public chat: how many files were not used. The link to their list goes after the text. */
export function HeldBack({ message: { searched: { held_back = 0 }, sources, source_label }, children }: { message: Message; children?: ReactNode }) {
  const parts = [
    ...(source_label === "not_found" && sources.length === 0 ? ["No model was asked."] : []), // the app answers that by itself
    ...(held_back > 0 ? [`${number(held_back, "file")} ${held_back === 1 ? "was" : "were"} held back, because ${
      held_back === 1 ? "it" : "they"} may not leave ${thePC()}.`] : []),
  ];
  return parts.length > 0 && <p className="muted">{parts.join(" ")}{held_back > 0 && children && <>{" "}{children}</>}</p>;
}

/** What was searched when nothing was found, and at any answer what could not be. Nothing when there is nothing to say. */
export function SearchedFiles({ searched, notFound }: { searched: Partial<Searched>; notFound: boolean }) {
  const { files, places = [], problems = [], missing = 0 } = searched;
  const parts = problems.map(({ place, why }) => `${place} ${why}.`);
  if (missing > 0) parts.push(`${missing.toLocaleString("en-US")} of the chosen files ${missing === 1 ? "is" : "are"} gone.`);
  const found = !notFound || files === undefined ? null : files === 0 ? "No files were searched."
    : `Searched ${number(files, "file")}${places.length ? ` in ${inWords(places)}` : ""}.`;
  if (!found && parts.length === 0) return null;
  return <p className="searched muted">{found}{found && parts.length > 0 && " "}{parts.length > 0 && <span className="warn">{parts.join(" ")}</span>}</p>;
}
