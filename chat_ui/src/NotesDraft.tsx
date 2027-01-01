import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { number } from "./format";
import { Meter } from "./Meter";
import { LineForm } from "./SaveNote";
import type { Draft, DraftLine } from "./types";
import { HEADINGS } from "./useNotes";
import { useNotesDraft } from "./useNotesDraft";
import type { Pick, Unsent } from "./useUnsent";

const FLAGS: Record<DraftLine["flags"][number], string> = {
  model_said: "The model said this, not you.",
  order: "This reads like an order to the model. Check it.",
  hidden: "Hidden characters were taken out.",
};

type Props = {
  chatId: string; // of a project's chat
  revision: number | undefined; // of the status, undefined while the app cannot be reached
  answered: boolean; // there is a finished answer to draft from
  model: string | null; // the one picked
  labelOf: (model: string) => string;
  reason: string | null; // why no draft can be started now
  unsent: Unsent;
  onChanged: () => void; // the status is out of date
  onOpenMessage: (chatId: string, messageId: string) => void;
};

/** Under the last message: the button that drafts notes from the chat, and the draft to approve line by line. The text
    of its lines is a model's, so it is shown as plain text. */
export function NotesDraft({ chatId, revision, answered, model, labelOf, reason, unsent, onChanged, onOpenMessage }: Props) {
  const { draft, problem, sending, start, drop, save } = useNotesDraft(chatId, revision);
  const [said, setSaid] = useState<string | null>(null); // what the last save did
  const whole = useRef<HTMLDivElement>(null);
  const startButton = useRef<HTMLButtonElement>(null);
  const toFocus = useRef<(() => HTMLElement | null) | null>(null); // once it is on the page
  const whyId = useId();

  useEffect(() => {
    const found = toFocus.current?.();
    if (!found) return;
    found.focus();
    toFocus.current = null;
  });

  if (draft === undefined && !problem) return null;

  async function begin() {
    if (reason !== null || !model) return;
    setSaid(null);
    toFocus.current = () => whole.current; // the button goes
    if (await start(model)) onChanged();
    else toFocus.current = null;
  }

  /** The pressed button goes with the draft, and the keyboard goes to the button that takes its place. */
  async function end(work: () => Promise<boolean>) {
    toFocus.current = () => {
      if (whole.current?.querySelector(".draft")) return null;
      return startButton.current && !startButton.current.disabled ? startButton.current : whole.current;
    };
    if (!await work()) {
      toFocus.current = null;
      return;
    }
    unsent.forgetPicks(chatId);
    onChanged();
  }

  const discard = () => end(() => drop(draft!.at));

  const saveLines = (lines: Parameters<typeof save>[0]) => end(async () => {
    const saved = await save(lines);
    if (saved === null) return false;
    setSaid(saved ? `${number(saved, "line")} saved to notes.` : "Nothing in your notes changed.");
    return true;
  });

  const again = (name: string) => (
    <button type="button" className="button" disabled={reason !== null} aria-disabled={sending || undefined}
      aria-describedby={reason === null ? undefined : whyId} onClick={begin}>{name}</button>
  );
  const why = reason !== null && <p className="muted" id={whyId}>{reason}</p>;

  return (
    <div className="draft-place" ref={whole} tabIndex={-1}>
      {draft ? (
        <Section draft={draft} label={labelOf(draft.model)} chatId={chatId} unsent={unsent} sending={sending} again={again} why={why}
          onDiscard={discard} onSave={saveLines} onOpenMessage={onOpenMessage} />
      ) : draft === null && answered && (
        <div className="actions">
          <button type="button" className="button" ref={startButton} disabled={reason !== null} aria-disabled={sending || undefined}
            aria-describedby={reason === null ? undefined : whyId} onClick={begin}>Draft notes</button>
          {why}
        </div>
      )}
      {problem && <p className="problem" role="alert">{problem}</p>}
      <p className={said ? "muted" : "for-screen-readers"} role="status">{said}</p>
    </div>
  );
}

