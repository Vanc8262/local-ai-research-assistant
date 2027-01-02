import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { CopyButton } from "./AnswerActions";
import { ApiError, noteVersion, noteVersions } from "./api";
import { dayOf, number, timeOf } from "./format";
import { thePC } from "./google";
import { DOUBLE_CLICK_MS } from "./GoPublic";
import { isOutside } from "./outside";
import { LineForm } from "./SaveNote";
import type { NoteHeading, NoteLine, NotePage, NoteVersion, Privacy, WaitingDraft } from "./types";
import { HEADINGS, useNotes } from "./useNotes";

const WHO: Record<NoteLine["by"], string> = { you: "You", model: "Model", both: "Model, changed by you" };
/** Who wrote the line, and whether its words came from a model. */
const whoOf = ({ by, said }: NoteLine) => (by === "you" && said === "model" ? "You, from the model's answer" : WHO[by]);

type Props = {
  projectId: string;
  name: string; // of the project
  isPublic: boolean; // it too
  revision: number | undefined; // of the status, undefined while the app cannot be reached
  onChanged: () => void; // the status is out of date
  onOpenMessage: (chatId: string, messageId: string) => void;
  onOpenChat: (chatId: string) => void;
  listDrafts: boolean; // "Catch me up" lists the drafts that wait, when it is shown
};

/** A line being written for the page. `key` is another one for each form, and `privacy` what the page showed of the project
    when it was opened, or said after a refusal. */
type Adding = { key: number; text: string; heading: NoteHeading; privacy: Privacy };

/** The line being edited. `heading` is null until one is picked here. */
type Edit = {
  key: number;
  line: NoteLine; // as it was when the editing began
  text: string;
  heading: NoteHeading | null;
  was: string; // the text that saving may overwrite
  refused: boolean;
  privacy: Privacy; // as above
};

const ended = (title: string) => (title.endsWith("…") ? title : `${title}.`); // a long title was cut

const waiting = (lines: number, title: string) => (lines === 0 ? `A draft with no lines waits in ${ended(title)}`
  : `${number(lines, "drafted line")} ${lines === 1 ? "waits" : "wait"} in ${ended(title)}`);

const about = (line: NoteLine) => `${dayOf(line.at)} · ${whoOf(line)}`;

/** The page's headings that have lines, each with its own. */
const grouped = (lines: NoteLine[]) => (Object.keys(HEADINGS) as NoteHeading[])
  .map((heading) => ({ heading, lines: lines.filter((line) => line.heading === heading) }))
  .filter((group) => group.lines.length > 0);

function markdown(name: string, lines: NoteLine[]): string {
  const parts = grouped(lines).map((group) => [`## ${HEADINGS[group.heading]}`, "",
    ...group.lines.map((line) => `- ${line.text} (${dayOf(line.at)}, ${whoOf(line)})`), ""].join("\n"));
  return [`# ${name} notes`, "", ...parts].join("\n");
}

