import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { CopyButton } from "./AnswerActions";
import { ApiError, noteVersion, noteVersions } from "./api";
import { dayOf, number } from "./format";
import { LineForm } from "./SaveNote";
import type { NoteHeading, NoteLine, NotePage, NoteVersion } from "./types";
import { HEADINGS, useNotes } from "./useNotes";

const WHO: Record<NoteLine["by"], string> = { you: "You", model: "Model", both: "Model, changed by you" };

type Props = {
  projectId: string;
  name: string; // of the project
  revision: number | undefined; // of the status, undefined while the app cannot be reached
  onOpenMessage: (chatId: string, messageId: string) => void;
};

/** The line being edited. `heading` is null until one is picked here. */
type Edit = {
  line: NoteLine; // as it was when the editing began
  text: string;
  heading: NoteHeading | null;
  was: string; // the text that saving may overwrite
  refused: boolean;
};

const about = ({ at, by }: NoteLine) => `${dayOf(at)} · ${WHO[by]}`;

/** The page's headings that have lines, each with its own. */
const grouped = (lines: NoteLine[]) => (Object.keys(HEADINGS) as NoteHeading[])
  .map((heading) => ({ heading, lines: lines.filter((line) => line.heading === heading) }))
  .filter((group) => group.lines.length > 0);

function markdown(name: string, lines: NoteLine[]): string {
  const parts = grouped(lines).map((group) => [`## ${HEADINGS[group.heading]}`, "",
    ...group.lines.map((line) => `- ${line.text} (${dayOf(line.at)}, ${WHO[line.by]})`), ""].join("\n"));
  return [`# ${name} notes`, "", ...parts].join("\n");
}

/** On a project's start screen: its notes page, and what can be done with it. */
export function Notes({ projectId, name, revision, onOpenMessage }: Props) {
  const { page, problem, add, change, remove, restore, forgetProblem } = useNotes(projectId, revision);
  const [adding, setAdding] = useState<{ text: string; heading: NoteHeading } | null>(null);
  const [edit, setEdit] = useState<Edit | null>(null);
  const [versions, setVersions] = useState(false);
  const section = useRef<HTMLElement>(null);
  const addButton = useRef<HTMLButtonElement>(null);
  const versionsButton = useRef<HTMLButtonElement>(null);
  const toFocus = useRef<(() => HTMLElement | null) | null>(null); // once it is on the page
  const headingId = useId();
  const editId = useId();

  useEffect(() => {
    const found = toFocus.current?.();
    if (!found) return;
    found.focus();
    toFocus.current = null;
  });

  const now = edit && page?.lines.find((line) => line.id === edit.line.id);
  // After a refusal the line has been read again, and is in view: saving once more may take its place.
  if (edit?.refused && now) setEdit({ ...edit, was: now.text, refused: false });

  /** One form at a time, so a refusal stands beside what was refused. */
  function start(line: NoteLine | null) {
    forgetProblem();
    setAdding(line ? null : { text: "", heading: "decisions" });
    setEdit(line && { line, text: line.text, heading: null, was: line.text, refused: false });
  }

  function close() {
    forgetProblem();
    const id = edit && `${editId}${edit.line.id}`;
    toFocus.current = id ? () => document.getElementById(id) ?? section.current : () => addButton.current;
    setAdding(null);
    setEdit(null);
  }

  async function saveNew() {
    if (await add({ ...adding!, message_id: null, quote: "" })) close();
  }

  async function saveEdit() {
    const { line, text, heading, was } = edit!;
    if (await change(line.id, { old_text: was, heading: heading ?? now?.heading ?? line.heading, text })) close();
    else setEdit((old) => old && { ...old, refused: true });
  }

  async function removeLine(id: string) {
    if (await remove(id)) section.current?.focus(); // the button went with the line
  }

  async function bringBack(version: number) {
    if (!await restore(version)) return;
    setVersions(false);
    toFocus.current = () => versionsButton.current;
  }

  const editor = edit && (
    <LineForm label="Edit the line" text={edit.text} heading={edit.heading ?? now?.heading ?? edit.line.heading} problem={problem}
      gone={page !== null && !now}
      note={page && !now ? <p className="next">This line was removed meanwhile. Copy your text if you still need it.</p>
        : now && now.text !== edit.line.text && <p className="next plain">It now reads: {now.text}</p>}
      onText={(text) => { setEdit({ ...edit, text }); forgetProblem(); }}
      onHeading={(heading) => setEdit({ ...edit, heading })} onSave={saveEdit} onCancel={close} />
  );

  return (
    <section className="notes" aria-labelledby={headingId} ref={section} tabIndex={-1}>
      <h2 className="notes-heading" id={headingId}>Notes</h2>
      {page && (
        <div className="actions">
          <button type="button" className="button" ref={addButton} aria-expanded={adding !== null}
            onClick={() => (adding ? close() : start(null))}>Add a line</button>
          {page.lines.length > 0 && <CopyButton text={markdown(name, page.lines)} label="Copy as Markdown" />}
          {page.number > 0 && (
            <button type="button" className="button" ref={versionsButton} aria-expanded={versions}
              onClick={() => { forgetProblem(); setVersions(!versions); }}>Earlier versions</button>
          )}
        </div>
      )}
      {adding && (
        <LineForm label="Add a line" {...adding} problem={problem} onText={(text) => { setAdding({ ...adding, text }); forgetProblem(); }}
          onHeading={(heading) => setAdding({ ...adding, heading })} onSave={saveNew} onCancel={close} />
      )}
      {problem && !adding && !edit && <p className="problem" role="alert">{problem}</p>}
      {edit && page && !now && editor}
      {versions && page && <Versions projectId={projectId} number={page.number} onRestore={bringBack} />}
      {page?.lines.length === 0 && <p className="muted">No notes yet. Press Save to notes under a message, or add a line here.</p>}
      {page && <Lines page={page} editing={edit?.line.id} editor={editor} actions={(line) => (
        <div className="actions">
          {line.chat_id && line.message_id && (
            <button type="button" className="button" onClick={() => onOpenMessage(line.chat_id!, line.message_id!)}>Open message</button>
          )}
          <button type="button" className="button" id={`${editId}${line.id}`} onClick={() => start(line)}>Edit</button>
          <button type="button" className="button" onClick={() => removeLine(line.id)}>Remove</button>
        </div>
      )} />}
    </section>
  );
}

