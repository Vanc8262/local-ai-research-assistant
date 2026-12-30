import { type FormEvent, type MouseEvent, useCallback, useEffect, useId, useRef, useState } from "react";
import { AddDetails, type Details, type Picked } from "./AddDetails";
import { type AddRequest, ApiError, findModels, lookForModels } from "./api";
import { fileSize } from "./format";
import type { Found, FoundFile, HubFile, Looked, Status } from "./types";

type Props = {
  status: Status | null; // the last one known
  onAdd: (request: AddRequest) => Promise<ApiError | null>; // why it was refused, or null
  onClosed: () => void;
};

/** The dialog that adds a model to the vault: where it comes from, which file, and what will be stored. */
export function AddModel({ status, onAdd, onClosed }: Props) {
  const [source, setSource] = useState<"pc" | "hub">("pc");
  const [picked, setPicked] = useState<Picked | null>(null);
  const [typed, setTyped] = useState<Record<string, Details>>({}); // by file, so Back loses nothing
  const found = useAsked<Found>();
  const looked = useAsked<Looked>();
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const body = useRef<HTMLDivElement>(null);
  const pickedButton = useRef<HTMLElement | null>(null);
  const headingId = useId();

  const { ask } = found;
  const find = useCallback(() => ask(findModels), [ask]);
  useEffect(() => {
    if (!dialog.current!.open) dialog.current!.showModal();
    find();
  }, [find]);

  useEffect(() => {
    if (picked) {
      body.current!.scrollTop = 0;
      heading.current?.focus();
    } else pickedButton.current?.focus(); // back at the list
  }, [picked]);

  function pick(what: Picked, event: MouseEvent<HTMLElement>) {
    pickedButton.current = event.currentTarget;
    setPicked(what);
  }

  async function add(request: AddRequest) {
    const refused = await onAdd(request);
    if (refused === null) dialog.current?.close(); // which also gives the keyboard's place back
    return refused;
  }

  const choice = (value: typeof source, text: string) => (
    <button type="button" className="button" aria-pressed={source === value} onClick={() => setSource(value)}>{text}</button>
  );
  return (
    <dialog className="dialog" ref={dialog} aria-labelledby={headingId} onClose={onClosed}>
      <div className="dialog-inside">
        <div className="dialog-head">
          <h2 className="dialog-heading" id={headingId} ref={heading} tabIndex={-1}>{picked ? `Add ${picked.file.label}` : "Add a model"}</h2>
          <button type="button" className="button" onClick={() => dialog.current?.close()}>Close</button>
        </div>
        <div className="dialog-body" ref={body}>
          {picked && (
            <AddDetails picked={picked} status={status} typed={typed[keyOf(picked)]}
              onType={(details) => setTyped((old) => ({ ...old, [keyOf(picked)]: details }))}
              onAdd={add} onBack={() => setPicked(null)} />
          )}
          {/* Kept while a file is looked at, so Back finds it as it was. */}
          <div className="dialog-step" hidden={picked !== null}>
            <div className="actions" role="group" aria-label="Where the model comes from">
              {choice("pc", "On this PC")}
              {choice("hub", "Hugging Face")}
            </div>
            {source === "pc" ? <OnThisPc found={found} onAgain={find} onPick={pick} /> : null}
            <div className="dialog-step" hidden={source !== "hub"}><OnHuggingFace looked={looked} onPick={pick} /></div>
          </div>
        </div>
      </div>
    </dialog>
  );
}

const keyOf = (picked: Picked) =>
  (picked.source === "pc" ? picked.file.id : [picked.repo, picked.revision, picked.file.file].join(" "));

type Pick = (what: Picked, event: MouseEvent<HTMLElement>) => void;