/** On a project's start screen: its notes page, and what can be done with it. */
export function Notes({ projectId, name, isPublic, revision, onChanged, onOpenMessage, onOpenChat, listDrafts }: Props) {
  const { page, problem, add, change, mark, remove, restore, forgetProblem } = useNotes(projectId, revision);
  const [adding, setAdding] = useState<Adding | null>(null);
  const [edit, setEdit] = useState<Edit | null>(null);
  const [versions, setVersions] = useState(false);
  const [saving, setSaving] = useState<number | null>(null); // the form that is being saved
  const [refusedBy, setRefusedBy] = useState<number | null>(null); // and the one that the last refusal is about
  const [said, setSaid] = useState(""); // what was done, to a screen reader
  const keys = useRef(0); // of the forms
  const current = useRef(0); // the key of the one on the page, for a save that waited
  const pressed = useRef(0); // the form that a press has just opened
  const marked = useRef({ line: "", at: -Infinity }); // the last one
  const section = useRef<HTMLElement>(null);
  const addButton = useRef<HTMLButtonElement>(null);
  const versionsButton = useRef<HTMLButtonElement>(null);
  const toFocus = useRef<(() => HTMLElement | null) | null>(null); // once it is on the page
  const privacy: Privacy = isPublic ? "public" : "private";
  const headingId = useId();
  const editId = useId();
  const textId = useId();
  const whyId = useId();

  useEffect(() => { pressed.current = 0; }); // after the form's own effects
  useEffect(() => {
    const found = toFocus.current?.();
    if (!found) return;
    found.focus();
    toFocus.current = null;
  });

  const now = edit && page?.lines.find((line) => line.id === edit.line.id);
  // After a refusal the line has been read again, and is in view: saving once more may take its place.
  if (edit?.refused && now) setEdit({ ...edit, was: now.text, refused: false });

  // What is typed in a form, or on its way to the app, is not replaced by another form.
  const form = edit ?? adding;
  const typed = adding ? adding.text.trim() !== ""
    : edit !== null && (edit.text !== edit.line.text || (edit.heading !== null && edit.heading !== edit.line.heading));
  const locked = typed || (form !== null && saving === form.key);
  const inForm = form !== null && refusedBy === form.key; // else a refusal stands under the buttons

  /** One form at a time. */
  function start(line: NoteLine | null) {
    if (locked) return;
    forgetProblem();
    const key = ++keys.current;
    current.current = pressed.current = key;
    setAdding(line ? null : { key, text: "", heading: "decisions", privacy });
    setEdit(line && { key, line, text: line.text, heading: null, was: line.text, refused: false, privacy });
  }

  function close() {
    forgetProblem();
    current.current = 0;
    const id = edit && `${editId}${edit.line.id}`;
    toFocus.current = id ? () => document.getElementById(id) ?? section.current : () => addButton.current;
    setAdding(null);
    setEdit(null);
  }

  /** Closes or marks only the form that was sent: another can have taken its place meanwhile. */
  async function save(key: number, work: () => ReturnType<typeof add>) {
    setSaving(key);
    const { done, privacy: now } = await work();
    setSaving((old) => (old === key ? null : old));
    if (!done) {
      setRefusedBy(key);
      setEdit((old) => (old?.key === key ? { ...old, refused: true, privacy: now ?? old.privacy } : old));
      setAdding((old) => (old?.key === key ? { ...old, privacy: now ?? old.privacy } : old));
      if (now) onChanged(); // the page did not know that yet
      return;
    }
    onChanged();
    if (current.current === key) close();
  }

  const saveNew = () => save(adding!.key, () => add({ heading: adding!.heading, text: adding!.text, message_id: null, quote: "",
    privacy: adding!.privacy }));

  const saveEdit = () => {
    const { key, line, text, heading, was, privacy } = edit!;
    return save(key, () => change(line.id, { old_text: was, heading: heading ?? now?.heading ?? line.heading, text, privacy }));
  };

  async function removeLine(id: string) {
    setSaid("");
    if (!(await remove(id)).done) return setRefusedBy(null);
    onChanged();
    setSaid("Line removed.");
    section.current?.focus(); // the button went with the line
  }

  /** One button for both, so the keyboard keeps its place. */
  async function markLine(line: NoteLine) {
    if (marked.current.line === line.id && performance.now() - marked.current.at < DOUBLE_CLICK_MS) return; // the second click of a double one
    const mayLeave = line.mark !== "cloud";
    setSaid("");
    const { done } = await mark(line.id, mayLeave, line.text);
    onChanged(); // also when it was refused: the project may be private by now
    if (!done) return setRefusedBy(null);
    marked.current = { line: line.id, at: performance.now() };
    setSaid(mayLeave ? "Gemini may read this line now." : `This line stays on ${thePC()} again.`);
  }

  async function bringBack(version: number) {
    const { done } = await restore(version, privacy);
    onChanged(); // also when it was refused: the project can be another by now
    if (!done) return setRefusedBy(null);
    setVersions(false);
    toFocus.current = () => versionsButton.current;
  }

  const editor = edit && (
    <LineForm key={edit.key} label="Edit the line" text={edit.text} heading={edit.heading ?? now?.heading ?? edit.line.heading}
      problem={inForm ? problem : null} takesKeyboard={pressed.current === edit.key}
      gone={page !== null && !now}
      note={page && !now ? <p className="next">This line was removed meanwhile. Copy your text if you still need it.</p>
        : now && <>
          {now.text !== edit.line.text && <p className="next plain">It now reads: {now.text}</p>}
          {isPublic && now.mark === "cloud" && <p className="next">This line may leave {thePC()}, also with your new words.</p>}
        </>}
      onText={(text) => { setEdit({ ...edit, text }); forgetProblem(); }}
      onHeading={(heading) => setEdit({ ...edit, heading })} onSave={saveEdit} onCancel={close} />
  );

  return (
    <section className="notes" aria-labelledby={headingId} ref={section} tabIndex={-1}>
      <h2 className="notes-heading" id={headingId}>Notes</h2>
      {listDrafts && <WaitingDrafts drafts={page?.drafts ?? []} onOpenChat={onOpenChat} />}
      {page && (
        <div className="actions">
          <button type="button" className="button" ref={addButton} aria-expanded={adding !== null} aria-disabled={locked || undefined}
            aria-describedby={locked ? whyId : undefined} onClick={() => (adding && !locked ? close() : start(null))}>Add a line</button>
          {page.lines.length > 0 && <CopyButton text={markdown(name, page.lines)} label="Copy as Markdown" />}
          {page.number > 1 && (
            <button type="button" className="button" ref={versionsButton} aria-expanded={versions}
              onClick={() => { forgetProblem(); setVersions(!versions); }}>Earlier versions</button>
          )}
        </div>
      )}
      {/* Its place is kept while a form is open, so the form does not move down under the typing. */}
      {form && <p className={locked ? "muted" : "muted is-unseen"} id={whyId}>Save or cancel the line you are writing first.</p>}
      {adding && (
        <LineForm key={adding.key} label="Add a line" text={adding.text} heading={adding.heading} problem={inForm ? problem : null}
          takesKeyboard={pressed.current === adding.key}
          note={isPublic && <p className="next">This line may leave {thePC()}.</p>} onText={(text) => { setAdding({ ...adding, text }); forgetProblem(); }}
          onHeading={(heading) => setAdding({ ...adding, heading })} onSave={saveNew} onCancel={close} />
      )}
      {problem && !inForm && <p className="problem" role="alert">{problem}</p>}
      {edit && page && !now && editor}
      {versions && page && <Versions projectId={projectId} number={page.number} onRestore={bringBack} />}
      {page?.lines.length === 0 && <p className="muted">No notes yet. Press Save to notes under a message, or add a line here.</p>}
      <p className="for-screen-readers" role="status">{said}</p>
      {page && <Lines page={page} editing={edit?.line.id} editor={editor} textId={textId} showMarks={isPublic} actions={(line) => (
        <div className="actions">
          {line.chat_id && line.message_id && (
            <button type="button" className="button" aria-describedby={`${textId}${line.id}`}
              onClick={() => onOpenMessage(line.chat_id!, line.message_id!)}>Open message</button>
          )}
          <button type="button" className="button" id={`${editId}${line.id}`} aria-disabled={locked || undefined}
            aria-describedby={locked ? `${textId}${line.id} ${whyId}` : `${textId}${line.id}`} onClick={() => start(line)}>Edit</button>
          {isPublic && !isOutside() && (
            <button type="button" className="button" aria-describedby={`${textId}${line.id}`} onClick={() => markLine(line)}>
              {line.mark === "cloud" ? "Keep this line on this PC" : "Let Gemini read this line"}
            </button>
          )}
          <button type="button" className="button" aria-describedby={`${textId}${line.id}`} onClick={() => removeLine(line.id)}>Remove</button>
        </div>
      )} />}
    </section>
  );
}

