import { useEffect, useId, useMemo, useRef, useState } from "react";
import { ApiError, listFiles } from "./api";
import { readSoFar } from "./format";
import { scopeText, toggleFile, togglePlace } from "./scope";
import type { OpenProject, ProjectFile, Scope } from "./types";
import { useProject } from "./useProjects";

const MOST_SHOWN = 100; // of the files, since drawing thousands takes seconds

type Props = {
  projectId: string;
  revision: number | undefined; // of the status, undefined while the app cannot be reached
  scope: Scope;
  onScope: (scope: Scope) => void;
};

/** In the message box of a project's chat: which files the next question uses, and the list to change that. */
export function FilePicker({ projectId, revision, scope, onScope }: Props) {
  const [open, setOpen] = useState(false);
  const [gone, setGone] = useState<string | null>(null); // why the project is not there any more
  // Asked for only while the list is open. The names stay known for the button.
  const { project, problem } = useProject(projectId, open ? revision : undefined, setGone);
  const why = gone ?? problem ?? (revision === undefined && !project ? "The app cannot be reached." : null); // the header is covered
  const text = scopeText(scope, project?.places ?? []);
  return (
    <>
      <button type="button" className="button is-inside ask-files" aria-haspopup="dialog" aria-label={`Files to use: ${text}`} title={text}
        onClick={() => setOpen(true)}>{text}</button>
      {open && <FileDialog project={gone === null ? project : null} problem={why} scope={scope} onScope={onScope} onClosed={() => setOpen(false)} />}
    </>
  );
}

type DialogProps = Pick<Props, "scope" | "onScope"> & { project: OpenProject | null; problem: string | null; onClosed: () => void };

function FileDialog({ project, problem, scope, onScope, onClosed }: DialogProps) {
  const { files, problem: filesProblem, retry } = useFiles(project);
  const [wanted, setWanted] = useState("");
  const dialog = useRef<HTMLDialogElement>(null);
  const headingId = useId();
  useEffect(() => { if (!dialog.current!.open) dialog.current!.showModal(); }, []);

  const words = wanted.toLowerCase().split(/\s+/).filter(Boolean);
  const matches = (name: string) => words.every((word) => name.toLowerCase().includes(word));
  const places = project?.places.filter(({ name }) => matches(name)) ?? [];
  const [whole, single, partly] = useMemo(() => {
    const picked = scope.use === "picked" ? scope : { places: [], files: [] };
    return [new Set(picked.places), new Set(picked.files.map(keyOf)), new Set(picked.files.map(([id]) => id))];
  }, [scope]);
  const isSingle = ({ place_id, path }: ProjectFile) => single.has(keyOf([place_id, path]));
  // Those picked one by one first, or they could be past the end. Not sorted again at each tick: a row would jump away.
  const found = useMemo(() => {
    const all = files?.filter(({ place, path }) => matches(`${place}/${path}`)) ?? [];
    return [...all.filter(isSingle), ...all.filter((file) => !isSingle(file))];
  }, [files, wanted]);
  const hasPlace = (id: string) => scope.use === "all" || whole.has(id);
  const reading = project?.index.state === "reading";

  return (
    <dialog className="dialog" ref={dialog} aria-labelledby={headingId} onClose={onClosed}>
      <div className="dialog-inside">
        <div className="dialog-head">
          <h2 className="dialog-heading" id={headingId}>Files to use</h2>
          <button type="button" className="button" onClick={() => dialog.current?.close()}>Close</button>
        </div>
        <div className="dialog-body">
          <div className="dialog-step">
            <div className="actions">
              <button type="button" className="button" aria-pressed={scope.use === "all"} onClick={() => onScope({ use: "all" })}>All files</button>
              <button type="button" className="button" aria-pressed={scope.use === "none"} onClick={() => onScope({ use: "none" })}>No files or notes</button>
            </div>
            {!project && (problem ? <p className="problem" role="alert">{problem}</p>
              : <p className="muted" role="status">Opening the project.</p>)}
            {project && (
              <>
                <label className="details-field">
                  <span>Find a file</span>
                  <input type="search" className="field" value={wanted} autoComplete="off" autoCapitalize="none"
                    onChange={(event) => setWanted(event.target.value)} />
                </label>
                {project.index.problems.map(({ place, why }) => <p key={`${place} ${why}`} className="problem">{place} {why}.</p>)}
                {places.length > 0 && (
                  <div role="group" aria-label="Folders and repos">
                    {places.map(({ id, name, kind }) => (
                      <label key={id} className="check">
                        <input type="checkbox" checked={hasPlace(id)}
                          ref={(box) => { if (box) box.indeterminate = !hasPlace(id) && partly.has(id); }}
                          onChange={(event) => onScope(togglePlace(scope, id, event.target.checked, project.places))} />
                        <span><strong>{name}</strong> <span className="muted">{kind === "folder" ? "Folder" : "Repo"}</span></span>
                      </label>
                    ))}
                  </div>
                )}
                {found.length > 0 && (
                  <div role="group" aria-label="Files" className="pick-files">
                    {found.slice(0, MOST_SHOWN).map((file) => (
                      <label key={keyOf([file.place_id, file.path])} className="check">
                        <input type="checkbox" checked={hasPlace(file.place_id) || isSingle(file)}
                          onChange={(event) => onScope(toggleFile(scope, file, event.target.checked, project.places, files!))} />
                        <span>{file.place}/{file.path}</span>
                      </label>
                    ))}
                  </div>
                )}
                {found.length > MOST_SHOWN && (
                  <p className="muted">{`${MOST_SHOWN} of ${found.length.toLocaleString("en-US")} files shown. Type to find more.`}</p>
                )}
                {files && !reading && files.length === 0 && words.length === 0 && <p className="muted" role="status">No files to choose.</p>}
                {files && words.length > 0 && found.length === 0 && <p className="muted" role="status">No file has that name.</p>}
                {reading && (
                  <p>
                    <span className="working" role="status">Reading the files</span>
                    {project.index.of > 0 && <>{" "}<span className="project-count muted">{readSoFar(project.index.done, project.index.of)}</span></>}
                  </p>
                )}
                {!files && !reading && !filesProblem && <p className="muted" role="status">Opening the list.</p>}
                {filesProblem && (
                  <>
                    <p className="problem" role="alert">{filesProblem}</p>
                    <div className="actions"><button type="button" className="button" onClick={retry}>Try again</button></div>
                  </>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </dialog>
  );
}

const keyOf = ([place, path]: [string, string]) => `${place} ${path}`;

/** The files that a question can use. Not asked for during the first reading, which can take minutes and which the app
    would wait for: a phone gives up before that. */
function useFiles(project: OpenProject | null) {
  const [files, setFiles] = useState<ProjectFile[] | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [round, setRound] = useState(0);
  // During a later reading the project comes every 2 seconds, and the list is still the one before.
  const reading = project?.index.state === "reading";
  const when = !project || (reading && project.index.files === 0) ? null : reading ? project.id : project;
  const id = project?.id;
  useEffect(() => {
    if (when === null || id === undefined) return;
    let current = true;
    setProblem(null);
    listFiles(id).then((found) => { if (current) setFiles(found); }, (error) => {
      if (!(error instanceof ApiError)) throw error;
      if (current) setProblem(error.message);
    });
    return () => { current = false; };
  }, [when, id, round]);
  return { files, problem, retry: () => setRound((n) => n + 1) };
}
