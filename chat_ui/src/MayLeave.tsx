import { type ReactNode, type RefObject, useEffect, useId, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { ApiError, releaseFiles, takeBackFile } from "./api";
import { number } from "./format";
import { DOUBLE_CLICK_MS } from "./GoPublic";
import type { HeldFile, Leaving } from "./types";
import { nameKey, useLeaving } from "./useLeaving";

/* Only on the desktop: a phone or laptop gets nothing of this. */

type Props = {
  projectId: string;
  revision: number | undefined; // of the status, undefined while the app cannot be reached
  onChanged: () => void; // the status is out of date
};
type State = ReturnType<typeof useLeaving>;

/** On a public project's start screen: how many files may leave the PC, and the way to the list. */
export function MayLeave({ waiting, onChanged, ...project }: Props & { waiting: boolean }) { // waiting: for the first reading
  const state = useLeaving(project.projectId, project.revision, waiting);
  return (
    <div className="may-leave">
      {waiting ? <p className="muted" role="status">How many files may leave this PC is shown once the files are read.</p> : <Count state={state} />}
      {!waiting && <Opener projectId={project.projectId} state={state} onChanged={onChanged}>Show the files</Opener>}
      <Trouble state={state} />
    </div>
  );
}

/** Under an answer for which files were held back: a link to the same list. It looks only once it is opened. */
export function HeldBackLink({ projectId, revision, onChanged }: Props) {
  const [open, setOpen] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  return (
    <>
      <button type="button" className="link" ref={button} aria-haspopup="dialog" onClick={() => {
        button.current!.focus(); // as in GoPublic
        setOpen(true);
      }}>Show what is held back</button>
      {open && <LookingList projectId={projectId} revision={revision} onChanged={onChanged} onClosed={() => setOpen(false)} />}
    </>
  );
}

function LookingList({ onClosed, onChanged, projectId, revision }: Props & { onClosed: () => void }) {
  const state = useLeaving(projectId, revision);
  return <List projectId={projectId} state={state} onChanged={onChanged} onClosed={onClosed} />;
}

type OpenerProps = { projectId: string; state: State; onChanged: () => void; children: ReactNode };

function Opener({ children, ...list }: OpenerProps) {
  const [open, setOpen] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  return (
    <>
      <button type="button" className="button" ref={button} aria-haspopup="dialog" onClick={() => {
        button.current!.focus();
        setOpen(true);
      }}>{children}</button>
      {open && <List {...list} onClosed={() => setOpen(false)} />}
    </>
  );
}

/** One that may be old by now says so. */
function Count({ state: { leaving, fresh, looking } }: { state: State }) {
  const sum = (of: "may_leave" | "held_back") => leaving!.places.reduce((all, place) => all + place[of], 0);
  const count = leaving && ofFiles(sum("may_leave"), sum("held_back"));
  return (
    <p role="status">
      {count && (fresh ? `May leave this PC: ${count}.` : `At the last look, ${count} could leave this PC.`)}
      {count && looking && " "}
      {looking && <span className="working">{count ? "Looking again."
        : "Looking which files may leave this PC. In a big project this can take half a minute."}</span>}
    </p>
  );
}

const ofFiles = (may: number, held: number) => `${may.toLocaleString("en-US")} of ${number(may + held, "file")}`;

function Trouble({ state: { problem, look } }: { state: State }) {
  return problem && (
    <>
      <p className="problem" role="alert">{problem}</p>
      <div className="actions"><button type="button" className="button" onClick={look}>Look again</button></div>
    </>
  );
}

type Reason = { heading: string; text: string };
/** Why files stay, in the order on the page. The first three can be released. */
const REASONS = {
  changed: { heading: "Changed", text: "Not the same as on GitHub, or as when you released them." },
  not_on_github: { heading: "Not on GitHub", text: "The app did not find them in a public repo." },
  folder: { heading: "In a folder", text: "Files in folders stay here until you release them." },
  moving: { heading: "Just changed", text: "They changed while the app was looking. Look again to see them as they are." },
  partly: { heading: "Read only in part", text: "The app does not know what is in the rest, so they cannot be released." },
  key: { heading: "A key or password", text: "Something in them looks like one, so they always stay here." },
  other: { heading: "Stays here", text: "The app cannot tell whether they may leave." },
} satisfies Record<string, Reason>;

/** Whatever is not known to be fine has no tick. */
function reasonOf({ why, sha }: HeldFile): keyof typeof REASONS {
  if (why === "changed" && sha === null) return "moving";
  if (["changed", "not_on_github", "folder"].includes(why)) return sha === null ? "other" : why;
  return why === "partly" || why === "key" ? why : "other";
}
const canRelease = (file: HeldFile) => ["changed", "not_on_github", "folder"].includes(reasonOf(file));

const GITHUB: Record<Leaving["places"][number]["github"], string> = {
  public: "Public on GitHub",
  no: "No repo on GitHub that the app knows",
  unknown: "GitHub did not say that it is public. It may be private there, or GitHub could not be asked",
};

type ListProps = { projectId: string; state: State; onChanged: () => void; onClosed: () => void };

/** Each folder and repo, the files that were released, and those held back with the reason. A file is released with a tick
    and the button, as it was when it was ticked. */
function List({ projectId, state, onChanged, onClosed }: ListProps) {
  const { leaving, looking, offline, look, mark } = state;
  const [ticked, setTicked] = useState<Map<string, HeldFile>>(new Map());
  const [refused, setRefused] = useState<Set<string>>(new Set()); // not released, as they had changed
  const [sending, setSending] = useState<string | null>(null); // what is being done
  const [done, setDone] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const busy = useRef(false); // set at once, so the second press of a double one finds it
  const tookBackAt = useRef(-Infinity);
  const old = useRef<Set<string>>(new Set()); // said to have changed when the person asked for another look
  const dialog = useRef<HTMLDialogElement>(null);
  const result = useRef<HTMLParagraphElement>(null);
  const headingId = useId();
  useEffect(() => { if (!dialog.current!.open) dialog.current!.showModal(); }, []);
  useEffect(() => { if (done) result.current?.focus(); }, [done]); // the pressed button goes, or is off

  useEffect(() => { // another look has come
    const seen = old.current;
    old.current = new Set();
    const isOver = (key: string) => seen.has(key) || (leaving?.released.some((file) => nameKey(file) === key) ?? false);
    setTicked((before) => new Map([...before].filter(([key]) => !isOver(key))));
    setRefused((before) => new Set([...before].filter((key) => !isOver(key))));
  }, [leaving]);

  const names = new Map(leaving?.places.map(({ id, name }) => [id, name]));
  const nameOf = (file: HeldFile) => `${names.get(file.place_id) ?? "?"}/${file.path}`;
  const released = leaving?.released ?? [];
  const stay = leaving?.held ?? [];
  const chosen = stay.filter((file) => canRelease(file) && ticked.get(nameKey(file))?.sha === file.sha);
  const changed = (file: HeldFile) => refused.has(nameKey(file)) || (ticked.has(nameKey(file)) && ticked.get(nameKey(file))!.sha !== file.sha);

  function lookAgain() {
    old.current = new Set(stay.filter(changed).map(nameKey));
    look();
  }

  function tick(file: HeldFile, on: boolean) {
    const key = nameKey(file);
    old.current.delete(key);
    setTicked((old) => new Map([...old].filter(([other]) => other !== key).concat(on ? [[key, file]] : [])));
    setRefused((old) => new Set([...old].filter((other) => other !== key)));
  }

  /** Does one thing, and says how it went. `perhaps` is what may have happened when no answer came. */
  async function act(what: string, perhaps: string, work: () => Promise<string>) {
    if (busy.current || offline) return;
    busy.current = true;
    setSending(what);
    setDone(null);
    setProblem(null);
    try {
      setDone(await work());
      onChanged();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setProblem(error.code === "offline" ? `${error.message} ${perhaps}` : error.message);
      look(); // what is shown may not be so any more
      onChanged();
    } finally {
      busy.current = false;
      setSending(null);
    }
  }

  const release = (files: HeldFile[]) => act("Releasing.", `The ${files.length === 1 ? "file" : "files"} may have been released all the same.`, async () => {
    const { not_released } = await releaseFiles(projectId, files);
    const not = new Set(not_released.map(nameKey));
    const good = files.filter((file) => !not.has(nameKey(file)));
    setTicked((old) => new Map([...old].filter(([key]) => !files.some((file) => nameKey(file) === key))));
    setRefused(not);
    mark(good, true);
    return [good.length > 0 && `${number(good.length, "file")} ${good.length === 1 ? "was" : "were"} released.`,
      not.size > 0 && `${number(not.size, "file")} ${not.size === 1 ? "was" : "were"} not released.`].filter(Boolean).join(" ");
  });

  const takeBack = (file: HeldFile) => act("Taking it back.", "The file may have been taken back all the same.", async () => {
    await takeBackFile(projectId, file);
    tookBackAt.current = performance.now();
    mark([file], false);
    return `${nameOf(file)} was taken back.`;
  });

  const off = sending !== null || offline || undefined;
  return createPortal( // see GoPublic
    <dialog className="dialog" ref={dialog} aria-labelledby={headingId} onClose={onClosed}
      onCancel={(event) => { if (busy.current) event.preventDefault(); }}>
      <div className="dialog-inside">
        <div className="dialog-head">
          <h2 className="dialog-heading" id={headingId}>What may leave this PC</h2>
          <button type="button" className="button" aria-disabled={sending !== null || undefined}
            onClick={() => { if (!busy.current) dialog.current?.close(); }}>Close</button>
        </div>
        <div className="dialog-body">
          <div className="dialog-step leaving">
            <Count state={state} />
            {offline && <p className="problem" role="alert">The app cannot be reached.</p>}
            <Trouble state={{ ...state, look: lookAgain }} />
            {leaving && (
              <>
                <ul className="file-list" aria-label="Folders and repos">
                  {leaving.places.map(({ id, name, kind, github, may_leave, held_back }) => (
                    <li key={id} className="file">
                      <span className="file-line"><strong>{name}</strong>{" "}<span className="muted">{kind === "folder" ? "Folder" : "Repo"}</span></span>
                      <span className="muted">{kind === "folder" ? "Folders are not on GitHub" : GITHUB[github]}. </span>
                      <span>{`${ofFiles(may_leave, held_back)} may leave`}</span>
                    </li>
                  ))}
                </ul>
                {released.length > 0 && (
                  <Part heading="Released by you" text="They may leave as they are now. Each is held back again as soon as it changes.">
                    {(id) => (
                      <ul className="leaving-files" aria-labelledby={id}>
                        {released.map((file) => (
                          <li key={nameKey(file)} className="leaving-released">
                            <span>{nameOf(file)}</span>
                            <button type="button" className="button" aria-label={`Take back ${nameOf(file)}`} aria-disabled={off}
                              onClick={() => { // not at the second click of a double one: the next file is there by then
                                if (performance.now() - tookBackAt.current >= DOUBLE_CLICK_MS) takeBack(file);
                              }}>Take back</button>
                          </li>
                        ))}
                      </ul>
                    )}
                  </Part>
                )}
                <More count={leaving.more_released} what="released" listed={released.length} help="take some back" />
                {stay.length === 0 ? leaving.more === 0 && <p className="muted">No file is held back.</p> : (
                  <Part heading="Held back" text={stay.some(canRelease) ? "Tick the files that Gemini may read, then press Release. That counts for a "
                    + "file as it is now: once it changes, it is held back again." : "None of these can be released."} />
                )}
                {(Object.keys(REASONS) as (keyof typeof REASONS)[]).map((reason) => (
                  <Held key={reason} reason={REASONS[reason]} files={stay.filter((file) => reasonOf(file) === reason)} nameOf={nameOf}
                    isTicked={(file) => chosen.includes(file)} isChanged={changed} onTick={tick} />
                ))}
                <More count={leaving.more} what="held back" listed={stay.length} help={stay.some(canRelease) && "release some"} />
                {!looking && !state.problem && !offline && (
                  <div className="actions"><button type="button" className="button" onClick={lookAgain}>Look again</button></div>
                )}
              </>
            )}
          </div>
        </div>
        {(stay.some(canRelease) || sending || done || problem) && (
          <div className="dialog-foot actions">
            {problem && <p className="problem" role="alert">{problem}</p>}
            {done && <Done text={done} place={result} />}
            {stay.some(canRelease) && (
              <button type="button" className="button is-main" aria-disabled={off || chosen.length === 0 || undefined}
                onClick={() => { if (chosen.length > 0) release(chosen); }}>
                {chosen.length === 0 ? "Release as they are now"
                  : `Release ${number(chosen.length, "file")} as ${chosen.length === 1 ? "it is" : "they are"} now`}
              </button>
            )}
            {sending && <span className="working" role="status">{sending}</span>}
          </div>
        )}
      </div>
    </dialog>, document.body);
}

/** How many files are beyond the end of a list, and what brings them up. */
const More = ({ count, what, listed, help }: { count: number; what: string; listed: number; help: string | false }) => count > 0 && (
  <p className="muted">{`${number(count, "more file")} ${count === 1 ? "is" : "are"} ${what}. This list shows the first `
    + `${listed.toLocaleString("en-US")}${help ? `: when you ${help}, the next ones move up` : ""}.`}</p>
);

const Done = ({ text, place }: { text: string; place: RefObject<HTMLParagraphElement | null> }) =>
  <p className="leaving-done" tabIndex={-1} ref={place}>{text}</p>;

function Part({ heading, text, children }: Reason & { children?: (headingId: string) => ReactNode }) {
  const id = useId();
  return (
    <div className="public-part">
      <h3 className="app-side-heading" id={id}>{heading}</h3>
      <p className="muted">{text}</p>
      {children?.(id)}
    </div>
  );
}

type HeldProps = {
  reason: Reason;
  files: HeldFile[];
  nameOf: (file: HeldFile) => string;
  isTicked: (file: HeldFile) => boolean;
  isChanged: (file: HeldFile) => boolean;
  onTick: (file: HeldFile, on: boolean) => void;
};

/** The files that are held back for one reason. */
function Held({ reason, files, nameOf, isTicked, isChanged, onTick }: HeldProps) {
  const id = useId();
  if (files.length === 0) return null;
  return (
    <div className="leaving-reason" role="group" aria-labelledby={`${id}heading`} aria-describedby={`${id}text`}>
      <h4 id={`${id}heading`}>{reason.heading}</h4>
      <p className="muted" id={`${id}text`}>{reason.text}</p>
      <ul className="leaving-files">
        {files.map((file, at) => {
          const key = nameKey(file);
          if (!canRelease(file)) return <li key={key}>{nameOf(file)}</li>;
          const why = isChanged(file) ? `${id}${at}` : undefined;
          return (
            <li key={key}>
              <label className="check">
                <input type="checkbox" checked={isTicked(file)} aria-describedby={why}
                  onChange={(event) => onTick(file, event.target.checked)} />
                <span>{nameOf(file)}</span>
              </label>
              {why && <p className="warn" id={why}>Changed or taken back meanwhile. Look at it again, then tick it.</p>}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
