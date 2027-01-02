import { type MouseEvent, type ReactNode, useEffect, useRef, useState } from "react";
import { wordsOf } from "./answerWords";
import { thePC } from "./google";
import type { Message, NoteHeading, Privacy } from "./types";
import { useDraft } from "./useDraft";
import { HEADINGS, useNotes } from "./useNotes";
import { type NoteDraft, placeOf, type Unsent } from "./useUnsent";

export const MAX_LINE = 300; // characters, as in notes.py
const SAVED_MS = 2_000;

type FormProps = {
  label: string;
  text: string;
  heading: NoteHeading;
  problem: string | null;
  saveLabel?: string;
  note?: ReactNode; // what has happened to the line meanwhile
  gone?: boolean; // there is nothing to save to, and the text is only to be read
  sending?: boolean; // it was sent before the form came back to the page
  takesKeyboard: boolean; // opened by a press just now, not only back on the page
  onText: (text: string) => void;
  onHeading: (heading: NoteHeading) => void;
  onSave: () => Promise<unknown>;
  onCancel: () => void;
};

/** A line and its heading, wherever one is written. */
export function LineForm({ label, text, heading, problem, saveLabel = "Save", note, gone = false, sending: sent = false, takesKeyboard, onText, onHeading, onSave, onCancel }: FormProps) {
  const field = useRef<HTMLTextAreaElement>(null);
  useEffect(() => { // a browser starts at the front
    if (!takesKeyboard) return;
    field.current!.focus();
    field.current!.setSelectionRange(text.length, text.length);
  }, []);
  const { sending: sendingHere, ready, submit, onKeyDown } = useDraft(text, !gone && !sent, onSave);
  const sending = sendingHere || sent;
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
          <select className="field dropdown" value={heading} disabled={sending} onChange={(event) => onHeading(event.target.value as NoteHeading)}>
            {Object.entries(HEADINGS).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
          </select>
        </label>
      )}
      {problem && <p className="problem" role="alert">{problem}</p>}
      <div className="actions">
        {!gone && <button type="button" className="button is-main" disabled={!ready && !sent} aria-disabled={sending || undefined}
          onClick={submit}>{saveLabel}</button>}
        <button type="button" className="button" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

/** The words selected on the page, on one line and without source marks, if they begin and end inside this element. A triple click ends a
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
  return oneLine(element.matches(".answer") ? wordsOf(element, range) : selection.toString()); // a question is as typed
}

export const oneLine = (text: string) => text.replace(/\s+/g, " ").trim();

type SaveProps = {
  projectId: string;
  privacy: Privacy; // of the project
  isPublic: boolean; // the chat, in a public project
  message: Message;
  unsent: Unsent;
};

/** In a message's actions: the button that saves a line from it to the project's notes, and the form under them. */
export function SaveNote({ projectId, privacy, isPublic, message, unsent }: SaveProps) {
  const place = placeOf(message.chat_id, message.id);
  const draft = unsent.noteOf(place); // kept outside, so another chat or branch does not lose it
  const [saved, setSaved] = useState(false);
  const pressed = useRef<string | null>(null); // what was selected when the pointer went down, which the press can clear
  const opening = useRef(false); // the form takes the keyboard only then
  const asked = useRef<string | null>(null); // the form that was last sent, which a refusal is about
  const latest = useRef(draft); // for a save that waited
  const button = useRef<HTMLButtonElement>(null);
  const timer = useRef(0);
  const { add, problem, forgetProblem } = useNotes(projectId, undefined); // only to add: the page is not shown here
  useEffect(() => () => window.clearTimeout(timer.current), []);
  useEffect(() => {
    latest.current = draft;
    opening.current = false;
  });

  const shown = () => button.current!.closest("article")?.querySelector(".answer, .question-text") ?? null;
  const selected = () => selectedIn(shown());

  function open(event: MouseEvent) {
    const words = event.detail === 0 || pressed.current === null ? selected() : pressed.current; // 0: by keyboard
    pressed.current = null;
    if (draft) return close();
    const answer = message.role === "assistant" ? shown() : null;
    const whole = oneLine(answer ? wordsOf(answer) : message.content);
    opening.current = true;
    unsent.writeNote(place, { id: crypto.randomUUID(), heading: "decisions", quote: words, privacy,
      text: words || (Array.from(whole).length <= MAX_LINE ? whole : "") });
  }

  function close() {
    unsent.dropNote(place);
    forgetProblem();
    button.current?.focus();
  }

  async function save(sent: NoteDraft) {
    const { id, text, heading, quote } = sent;
    asked.current = id;
    unsent.markSending(id, true);
    const result = await add({ heading, text, message_id: message.id, quote, privacy: sent.privacy });
    unsent.markSending(id, false);
    if (result.privacy && latest.current === sent) unsent.writeNote(place, { ...sent, privacy: result.privacy }); // it says so now
    if (!result.done) return;
    // Another form can be open here by now, and it stays. So does the keyboard, if this one is not on the page.
    if (latest.current === sent) button.current?.focus();
    unsent.dropNote(place, sent);
    setSaved(true);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setSaved(false), SAVED_MS);
  }

  return (
    <>
      <button type="button" className="button" ref={button} aria-expanded={draft !== undefined}
        onPointerDown={() => { pressed.current = selected(); }} onMouseDown={(event) => event.preventDefault()} onClick={open}>
        <span aria-live="polite">{saved ? "Saved to notes" : "Save to notes"}</span>
      </button>
      {draft && (
        <LineForm key={draft.id} label="Save to notes" text={draft.text} heading={draft.heading} takesKeyboard={opening.current}
          note={privacy === "public" && ( // as the app decides it
            <p className="next">This line {isPublic && message.mark === "cloud" ? "may leave" : "stays on"} {thePC()}.</p>)}
          sending={unsent.isSending(draft.id)}
          problem={asked.current === draft.id ? problem : null}
          onText={(text) => { unsent.writeNote(place, { ...draft, text }); forgetProblem(); }}
          onHeading={(heading) => unsent.writeNote(place, { ...draft, heading })} onSave={() => save(draft)} onCancel={close} />
      )}
      {/* Of a form that was closed meanwhile: the one that is open now did not ask for it. */}
      {problem && draft?.id !== asked.current && <p className="problem is-under" role="alert">{problem}</p>}
    </>
  );
}