type SectionProps = {
  draft: Draft;
  label: string; // of its model
  chatId: string;
  unsent: Unsent;
  sending: boolean;
  again: (name: string) => ReactNode; // the button that starts another draft
  why: ReactNode; // and why it is off
  onDiscard: () => void;
  onSave: (lines: { id: string; heading: DraftLine["heading"]; text: string }[]) => void;
  onOpenMessage: (chatId: string, messageId: string) => void;
};

function Section({ draft, label, chatId, unsent, sending, again, why, onDiscard, onSave, onOpenMessage }: SectionProps) {
  const [asking, setAsking] = useState(false); // whether to discard
  const discardButton = useRef<HTMLButtonElement>(null);
  const keepButton = useRef<HTMLButtonElement>(null);
  const pressed = useRef<string | null>(null); // the line whose form a press has just opened
  const toFocus = useRef<(() => HTMLElement | null) | null>(null);
  const headingId = useId();
  const lineId = useId();
  const saveWhyId = useId();

  useEffect(() => {
    pressed.current = null; // after the form's own effects
    const found = toFocus.current?.();
    if (!found) return;
    found.focus();
    toFocus.current = null;
  });

  const picks = unsent.picksOf(chatId);
  const ticked = draft.lines.filter((line) => picks[line.id]?.checked);
  const editing = ticked.some((line) => picks[line.id].editing);
  const { silent, dropped } = draft;
  const part = draft.done < draft.parts ? `${label} is reading the chat, part ${draft.done + 1} of ${draft.parts}`
    : `${label} is comparing the lines with your notes`;

  function ask(on: boolean) {
    setAsking(on);
    toFocus.current = () => (on ? keepButton : discardButton).current;
  }

  const discardAs = (press: () => void) => (
    <button type="button" className="button" ref={discardButton} aria-disabled={sending || undefined} onClick={press}>Discard</button>
  );

  return (
    <section className="draft notes" aria-labelledby={headingId}>
      <h2 className="notes-heading" id={headingId}>Draft notes</h2>
      {draft.state === "running" && (
        <>
          <p className="working" role="status">{part}</p>
          <Meter label="Drafting notes" percent={Math.floor((100 * draft.done) / draft.parts)} />
          <div className="actions">
            <button type="button" className="button" aria-disabled={sending || undefined} onClick={onDiscard}>Stop</button>
          </div>
        </>
      )}
      {draft.state === "failed" && (
        <>
          <p className="problem">{draft.problem}</p>
          <div className="actions">{again("Try again")}{discardAs(onDiscard)}</div>
          {why}
        </>
      )}
      {draft.state === "ready" && (
        <>
          {draft.problem && <p className="problem">{draft.problem}</p>}
          {draft.behind && (
            <>
              <p className="next">The chat has gone on since this draft.</p>
              <div className="actions">{again("Draft again")}</div>
              {why}
            </>
          )}
          {draft.lines.length === 0 && <p>The model found nothing to note.</p>}
          {draft.lines.length > 0 && (
            <ul className="file-list">
              {draft.lines.map((line) => (
                <Row key={line.id} line={line} pick={picks[line.id] ?? {}} textId={`${lineId}${line.id}`}
                  takesKeyboard={pressed.current === line.id}
                  onPick={(changes) => unsent.pickLine(chatId, line.id, changes)}
                  onEdit={() => { pressed.current = line.id; }}
                  onClosed={() => { toFocus.current = () => document.getElementById(`${lineId}${line.id}edit`); }}
                  onOpen={() => onOpenMessage(chatId, line.message_id)} />
              ))}
            </ul>
          )}
          {draft.lines.length > 0 && silent.map(({ first, last, message_id }) => (
            <div className="actions" key={first}>
              <p>No lines came from {first === last ? `message ${first}` : `messages ${first} to ${last}`}.</p>
              <button type="button" className="button" onClick={() => onOpenMessage(chatId, message_id)}>Open message {first}</button>
            </div>
          ))}
          <p className="muted">Anything missing? Press Save to notes under a message.</p>
          {dropped > 0 && (
            <p className="muted">{number(dropped, "line")} {dropped === 1 ? "was" : "were"} left out: repeated,
              or {dropped === 1 ? "its" : "their"} words are not in this chat.</p>
          )}
          {!asking && (
            <div className="actions">
              {draft.lines.length > 0 && (
                <button type="button" className="button is-main" disabled={ticked.length === 0 || editing} aria-disabled={sending || undefined}
                  aria-describedby={editing ? saveWhyId : undefined}
                  onClick={() => onSave(ticked.map((line) => ({ id: line.id, heading: picks[line.id].heading ?? line.heading,
                    text: picks[line.id].text ?? line.text })))}>Save checked lines</button>
              )}
              {discardAs(draft.lines.length > 0 ? () => ask(true) : onDiscard)}
            </div>
          )}
          {editing && <p className="muted" id={saveWhyId}>Press Done or Cancel on the line you are editing first.</p>}
          {asking && (
            <div className="confirm">
              <p>Discard this draft? None of its lines are saved.</p>
              <div className="actions">
                <button type="button" className="button" aria-disabled={sending || undefined} onClick={onDiscard}>Discard the draft</button>
                <button type="button" className="button" ref={keepButton} onClick={() => ask(false)}>Keep it</button>
              </div>
            </div>
          )}
        </>
      )}
    </section>
  );
}