function OnThisPc({ found, onAgain, onPick }: { found: Asked<Found>; onAgain: () => void; onPick: Pick }) {
  const { answer, problem, waiting } = found;
  if (waiting) return <p className="muted" role="status">Looking for model files on this PC.</p>;
  if (problem) {
    return (
      <>
        <p className="problem" role="alert">{problem}</p>
        <div className="actions"><button type="button" className="button" onClick={onAgain}>Try again</button></div>
      </>
    );
  }
  if (!answer) return null;
  if (answer.files.length === 0) return <p>No other model files were found in {answer.models_dir}.</p>;
  const slash = answer.models_dir.includes("\\") ? "\\" : "/";
  return (
    <>
      <p className="muted">Files in {answer.models_dir} that are not in your vault yet.</p>
      <ul className="file-list">
        {answer.files.map((file) => (
          <FileRow key={file.id} file={file} place={[file.folder, file.file].filter(Boolean).join(slash)}
            onPick={(event) => onPick({ source: "pc", file }, event)} />
        ))}
      </ul>
    </>
  );
}

function OnHuggingFace({ looked, onPick }: { looked: Asked<Looked>; onPick: Pick }) {
  const { answer, problem, waiting, ask } = looked;
  const [name, setName] = useState("");
  const hintId = useId();

  function look(event: FormEvent) {
    event.preventDefault();
    const repo = name.trim();
    if (repo) ask(() => lookForModels(repo));
  }

  return (
    <>
      <form className="look" onSubmit={look}>
        <label className="look-name">
          <span>Model name or address</span>
          <input className="field" value={name} autoComplete="off" autoCapitalize="none" aria-describedby={hintId}
            onChange={(event) => setName(event.target.value)} />
        </label>
        <button type="submit" className="button">Look</button>
        <p className="look-hint muted" id={hintId}>
          Such as publisher/model-GGUF. Only this name is sent to huggingface.co, never anything from your chats.
        </p>
      </form>
      {waiting && <p className="muted" role="status">Looking on huggingface.co.</p>}
      {problem && <p className="problem" role="alert">{problem}</p>}
      {answer?.files.length === 0 && <p>No GGUF files were found in {answer.repo}.</p>}
      {answer && answer.files.length > 0 && (
        <>
          <p className="muted plain">Files in {answer.repo}. License: {answer.license || "not stated"}.</p>
          <ul className="file-list">
            {answer.files.map((file) => (
              <FileRow key={file.file} file={file} place={file.file}
                onPick={(event) => onPick({ source: "hub", repo: answer.repo, revision: answer.revision, license: answer.license, file }, event)} />
            ))}
          </ul>
        </>
      )}
    </>
  );
}

type RowProps = { file: FoundFile | HubFile; place: string; onPick: (event: MouseEvent<HTMLElement>) => void };

function FileRow({ file, place, onPick }: RowProps) {
  const about = (
    <>
      <span className="file-line"><strong>{file.label}</strong>{" "}<span className="file-size">{fileSize(file.bytes)}</span></span>{" "}
      <span className="file-place muted">{place}</span>
    </>
  );
  if (file.problem) return <li className="file is-off">{about}<span>{file.problem}</span></li>;
  return (
    <li>
      <button type="button" className="file" onClick={onPick}>
        {about}
        {file.fits === false && <>{" "}<span className="amber">May need more than your graphics card's memory</span></>}
      </button>
    </li>
  );
}

type Asked<T> = { answer: T | null; problem: string | null; waiting: boolean; ask: (work: () => Promise<T>) => void };

/** One question to the app at a time, and what came of the last one. */
function useAsked<T>(): Asked<T> {
  const [state, setState] = useState<Omit<Asked<T>, "ask">>({ answer: null, problem: null, waiting: false });
  const busy = useRef(false);
  const ask = useCallback(async (work: () => Promise<T>) => {
    if (busy.current) return;
    busy.current = true;
    setState({ answer: null, problem: null, waiting: true });
    try {
      const answer = await work();
      setState({ answer, problem: null, waiting: false });
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setState({ answer: null, problem: error.message, waiting: false });
    } finally {
      busy.current = false;
    }
  }, []);
  return { ...state, ask };
}
