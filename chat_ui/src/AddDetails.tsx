import { useEffect, useRef, useState } from "react";
import type { AddRequest, ApiError } from "./api";
import { fileSize, gigabytes } from "./format";
import { isAdding, passing } from "./states";
import type { FoundFile, HubFile, Status } from "./types";

export type Picked =
  | { source: "pc"; file: FoundFile }
  | { source: "hub"; repo: string; revision: string; license: string; file: HubFile };

export type Details = { label: string; why: string; license: string };

type Props = {
  picked: Picked;
  status: Status | null; // the last one known
  typed: Details | undefined; // for this file, before
  onType: (details: Details) => void;
  onAdd: (request: AddRequest) => Promise<ApiError | null>; // why it was refused, or null
  onBack: () => void;
};

/** The file that was picked, as it will be stored. "Add to vault" is Van's yes, so nothing else here adds it. */
export function AddDetails({ picked, status, typed, onType, onAdd, onBack }: Props) {
  const { file } = picked;
  const details = typed ?? { label: file.label, why: "Added from the chat",
    license: picked.source === "pc" ? picked.file.license : picked.license };
  const { label, why, license } = details;
  const gpu = status?.gpu;
  const other = isAdding(status?.adding) ? status!.adding!.label : null; // the model that is being added already
  const [problem, setProblem] = useState<ApiError | null>(null);
  const [sending, setSending] = useState(false);
  const busy = useRef(false); // set at once, so the second press of a double one finds it
  const form = useRef<HTMLFormElement>(null);

  useEffect(() => { // a refusal because of another add is over with that one
    if (status && !isAdding(status.adding)) setProblem((old) => (old && passing(old) === "adding" ? null : old));
  }, [status]);

  async function add() {
    if (busy.current || !form.current!.reportValidity()) return;
    busy.current = true;
    setSending(true);
    setProblem(null);
    const said = { label: label.trim(), why: why.trim() };
    const refused = await onAdd(picked.source === "pc" ? { source: "pc", id: picked.file.id, ...said, license: license.trim() }
      : { source: "hub", repo: picked.repo, revision: picked.revision, file: file.file, ...said });
    busy.current = false;
    setSending(false);
    setProblem(refused);
  }

  const field = (name: string, part: keyof Details, hint?: string) => (
    <label className="details-field">
      <span>{name}</span>
      <input className="field" value={details[part]} required pattern=".*\S.*" autoComplete="off" aria-label={name}
        aria-description={hint} onChange={(event) => { onType({ ...details, [part]: event.target.value }); setProblem(null); }} />
      {hint && <span className="muted">{hint}</span>}
    </label>
  );
  const memory = gpu ? ` (${gigabytes(gpu.total_mb * 1024 ** 2)} GB)` : "";
  return (
    <form className="dialog-step" ref={form} onSubmit={(event) => event.preventDefault()}>
      {field("Name", "label")}
      {field("Reason", "why")}
      {picked.source === "pc" && field("License", "license",
        "The page you got the file from says it, such as apache-2.0. Write unknown if you can't find it.")}
      <div className="summary" role="group" aria-label="What will be added">
        <dl className="facts">
          <div><dt className="muted">File</dt><dd>{file.file}</dd></div>
          {picked.source === "hub" && <div><dt className="muted">From</dt><dd>{picked.repo}</dd></div>}
          <div><dt className="muted">Size</dt><dd>{fileSize(file.bytes)}</dd></div>
          <div><dt className="muted">License</dt><dd>{license.trim() || (picked.source === "pc" ? "Not filled in yet" : "Not stated")}</dd></div>
        </dl>
        <p>{picked.source === "pc" ? "Copied into your vault. The original stays where it is."
          : "Downloaded into your vault from huggingface.co."}</p>
      </div>
      {file.fits === false && (
        <p className="problem">This model may need more than your graphics card's memory{memory}. It may run slowly, or not load at all.</p>
      )}
      {file.fits === null && <p className="muted">Your graphics card's memory is not known, so this may not fit.</p>}
      {other && <p className="next">{other} is being added. You can add another one after that.</p>}
      {problem && <p className="problem" role="alert">{problem.message}</p>}
      <div className="actions">
        {/* Not a submit button: Enter in a field must not add anything. */}
        <button type="button" className="button is-main" disabled={other !== null} aria-disabled={sending || undefined}
          onClick={add}>Add to vault</button>
        <button type="button" className="button" onClick={onBack}>Back</button>
      </div>
    </form>
  );
}
