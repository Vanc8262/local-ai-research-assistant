import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { ApiError, isConnection, getLeaving, getNotes, getProject, makeProjectPrivate, makeProjectPublic } from "./api";
import { number } from "./format";
import { thePC } from "./google";
import { isOutside } from "./outside";
import type { OpenProject, Privacy } from "./types";

export const DOUBLE_CLICK_MS = 500;
export const AT_GOOGLE_FREE = "On Google's free tier, Google may use what is sent to improve its products, and people may read it. "
  + "What was sent cannot be called back.";

/** Beside the name of a public project, wherever that stands. */
export const PublicMark = ({ privacy }: { privacy: Privacy | undefined }) =>
  (privacy === "public" ? <>{" "}<span className="public-mark">Public</span></> : null);

type Props = { project: OpenProject; offline: boolean; onChanged: () => void };

/** On a project's start screen: whether it is public, and the button that changes that. Only the desktop can make it public. */
export function ProjectPrivacy({ project, offline, onChanged }: Props) {
  const isPublic = project.privacy === "public";
  const [asking, setAsking] = useState<OpenProject | null>(null); // the project as it was when its words were shown
  const [sending, setSending] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const changedAt = useRef(-Infinity);
  const part = useRef<HTMLDivElement>(null);
  const button = useRef<HTMLButtonElement>(null);

  async function press() {
    if (sending || performance.now() - changedAt.current < DOUBLE_CLICK_MS) return; // the second click of a double one
    setProblem(null);
    if (!isPublic) {
      button.current?.focus(); // Safari does not at a click, and the dialog gives the keyboard back to what has it
      return setAsking(project);
    }
    setSending(true);
    try {
      await makeProjectPrivate(project.id);
      changedAt.current = performance.now();
      if (isOutside() && document.activeElement === button.current) part.current?.focus(); // the button goes
      onChanged();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setProblem(error.message);
      if (error.status === 404 || isConnection(error)) onChanged(); // after a lost answer it may be private by now
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="project-privacy" ref={part} tabIndex={-1}>
      <p role="status">{isPublic ? "Public: Gemini can be used in its public chats." : `Private: nothing in this project leaves ${thePC()}.`}</p>
      {(isPublic || !isOutside()) && ( // one button, so the keyboard keeps its place
        <button type="button" className="button" ref={button} disabled={offline} aria-disabled={sending || undefined}
          aria-haspopup={isPublic ? undefined : "dialog"} onClick={press}>{isPublic ? "Make private" : "Make public"}</button>
      )}
      {sending && <span className="working" role="status">Making it private.</span>}
      {problem && <p className="problem" role="alert">{problem}</p>}
      {/* Outside the page's parts: they are moved when the window becomes narrow, and a dialog that is moved keeps nothing in. */}
      {asking && createPortal(<GoPublic project={asking} onChanged={onChanged} onClosed={() => setAsking(null)} />, document.body)}
    </div>
  );
}

type DialogProps = {
  project: OpenProject; // as it was when the dialog was opened: nothing else is agreed to
  onChanged: () => void;
  onClosed: () => void;
};

/** Says what may leave the PC once the project is public, and asks. */
function GoPublic({ project, onChanged, onClosed }: DialogProps) {
  const [read, setRead] = useState(project);
  const [problem, setProblem] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const busy = useRef(false); // set at once, so the second press of a double one finds it
  const shownAt = useRef(-Infinity); // when the words to read came, the first ones or others in their place
  const dialog = useRef<HTMLDialogElement>(null);
  const cancel = useRef<HTMLButtonElement>(null);
  const alert = useRef<HTMLParagraphElement>(null);
  const headingId = useId();
  const warningId = useId();

  useEffect(() => {
    if (!dialog.current!.open) dialog.current!.showModal();
    shownAt.current = performance.now();
    cancel.current?.focus({ preventScroll: true });
  }, []);
  useEffect(() => { if (problem) alert.current?.scrollIntoView?.({ block: "nearest" }); }, [problem]);

  async function agree() {
    if (busy.current || performance.now() - shownAt.current < DOUBLE_CLICK_MS) return;
    busy.current = true;
    setSending(true);
    setProblem(null);
    try {
      await makeProjectPublic(read.id, read.shown);
      onChanged();
      dialog.current?.close();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (isConnection(error)) onChanged(); // it may be public by now
      await showAgain(error);
    } finally {
      busy.current = false;
      setSending(false);
    }
  }

  /** Other words are agreed to only after they were shown. */
  async function showAgain(refusal: ApiError) {
    try {
      if (refusal.code === "shown_changed") {
        setRead(await getProject(read.id));
        shownAt.current = performance.now();
      }
      setProblem(refusal.message);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setProblem(error.message);
    }
  }

  return (
    <dialog className="dialog" ref={dialog} aria-labelledby={headingId} aria-describedby={warningId} onClose={onClosed}
      onCancel={(event) => { if (busy.current) event.preventDefault(); }}>
      <div className="dialog-inside">
        <div className="dialog-head"><h2 className="dialog-heading" id={headingId}>Make {read.name} public</h2></div>
        {/* Long instructions scroll here, also by keyboard. The warning and the buttons stay in view. */}
        <div className="dialog-body dialog-step" tabIndex={0} role="group" aria-label="What becomes public">
          {problem && <p className="problem" role="alert" ref={alert}>{problem}</p>}
          <FromBefore projectId={read.id} />
          <Part heading="What may leave this PC">
            <li>Files as they are on GitHub now, in a public repo</li>
            <li>What you write in public chats, and the answers there</li>
            <li>Lines you add to the notes from now on</li>
            <li>The names of its repos, to ask GitHub which files are public</li>
            <li>The project's name, topic and instructions, which are:</li>
          </Part>
          <dl className="summary public-words">
            <dt className="muted">Name</dt><dd className="plain">{read.name}</dd>
            <dt className="muted">Topic</dt><dd className="plain">{read.topic || "None"}</dd>
            <dt className="muted">Instructions</dt><dd className="plain">{read.instructions || "None"}</dd>
          </dl>
          <Part heading="What stays on this PC">
            <li>The chats from before</li>
            <li>The lines of the notes from before, unless you released them or wrote them while it was public</li>
            <li>Files in folders, and changes and files that are not on GitHub, unless you released them</li>
          </Part>
        </div>
        <div className="dialog-foot actions">
          <p className="problem" id={warningId}>{AT_GOOGLE_FREE}</p>
          <button type="button" className="button is-main" aria-disabled={sending || undefined} onClick={agree}>Make public</button>
          <button type="button" className="button" ref={cancel} aria-disabled={sending || undefined}
            onClick={() => { if (!busy.current) dialog.current?.close(); }}>Cancel</button>
          {sending && <span className="working" role="status">Making it public.</span>}
        </div>
      </div>
    </dialog>
  );
}

type Before = { files: string[]; lines: string[]; more: boolean };

/** What was released when the project was public before, and may leave again as soon as it is public. */
function FromBefore({ projectId }: { projectId: string }) {
  const [before, setBefore] = useState<Before | "failed" | null>(null); // null while it is looked for
  useEffect(() => {
    let current = true;
    Promise.all([getLeaving(projectId), getNotes(projectId)]).then(([{ places, released, more_released }, { lines }]) => {
      if (current) setBefore({ files: released.map(({ place_id, path }) => `${places.find(({ id }) => id === place_id)?.name ?? "?"}/${path}`),
        lines: lines.filter(({ mark }) => mark === "cloud").map(({ text }) => text), more: more_released > 0 });
    }, (error) => {
      if (!(error instanceof ApiError)) throw error;
      if (current) setBefore("failed");
    });
    return () => { current = false; };
  }, [projectId]);

  if (before === null || before === "failed") {
    return (
      <p role="status">Files and lines that could leave before may leave again at once. {before === null
        ? <span className="working">Looking for them. This can take half a minute.</span>
        : <span className="warn">The app could not look whether there are any.</span>}</p>
    );
  }
  const { files, lines, more } = before;
  if (files.length + lines.length === 0) return <p className="muted" role="status">No file was released before, and no line of the notes may leave yet.</p>;
  const counts = [files.length > 0 && `${more ? "at least " : ""}${number(files.length, "file")}`,
    lines.length > 0 && `${number(lines.length, "line")} of the notes`].filter(Boolean).join(" and ");
  return (
    <div className="summary">
      <p role="status">{`From before, ${counts} may leave again at once:`}</p>
      <ul className="from-before" aria-label="May leave again">{[...files, ...lines].map((text, at) => <li key={at}>{text}</li>)}</ul>
      <p className="muted">You can take them back once the project is public, before you ask anything.</p>
    </div>
  );
}

function Part({ heading, children }: { heading: string; children: ReactNode }) {
  const id = useId();
  return (
    <div className="public-part">
      <h3 className="app-side-heading" id={id}>{heading}</h3>
      <ul aria-labelledby={id}>{children}</ul>
    </div>
  );
}
