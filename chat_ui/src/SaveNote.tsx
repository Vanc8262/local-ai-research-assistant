import { type MouseEvent, type ReactNode, useEffect, useRef, useState } from "react";
import type { Message, NoteHeading } from "./types";
import { useDraft } from "./useDraft";
import { HEADINGS, useNotes } from "./useNotes";

const MAX_LINE = 300; // characters, as in notes.py
const SAVED_MS = 2_000;

type FormProps = {
  label: string;
  text: string;
  heading: NoteHeading;
  problem: string | null;
  note?: ReactNode; // what has happened to the line meanwhile
  gone?: boolean; // there is nothing to save to, and the text is only to be read
  onText: (text: string) => void;
  onHeading: (heading: NoteHeading) => void;
  onSave: () => Promise<unknown>;
  onCancel: () => void;
};

/** A line and its heading, wherever one is written. */
export function LineForm({ label, text, heading, problem, note, gone = false, onText, onHeading, onSave, onCancel }: FormProps) {
  const field = useRef<HTMLTextAreaElement>(null);
  useEffect(() => { // a browser starts at the front
    field.current!.focus();
    field.current!.setSelectionRange(text.length, text.length);
  }, []);
  const { sending, ready, submit, onKeyDown } = useDraft(text, !gone, onSave);
  return (
    <div className="note-form" role="group" aria-label={label}
      onKeyDown={(event) => { if (event.key === "Escape" && !event.nativeEvent.isComposing) onCancel(); }}>
      {note}
      <label className="details-field">
        <span>Line</span>
        <textarea className="field writing" ref={field} value={text} readOnly={sending || gone}
          onChange={(event) => onText(event.target.value)} onKeyDown={onKeyDown} />
      </label>
      {!gone && (
        <label className="details-field">
          <span>Heading</span>
          <select className="field dropdown" value={heading} onChange={(event) => onHeading(event.target.value as NoteHeading)}>
            {Object.entries(HEADINGS).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
          </select>
        </label>
      )}
      {problem && <p className="problem" role="alert">{problem}</p>}
      <div className="actions">
        {!gone && <button type="button" className="button is-main" disabled={!ready} onClick={submit}>Save</button>}
        <button type="button" className="button" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

/** The words selected on the page, on one line, if they begin and end inside this element. A triple click ends a
    selection where the next part begins, so an end after the element counts while nothing is taken from there. */
function selectedIn(element: Element | null): string {
  const selection = window.getSelection();
  if (!element || !selection || selection.isCollapsed) return "";
  const range = selection.getRangeAt(0);
  if (!element.contains(range.startContainer)) return "";
  if (!element.contains(range.endContainer)) {
    const past = range.cloneRange();
    past.setStart(element, element.childNodes.length);
    if (past.toString().trim()) return "";
  }
  return oneLine(selection.toString());
}

const oneLine = (text: string) => text.replace(/\s+/g, " ").trim();

/** In a message's actions: the button that saves a line from it to the project's notes, and the form under them. */
export function SaveNote({ projectId, message }: { projectId: string; message: Message }) {
  const [draft, setDraft] = useState<{ text: string; heading: NoteHeading; quote: string } | null>(null);
  const [saved, setSaved] = useState(false);
  const pressed = useRef<string | null>(null); // what was selected when the pointer went down, which the press can clear
  const button = useRef<HTMLButtonElement>(null);
  const timer = useRef(0);
  const { add, problem, forgetProblem } = useNotes(projectId, undefined); // only to add: the page is not shown here
  useEffect(() => () => window.clearTimeout(timer.current), []);

  const selected = () => selectedIn(button.current!.closest("article")?.querySelector(".answer, .question-text") ?? null);

  function open(event: MouseEvent) {
    const words = event.detail === 0 || pressed.current === null ? selected() : pressed.current; // 0: by keyboard
    pressed.current = null;
    if (draft) return close();
    const whole = oneLine(message.content);
    setDraft({ text: words || (Array.from(whole).length <= MAX_LINE ? whole : ""), heading: "decisions", quote: words });
  }

  function close() {
    setDraft(null);
    forgetProblem();
    button.current!.focus();
  }

  async function save() {
    const { text, heading, quote } = draft!;
    if (!await add({ heading, text, message_id: message.id, quote })) return;
    close();
    setSaved(true);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setSaved(false), SAVED_MS);
  }

  return (
    <>
      <button type="button" className="button" ref={button} aria-expanded={draft !== null}
        onPointerDown={() => { pressed.current = selected(); }} onMouseDown={(event) => event.preventDefault()} onClick={open}>
        <span aria-live="polite">{saved ? "Saved to notes" : "Save to notes"}</span>
      </button>
      {draft && (
        <LineForm label="Save to notes" text={draft.text} heading={draft.heading} problem={problem}
          onText={(text) => { setDraft({ ...draft, text }); forgetProblem(); }}
          onHeading={(heading) => setDraft({ ...draft, heading })} onSave={save} onCancel={close} />
      )}
    </>
  );
}