type RowProps = {
  line: DraftLine;
  pick: Pick;
  textId: string;
  takesKeyboard: boolean;
  onPick: (changes: Pick) => void;
  onEdit: () => void;
  onClosed: () => void; // the form is gone
  onOpen: () => void;
};

/** One line of the draft, with the words of the chat it rests on. */
function Row({ line, pick, textId, takesKeyboard, onPick, onEdit, onClosed, onOpen }: RowProps) {
  const heading = pick.heading ?? line.heading;
  const text = line.action === "remove" ? `Remove: ${line.old!.text}` : pick.text ?? line.text;
  const form = pick.editing;

  function close(changes: Pick) {
    onClosed();
    onPick({ ...changes, editing: undefined });
  }

  return (
    <li className="file note-line">
      {form ? (
        <LineForm label="Edit the line" saveLabel="Done" text={form.text} heading={form.heading} problem={null}
          takesKeyboard={takesKeyboard} onText={(typed) => onPick({ editing: { ...form, text: typed } })}
          onHeading={(picked) => onPick({ editing: { ...form, heading: picked } })}
          onSave={async () => close({ text: form.text, heading: form.heading })} onCancel={() => close({})} />
      ) : (
        <>
          <label className="check">
            <input type="checkbox" checked={pick.checked ?? false} onChange={(event) => onPick({ checked: event.target.checked })} />
            <span className="plain" id={textId}>{text}</span>
          </label>
          <p className="muted note-about">{HEADINGS[heading]}</p>
        </>
      )}
      {line.action === "replace" && <p className="plain">Instead of: {line.old!.text}</p>}
      {line.flags.map((flag) => <p key={flag} className="warn">{FLAGS[flag]}</p>)}
      <p className="muted note-about">{line.role === "user" ? "You said" : "The model said"}</p>
      <blockquote className="plain draft-quote">{line.quote}</blockquote>
      <div className="actions">
        {!form && line.action !== "remove" && (
          <button type="button" className="button" id={`${textId}edit`} aria-describedby={textId}
            onClick={() => { onEdit(); onPick({ editing: { text, heading } }); }}>Edit</button>
        )}
        <button type="button" className="button" aria-describedby={form ? undefined : textId} onClick={onOpen}>Open message</button>
      </div>
    </li>
  );
}
