import { type ReactNode, useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import type { ApiError, Saved } from "./api";
import { labelOf, number } from "./format";
import { madeMeanwhile } from "./google";
import { Meter } from "./Meter";
import { LineForm, MAX_LINE, oneLine } from "./SaveNote";
import { isAdding, isIdle, type Passing, passing } from "./states";
import type { Draft, DraftLine, Privacy, Status } from "./types";
import { HEADINGS, otherPrivacy } from "./useNotes";
import { useNotesDraft } from "./useNotesDraft";
import type { Pick, Unsent } from "./useUnsent";

const FLAGS: Record<DraftLine["flags"][number], string> = {
  model_said: "The model said this, not you.",
  order: "This reads like an order to the model. Check it.",
  hidden: "Hidden characters were taken out.",
};
/** On a removal they are about the words it rests on, not about the line itself. */
const REMOVAL_FLAGS: typeof FLAGS = {
  model_said: "The reason to remove it is from the model, not from you.",
  order: "The reason to remove it reads like an order to the model. Check it.",
  hidden: "Hidden characters were taken out of the reason.",
};
/** Whose line a removal takes off the page. The app offers none of the person's own. */
const WROTE = { model: "Written by the model.", both: "Written by the model, changed by you." };
const CHECK = "Check your notes: the lines may have been saved.";

type Props = {
  chatId: string; // of a project's chat
  privacy: Privacy; // of the project
  status: Status | null; // the last one known
  offline: boolean;
  answered: boolean; // there is a finished answer to draft from
  model: string | null; // the one picked
  reason: string | null; // why no draft can be started now
  unsent: Unsent;
  onChanged: () => void; // the status is out of date
  onOpenMessage: (chatId: string, messageId: string) => void;
  onRest: (element: HTMLElement) => void; // see useFollowEnd
};

/** What a save came to. A removal is not a saved line. */
function savedText({ saved, removed }: Saved): string {
  if (saved) return `${number(saved, "line")} saved to notes${removed ? `, ${removed} removed` : ""}.`;
  return removed ? `${number(removed, "line")} removed from notes.` : "Nothing in your notes changed.";
}

/** Under the last message: the button that drafts notes from the chat, and the draft to approve line by line. The text
    of its lines is a model's, so it is shown as plain text. */
export function NotesDraft({ chatId, privacy, status, offline, answered, model, reason, unsent, onChanged, onOpenMessage, onRest }: Props) {
  const outcome = unsent.outcomeOf(chatId);
  const { draft, problem, sending, isBusy, start, drop, save } = useNotesDraft(chatId, offline ? undefined : status?.revision, {
    onRead: (found) => unsent.changeOutcome(chatId, (old) => {
      const at = found?.at ?? null;
      // The draft of a save without an answer is gone, perhaps because the save was done. Else the app is back.
      if (old?.lost) return at === old.at ? null : { at, text: CHECK, failed: true, passing: null };
      // A refusal is about the draft that is read first after it: another one can be why it was refused.
      return old?.unread ? { ...old, at, unread: false } : old;
    }),
  });
  const [ran, setRan] = useState(false); // it was being made while this was on the page, so its end is news
  if (draft?.state === "running" && !ran) setRan(true);
  if (draft === null && ran) setRan(false);
  const [arrived, setArrived] = useState(0); // a draft was started here
  const whole = useRef<HTMLDivElement>(null);
  const startButton = useRef<HTMLButtonElement>(null);
  const toFocus = useRef<(() => HTMLElement | null) | null>(null); // once it is on the page
  const shown = useRef<string | null>(null); // the draft that was shown from its heading
  const whyId = useId();
  const heading = () => whole.current?.querySelector<HTMLElement>(".draft h2") ?? null;

  useEffect(() => {
    const found = toFocus.current?.();
    if (!found) return;
    found.focus();
    toFocus.current = null;
  });

  // Before the sizes are noticed: one that ended while watched is read from its start.
  useLayoutEffect(() => {
    if (!ran || !draft || draft.state === "running" || shown.current === draft.at) return;
    shown.current = draft.at;
    onRest(heading()!);
  }, [draft?.at, draft?.state]);

  // What passes by itself. A save without an answer is judged by the draft instead, see onRead.
  const passed = (what: Passing) => unsent.changeOutcome(chatId, (old) => (old?.passing === what && !old.lost ? null : old));
  useEffect(() => { if (!offline) passed("lost"); }, [offline]);
  useEffect(() => { if (status && isIdle(status)) passed("busy"); }, [status]);
  useEffect(() => { if (status && !isAdding(status.adding)) passed("adding"); }, [status]);
  useEffect(() => { // it was about the draft before
    if (draft) unsent.changeOutcome(chatId, (old) => (old && !old.lost && old.at !== draft.at ? null : old));
  }, [draft?.at]);

  if (draft === undefined && !problem && !outcome) return null;

  const refused = (at: string | null, saving: boolean) => async (error: ApiError) => {
    const now = saving && error.code === "changed" && await otherPrivacy(draft!.project_id, privacy);
    const lost = saving && error.code === "offline";
    unsent.changeOutcome(chatId, () => ({ at, text: now ? madeMeanwhile(now, true) : error.message, failed: true, passing: passing(error), lost, unread: !lost }));
    if (passing(error) || error.code === "changed") onChanged(); // the project can have become public or private
  };

  async function begin() {
    if (isBusy() || reason !== null || !model) return;
    const pressed = document.activeElement;
    const at = draft?.at ?? null;
    unsent.changeOutcome(chatId, () => null);
    if (!await start(model, refused(at, false))) return;
    onChanged();
    toFocus.current = () => {
      if (document.activeElement === pressed || document.activeElement === document.body) return heading();
      toFocus.current = null; // the keyboard has been taken elsewhere meanwhile
      return null;
    };
    setArrived(arrived + 1);
  }

  /** The pressed button goes with the draft, and the keyboard goes to the button that takes its place. */
  async function end(work: () => Promise<boolean>) {
    if (isBusy()) return;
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

  const discard = () => end(() => drop(draft!.at, refused(draft!.at, false)));

  const saveLines = (lines: Parameters<typeof save>[0]) => end(async () => {
    const { at } = draft!;
    unsent.changeOutcome(chatId, () => null);
    const saved = await save(lines, privacy, refused(at, true));
    if (saved === null) return false;
    unsent.changeOutcome(chatId, () => ({ at: null, text: savedText(saved), failed: false, passing: null }));
    return true;
  });

  /** A tick or an edit: what was refused before may go through now. */
  function pick(line: string, changes: Pick) {
    unsent.pickLine(chatId, line, changes);
    unsent.changeOutcome(chatId, (old) => (old?.failed ? null : old));
  }

  const label = draft ? labelOf(draft.model, status) : "";
  const part = draft?.state !== "running" ? "" : draft.done < draft.parts
    ? `${label} is reading the chat, part ${draft.done + 1} of ${draft.parts}` : `${label} is comparing the lines with your notes`;
  const saved = outcome && !outcome.failed ? outcome.text : null;
  const ended = !ran ? "" : draft?.state === "failed" ? `The draft failed. ${draft.problem}`
    : draft?.state !== "ready" ? "" : draft.lines.length === 0 ? "The draft is ready. The model found nothing to note."
      : `The draft is ready, ${number(draft.lines.length, "line")}.`;

  return (
    // A draft that waits stands below the end of the chat, see useFollowEnd.
    <div className="draft-place" ref={whole} tabIndex={-1} data-end={draft && draft.state !== "running" ? "" : undefined}>
      {draft ? (
        <Section draft={draft} part={part} chatId={chatId} unsent={unsent} sending={sending} reason={reason}
          onBegin={begin} onPick={pick} onDiscard={discard} onSave={saveLines} onOpenMessage={onOpenMessage}
          onStopGone={() => {
            toFocus.current ??= () => {
              const found = heading();
              if (!found) toFocus.current = null; // the draft went with the button: the next one is not to take the keyboard
              return found;
            };
          }} />
      ) : draft === null && answered && (
        <div className="actions">
          <button type="button" className="button" ref={startButton} disabled={reason !== null} aria-disabled={sending || undefined}
            aria-describedby={reason === null ? undefined : whyId} onClick={begin}>Draft notes</button>
          {reason !== null && <p className="muted" id={whyId}>{reason}</p>}
        </div>
      )}
      {outcome?.failed && <p className="problem" role="alert">{outcome.text}</p>}
      {problem && <p className="problem" role="alert">{problem}</p>}
      {/* Always the same one, so that a screen reader hears how the draft ends. */}
      <p className={saved ? "muted" : "for-screen-readers"} role="status">{saved ?? (part || ended)}</p>
    </div>
  );
}

type SectionProps = {
  draft: Draft;
  part: string; // how far it is, while it is being made
  chatId: string;
  unsent: Unsent;
  sending: boolean;
  reason: string | null; // why no draft can be started now
  onBegin: () => void;
  onPick: (line: string, changes: Pick) => void;
  onDiscard: () => void;
  onSave: (lines: { id: string; heading: DraftLine["heading"]; text: string }[]) => void;
  onOpenMessage: (chatId: string, messageId: string) => void;
  onStopGone: () => void; // the button went while it had the keyboard
};

/** Whether the open form of a line holds something that is not in the line. */
function isChanged(line: DraftLine, { editing, heading, text }: Pick): boolean {
  return editing !== undefined && (editing.text !== (text ?? line.text) || editing.heading !== (heading ?? line.heading));
}

function Section({ draft, part, chatId, unsent, sending, reason, onBegin, onPick, onDiscard, onSave, onOpenMessage,
  onStopGone }: SectionProps) {
  const [confirm, setConfirm] = useState<{ what: "discard" | "again"; at: string } | null>(null);
  const asking = confirm?.at === draft.at ? confirm.what : null; // not about a draft that took its place
  const discardButton = useRef<HTMLButtonElement>(null);
  const againButton = useRef<HTMLButtonElement>(null);
  const keepButton = useRef<HTMLButtonElement>(null);
  const pressed = useRef<string | null>(null); // the line whose form a press has just opened
  const toFocus = useRef<(() => HTMLElement | null) | null>(null);
  const headingId = useId();
  const lineId = useId();
  const saveWhyId = useId();
  const whyId = useId();

  useEffect(() => {
    pressed.current = null; // after the form's own effects
    const found = toFocus.current?.();
    if (!found) return;
    found.focus();
    toFocus.current = null;
  });

  const picks = unsent.picksOf(chatId);
  const ticked = draft.lines.filter((line) => picks[line.id]?.checked);
  // An open form would be dropped by saving: also one with changes on a line that is not ticked.
  const editing = draft.lines.some((line) => picks[line.id]?.editing && (picks[line.id].checked || isChanged(line, picks[line.id])));
  const { silent, dropped } = draft;

  function ask(what: "discard" | "again") {
    setConfirm({ what, at: draft.at });
    toFocus.current = () => keepButton.current;
  }

  function keep() {
    toFocus.current = () => (asking === "again" ? againButton : discardButton).current;
    setConfirm(null);
  }

  const startAs = (name: string, press: () => void) => (
    <button type="button" className="button" ref={againButton} disabled={reason !== null} aria-disabled={sending || undefined}
      aria-describedby={reason === null ? undefined : whyId} onClick={press}>{name}</button>
  );
  const why = reason !== null && <p className="muted" id={whyId}>{reason}</p>;
  const discardAs = (press: () => void) => (
    <button type="button" className="button" ref={discardButton} aria-disabled={sending || undefined} onClick={press}>Discard</button>
  );
  const confirmAs = (question: string, yes: ReactNode) => (
    <div className="confirm">
      <p>{question}</p>
      <div className="actions">
        {yes}
        <button type="button" className="button" ref={keepButton} onClick={keep}>Keep it</button>
      </div>
    </div>
  );

  return (
    <section className="draft notes" aria-labelledby={headingId}>
      <h2 className="notes-heading" id={headingId} tabIndex={-1}>Draft notes</h2>
      {draft.state === "running" && (
        <>
          {/* The status line after this says it to a screen reader. */}
          <p className="working" aria-hidden="true">{part}</p>
          <Meter label="Drafting notes" percent={Math.floor((100 * draft.done) / draft.parts)} />
          <div className="actions">
            <Stop sending={sending} onPress={onDiscard} onGone={onStopGone} />
          </div>
        </>
      )}
      {draft.state === "failed" && (
        <>
          <p className="problem">{draft.problem}</p>
          <div className="actions">{startAs("Try again", onBegin)}{discardAs(onDiscard)}</div>
          {why}
        </>
      )}
      {draft.state === "ready" && (
        <>
          {draft.problem && <p className="problem">{draft.problem}</p>}
          {draft.behind && (
            <>
              <p className="next">The chat has gone on since this draft.</p>
              {asking === "again" ? confirmAs("Draft again? The ticks and changes in this draft are lost.",
                <button type="button" className="button" disabled={reason !== null} aria-disabled={sending || undefined}
                  onClick={onBegin}>Replace the draft</button>)
                : <div className="actions">{startAs("Draft again", draft.lines.length > 0 ? () => ask("again") : onBegin)}</div>}
              {why}
            </>
          )}
          {draft.lines.length === 0 && <p>The model found nothing to note.</p>}
          {draft.lines.length > 0 && (
            <ul className="file-list">
              {draft.lines.map((line) => (
                <Row key={line.id} line={line} pick={picks[line.id] ?? {}} textId={`${lineId}${line.id}`}
                  takesKeyboard={pressed.current === line.id}
                  onPick={(changes) => onPick(line.id, changes)}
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
            <p className="muted">{number(dropped, "line")} {dropped === 1 ? "was" : "were"} left out: repeated, too many,
              or {dropped === 1 ? "its" : "their"} words are not in this chat.</p>
          )}
          {asking !== "discard" && (
            <div className="actions">
              {draft.lines.length > 0 && (
                <button type="button" className="button is-main" disabled={ticked.length === 0 || editing} aria-disabled={sending || undefined}
                  aria-describedby={editing ? saveWhyId : undefined}
                  onClick={() => onSave(ticked.map((line) => ({ id: line.id, heading: picks[line.id].heading ?? line.heading,
                    text: picks[line.id].text ?? line.text })))}>Save checked lines</button>
              )}
              {discardAs(draft.lines.length > 0 ? () => ask("discard") : onDiscard)}
            </div>
          )}
          {editing && <p className="muted" id={saveWhyId}>Press Done or Cancel on the line you are editing first.</p>}
          {asking === "discard" && confirmAs("Discard this draft? None of its lines are saved.",
            <button type="button" className="button" aria-disabled={sending || undefined} onClick={onDiscard}>Discard the draft</button>)}
        </>
      )}
    </section>
  );
}

/** Says when it goes with the keyboard on it: a draft can end just as it is about to be stopped. */
function Stop({ sending, onPress, onGone }: { sending: boolean; onPress: () => void; onGone: () => void }) {
  const button = useRef<HTMLButtonElement>(null);
  const gone = useRef(onGone);
  useEffect(() => { gone.current = onGone; });
  useLayoutEffect(() => {
    const here = button.current!;
    return () => { if (document.activeElement === here) gone.current(); }; // while it is still on the page
  }, []);
  return <button type="button" className="button" ref={button} aria-disabled={sending || undefined} onClick={onPress}>Stop</button>;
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
  const wrote = line.old?.by;
  const form = pick.editing;
  // As the app would refuse it on saving, when the line is closed and its form is gone.
  const wrong = !form ? null : !oneLine(form.text) ? "Write something in the line first."
    : Array.from(oneLine(form.text)).length > MAX_LINE ? `A line can have at most ${MAX_LINE} characters.` : null;

  function close(changes: Pick) {
    onClosed();
    onPick({ ...changes, editing: undefined });
  }

  return (
    <li className="file note-line">
      {form ? (
        <LineForm label="Edit the line" saveLabel="Done" text={form.text} heading={form.heading} problem={wrong}
          takesKeyboard={takesKeyboard} onText={(typed) => onPick({ editing: { ...form, text: typed } })}
          onHeading={(picked) => onPick({ editing: { ...form, heading: picked } })}
          onSave={async () => { if (!wrong) close({ text: form.text, heading: form.heading }); }} onCancel={() => close({})} />
      ) : (
        <>
          <label className="check">
            <input type="checkbox" checked={pick.checked ?? false} onChange={(event) => onPick({ checked: event.target.checked })} />
            <span className="plain" id={textId}>{text}</span>
          </label>
          <p className="muted note-about">{HEADINGS[heading]}</p>
        </>
      )}
      {line.action === "remove" && wrote && wrote !== "you" && <p>{WROTE[wrote]}</p>}
      {line.flags.map((flag) => <p key={flag} className="warn">{(line.action === "remove" ? REMOVAL_FLAGS : FLAGS)[flag]}</p>)}
      {line.action === "remove" && <p>Because of the new line above:</p>}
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