/** The chats whose draft of notes waits to be approved. */
export function WaitingDrafts({ drafts, onOpenChat }: { drafts: WaitingDraft[]; onOpenChat: (chatId: string) => void }) {
  const textId = useId();
  if (drafts.length === 0) return null;
  return (
    <ul className="file-list" aria-label="Drafts that wait">
      {drafts.map(({ chat_id, title, lines }) => (
        <li className="file note-line" key={chat_id}>
          <p className="next plain" id={`${textId}${chat_id}`}>{waiting(lines, title)}</p>
          <div className="actions">
            <button type="button" className="button" aria-describedby={`${textId}${chat_id}`} onClick={() => onOpenChat(chat_id)}>Open chat</button>
          </div>
        </li>
      ))}
    </ul>
  );
}

type LinesProps = {
  page: NotePage;
  editing?: string; // the id of the line that `editor` takes the place of
  editor?: ReactNode;
  showMarks?: boolean; // whether a line may leave the PC
  textId?: string; // before a line's id: its text, which its buttons are described by
  actions?: (line: NoteLine) => ReactNode;
};

/** The lines under their headings, as plain text: they can come from a model or a file. */
function Lines({ page, editing, editor, showMarks, textId, actions }: LinesProps) {
  return grouped(page.lines).map(({ heading, lines }) => (
    <div className="notes-group" key={heading}>
      <h3 className="notes-group-heading">{HEADINGS[heading]}</h3>
      <ul className="file-list">
        {lines.map((line) => (
          <li className="file note-line" key={line.id}>
            {line.id === editing ? editor : (
              <>
                <p className="plain" id={textId && `${textId}${line.id}`}>{line.text}</p>
                <p className="muted note-about">{about(line)}{showMarks && ` · ${line.mark === "cloud" ? "may leave" : "stays on"} ${thePC()}`}</p>
                {actions?.(line)}
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  ));
}

type VersionsProps = { projectId: string; number: number; onRestore: (version: number) => void };

const when = (at: string) => `${dayOf(at)}, ${timeOf(at)}`;

/** The versions before the page as it is, newest first. One can be read, and brought back. */
function Versions({ projectId, number: latest, onRestore }: VersionsProps) {
  const [list, setList] = useState<NoteVersion[] | null>(null);
  const [opened, setOpened] = useState<NotePage | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const wanted = useRef(0); // the version pressed last, whose answer alone counts

  async function ask<T>(work: Promise<T>, take: (found: T) => void, counts = () => true) {
    setProblem(null);
    try {
      const found = await work;
      if (counts()) take(found);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (counts()) setProblem(error.message);
    }
  }
  useEffect(() => { ask(noteVersions(projectId), setList); }, [projectId, latest]);

  return (
    <div className="confirm">
      <p>Removed lines stay in earlier versions.</p>
      {problem && <p className="problem" role="alert">{problem}</p>}
      {!list && !problem && <p className="muted" role="status">Opening the list.</p>}
      <ul className="actions source-list" aria-label="Earlier versions">
        {list?.filter((version) => version.number !== latest).map((version) => (
          <li key={version.number}>
            <button type="button" className="button" aria-pressed={opened?.number === version.number}
              onClick={() => {
                wanted.current = version.number;
                ask(noteVersion(projectId, version.number), setOpened, () => wanted.current === version.number);
              }}>
              {when(version.at)}, {number(version.count, "line")}
            </button>
          </li>
        ))}
      </ul>
      {opened && opened.number !== latest && (
        <div className="notes-version" role="group" aria-label={`Version of ${when(opened.at!)}`}>
          {opened.lines.length === 0 && <p className="muted">This version has no lines.</p>}
          <Lines page={opened} />
          <div className="actions">
            <button type="button" className="button" onClick={() => onRestore(opened.number)}>Bring this version back</button>
          </div>
        </div>
      )}
    </div>
  );
}