type LinesProps = {
  page: NotePage;
  editing?: string; // the id of the line that `editor` takes the place of
  editor?: ReactNode;
  actions?: (line: NoteLine) => ReactNode;
};

/** The lines under their headings, as plain text: they can come from a model or a file. */
function Lines({ page, editing, editor, actions }: LinesProps) {
  return grouped(page.lines).map(({ heading, lines }) => (
    <div className="notes-group" key={heading}>
      <h3 className="notes-group-heading">{HEADINGS[heading]}</h3>
      <ul className="file-list">
        {lines.map((line) => (
          <li className="file note-line" key={line.id}>
            {line.id === editing ? editor : (
              <>
                <p className="plain">{line.text}</p>
                <p className="muted note-about">{about(line)}</p>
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

/** The versions before this one and this one, newest first. One can be read, and brought back. */
function Versions({ projectId, number: latest, onRestore }: VersionsProps) {
  const [list, setList] = useState<NoteVersion[] | null>(null);
  const [opened, setOpened] = useState<NotePage | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  async function ask<T>(work: Promise<T>, take: (found: T) => void) {
    setProblem(null);
    try {
      take(await work);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setProblem(error.message);
    }
  }
  useEffect(() => { ask(noteVersions(projectId), setList); }, [projectId, latest]);

  return (
    <div className="confirm">
      <p>Removed lines stay in earlier versions.</p>
      {problem && <p className="problem" role="alert">{problem}</p>}
      {!list && !problem && <p className="muted" role="status">Opening the list.</p>}
      <ul className="actions source-list" aria-label="Earlier versions">
        {list?.map((version) => (
          <li key={version.number}>
            <button type="button" className="button" aria-pressed={opened?.number === version.number}
              onClick={() => ask(noteVersion(projectId, version.number), setOpened)}>
              {dayOf(version.at)}, {number(version.count, "line")}
            </button>
          </li>
        ))}
      </ul>
      {opened && (
        <div className="notes-version" role="group" aria-label={`Version of ${dayOf(opened.at!)}`}>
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
