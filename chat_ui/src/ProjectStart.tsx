import { Meter } from "./Meter";
import { isOutside } from "./outside";
import type { ProjectIndex, ProjectPlace } from "./types";
import { useProject } from "./useProjects";

type Props = {
  id: string;
  revision: number | undefined; // of the status, undefined while the app cannot be reached
  onGone: (message: string) => void;
};

/** What the start screen of a project says about it: its topic, where it reads from, and how far that is. */
export function ProjectStart({ id, revision, onGone }: Props) {
  const { project, problem } = useProject(id, revision, onGone);
  if (!project) {
    if (revision === undefined) return null; // the header says why
    return problem ? <p className="problem" role="alert">{problem}</p> : <p className="muted" role="status">Opening the project.</p>;
  }
  const { topic, places, index } = project;
  return (
    <section className="project-start" aria-label="About this project">
      {topic && <p className="plain">{topic}</p>}
      <ul className="file-list" aria-label="Folders and repos">
        {places.map((place) => <PlaceCard key={place.id} place={place} index={index} />)}
      </ul>
      <FilesRead index={index} />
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
    <div className="project-files">
      <p>
        {/* Without the numbers, which a screen reader would read out each time. */}
        <span role="status" className={reading ? "working" : undefined}>
          {reading ? "Reading the files" : `${files.toLocaleString("en-US")} ${files === 1 ? "file" : "files"} read.`}
        </span>
        {reading && of > 0 && <>{" "}<span className="project-count muted">
          {`${done.toLocaleString("en-US")} of ${of.toLocaleString("en-US")} read`}</span></>}
      </p>
      {reading && of > 0 && <Meter label="Reading the files" percent={Math.min(100, Math.floor((100 * done) / of))} />}
    </div>
  );
}

/** The names that may hold a key are only counted: the app never sends them. */
function skipped({ place, path, why, count }: ProjectIndex["skipped"][number]): string {
  if (count !== undefined) return `${place}: ${count.toLocaleString("en-US")} ${count === 1 ? "name" : "names"} that ${why}`;
  return path ? `${place}/${path} ${why}` : `${place}: ${why}`;
}
