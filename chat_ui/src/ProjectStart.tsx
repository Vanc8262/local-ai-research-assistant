import { useRef, useState } from "react";
import { ApiError, refreshProject } from "./api";
import { CatchUp, useCatchUp } from "./CatchUp";
import { readSoFar } from "./format";
import { ProjectPrivacy } from "./GoPublic";
import { MayLeave } from "./MayLeave";
import { Meter } from "./Meter";
import { Notes } from "./Notes";
import { isOutside } from "./outside";
import type { Changes, ProjectIndex, ProjectPlace, Status } from "./types";
import { useProject } from "./useProjects";

type Props = {
  id: string;
  status: Status | null; // the last one known
  offline: boolean;
  model: string | null; // the one picked
  reason: string | null; // why no model can be asked now
  asking: Map<string, Promise<Changes>>; // see useUnsent
  onChanged: () => void; // the status is out of date
  onGone: (message: string) => void;
  onOpenMessage: (chatId: string, messageId: string) => void;
  onOpenChat: (chatId: string) => void;
};

/** What the start screen of a project says about it: its topic, where it was left off, its notes, where it reads from,
    and how far that is. */
export function ProjectStart({ id, status, offline, model, reason, asking, onChanged, onGone, onOpenMessage,
  onOpenChat }: Props) {
  const revision = offline ? undefined : status?.revision;
  const catchUp = useCatchUp(id, revision);
  const { project, problem, reload } = useProject(id, revision, onGone);
  const [sending, setSending] = useState(false);
  const [refused, setRefused] = useState<string | null>(null); // why the files are not read again
  const files = useRef<HTMLDivElement>(null);
  const button = useRef<HTMLButtonElement>(null);

  async function readAgain() {
    if (sending) return;
    setSending(true);
    setRefused(null);
    try {
      await refreshProject(id);
      if (document.activeElement === button.current) files.current?.focus(); // the button goes while they are read
      reload();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (error.status === 404) reload(); // which finds that the project is gone
      else setRefused(error.message);
    } finally {
      setSending(false);
    }
  }

  if (!project) {
    if (revision === undefined) return null; // the header says why
    return problem ? <p className="problem" role="alert">{problem}</p> : <p className="muted" role="status">Opening the project.</p>;
  }
  const { topic, places, index } = project;
  return (
    <section className="project-start" aria-label="About this project">
      {topic && <p className="plain">{topic}</p>}
      <ProjectPrivacy key={`${id} privacy`} project={project} offline={revision === undefined} onChanged={() => { reload(); onChanged(); }} />
      {project.privacy === "public" && !isOutside() && (
        <MayLeave key={`${id} may leave`} projectId={id} revision={revision} waiting={index.state === "reading" && index.files === 0}
          onChanged={onChanged} />
      )}
      {catchUp.found?.chat && (
        <CatchUp key={id} projectId={id} found={{ ...catchUp.found, chat: catchUp.found.chat }} status={status} offline={offline}
          model={model} reason={reason} asking={asking} onChanged={onChanged} onOpenMessage={onOpenMessage} onOpenChat={onOpenChat} />
      )}
      {!catchUp.found && catchUp.problem && revision !== undefined && <p className="problem" role="alert">{catchUp.problem}</p>}
      <Notes projectId={id} name={project.name} isPublic={project.privacy === "public"} revision={revision} onChanged={onChanged}
        onOpenMessage={onOpenMessage} onOpenChat={onOpenChat} listDrafts={catchUp.found ? !catchUp.found.chat : catchUp.problem !== null} />
      <ul className="file-list" aria-label="Folders and repos">
        {places.map((place) => <PlaceCard key={place.id} place={place} index={index} />)}
      </ul>
      <div className="project-files" ref={files} tabIndex={-1}>
        <FilesRead index={index} />
        {[problem, refused].map((text, at) => text && revision !== undefined && <p key={at} className="problem" role="alert">{text}</p>)}
        {!isOutside() && index.state !== "reading" && (
          <div className="actions">
            <button type="button" className="button" ref={button} disabled={revision === undefined} aria-disabled={sending || undefined}
              onClick={readAgain}>Read the files again</button>
          </div>
        )}
      </div>
      {index.skipped.length > 0 && (
        <details className="project-skipped">
          <summary>What was skipped and why</summary>
          <ul>{index.skipped.map((entry, at) => <li key={at}>{skipped(entry)}</li>)}</ul>
        </details>
      )}
    </section>
  );
}

function PlaceCard({ place: { kind, name, path, data_files }, index }: { place: ProjectPlace; index: ProjectIndex }) {
  return (
    <li className="file">
      <span className="file-line"><strong>{name}</strong>{" "}<span className="muted">{kind === "folder" ? "Folder" : "Repo"}</span></span>
      {!isOutside() && path && <span className="muted">{path}</span>}
      {data_files && <span className="muted">Also data files</span>}
      {index.problems.filter((problem) => problem.place === name).map(({ why }) => <p key={why} className="problem">{name} {why}.</p>)}
    </li>
  );
}

function FilesRead({ index: { state, done, of, files, problems } }: { index: ProjectIndex }) {
  const reading = state === "reading";
  if (state === "problem" && problems.length === 0) {
    return <p className="problem" role="alert">The files of this project could not be read.</p>;
  }
  return (
    <>
      <p>
        {/* Without the numbers, which a screen reader would read out each time. */}
        <span role="status" className={reading ? "working" : undefined}>
          {reading ? "Reading the files" : `${files.toLocaleString("en-US")} ${files === 1 ? "file" : "files"} read.`}
        </span>
        {reading && of > 0 && <>{" "}<span className="project-count muted">
          {readSoFar(done, of)}</span></>}
      </p>
      {reading && of > 0 && <Meter label="Reading the files" percent={Math.min(100, Math.floor((100 * done) / of))} />}
    </>
  );
}

/** The names that may hold a key are only counted: the app never sends them. */
function skipped({ place, path, why, count }: ProjectIndex["skipped"][number]): string {
  if (count !== undefined) return `${place}: ${count.toLocaleString("en-US")} ${count === 1 ? "name" : "names"} that ${why}`;
  return path ? `${place}/${path} ${why}` : `${place}: ${why}`;
}
