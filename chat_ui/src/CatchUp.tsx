import { useEffect, useId, useRef, useState } from "react";
import * as api from "./api";
import { labelOf, number, sinceWhen } from "./format";
import { WaitingDrafts } from "./Notes";
import { isAdding, isIdle, type Passing, passing } from "./states";
import type { CatchUp as Found, Changes, NoteLine, PlaceChanges, Recap, Status } from "./types";
import { onWake } from "./wake";

const FAILED_MS = 10_000;
const TIMEOUT_MS = 10_000;
const DOUBLE_CLICK_MS = 500;
const SOON_MS = 1_000;
const SHORTLY_MS = 5_000; // for the answer of a job that the status no longer shows
const SLOW_MS = 20_000;

/** Where a project was left off, asked for again when anything has changed. `found` is null until it has arrived. */
export function useCatchUp(projectId: string, revision: number | undefined) {
  const [held, setHeld] = useState<{ project: string; found: Found } | null>(null);
  const [problem, setProblem] = useState<{ project: string; text: string } | null>(null);

  useEffect(() => {
    if (revision === undefined) return;
    let turn = 0; // only the answer to the last question counts
    let timer = 0;
    async function ask() {
      const mine = ++turn;
      window.clearTimeout(timer);
      if (document.visibilityState === "hidden") return; // onWake asks again
      try {
        const found = await api.getCatchUp(projectId, AbortSignal.timeout(TIMEOUT_MS));
        if (mine !== turn) return;
        setHeld({ project: projectId, found });
        setProblem(null);
      } catch (error) {
        if (!(error instanceof api.ApiError)) throw error;
        if (mine !== turn || error.status === 404) return; // the project is gone, which the page finds out itself
        setProblem({ project: projectId, text: error.message });
        timer = window.setTimeout(ask, FAILED_MS);
      }
    }
    ask();
    const asleep = onWake(ask);
    return () => {
      turn = -1;
      window.clearTimeout(timer);
      asleep();
    };
  }, [projectId, revision]);

  return { found: held?.project === projectId ? held.found : null,
    problem: problem?.project === projectId ? problem.text : null };
}

type Props = {
  projectId: string;
  found: Found & { chat: NonNullable<Found["chat"]> }; // there is none before the first question
  status: Status | null; // the last one known
  offline: boolean;
  model: string | null; // the one picked
  reason: string | null; // why no recap can be written now
  asking: Map<string, Promise<Changes>>; // see useUnsent
  onChanged: () => void; // the status is out of date
  onOpenMessage: (chatId: string, messageId: string) => void;
  onOpenChat: (chatId: string) => void;
};

/** At the top of a project's start screen. The app builds the list; a model adds two sentences only when asked. Text of
    chats, commits and files is shown as plain text. */
export function CatchUp({ projectId, found, status, offline, model, reason, asking, onChanged, onOpenMessage,
  onOpenChat }: Props) {
  const { since, chat, steps, state, drafts } = found;
  const headingId = useId();
  const chatId = useId();
  const questionId = useId();
  return (
    <section className="catch-up notes" aria-labelledby={headingId}>
      <h2 className="notes-heading" id={headingId}>Catch me up</h2>
      <p className="muted">Since {sinceWhen(since!)}</p>
      <InWords projectId={projectId} status={status} offline={offline} model={model} reason={reason} question={chat.message_id}
        onChanged={onChanged} />
      <div className="notes-group">
        <h3 className="notes-group-heading">Where you left off</h3>
        <div className="file note-line">
          <p id={chatId}><strong>{chat.title}</strong></p>
          <p className="plain" id={questionId}>{chat.question}</p>
          <div className="actions">
            <button type="button" className="button" aria-describedby={`${chatId} ${questionId}`}
              onClick={() => onOpenMessage(chat.id, chat.message_id)}>Open chat</button>
          </div>
        </div>
      </div>
      <Lines heading="Next steps" lines={steps} />
      <Lines heading="Current state" lines={state} />
      <WaitingDrafts drafts={drafts} onOpenChat={onOpenChat} />
      <WhatChanged projectId={projectId} since={since!} offline={offline} asking={asking} />
    </section>
  );
}

function Lines({ heading, lines }: { heading: string; lines: NoteLine[] }) {
  if (lines.length === 0) return null;
  return (
    <div className="notes-group">
      <h3 className="notes-group-heading">{heading}</h3>
      <ul className="catch-up-lines">{lines.map((line) => <li className="plain" key={line.id}>{line.text}</li>)}</ul>
    </div>
  );
}

type InWordsProps = Pick<Props, "projectId" | "status" | "offline" | "model" | "reason" | "onChanged"> & {
  question: string; // the id of the last one, which a recap is about
};

/** The two sentences. They are kept only here, so they go with the start screen. */
function InWords({ projectId, status, offline, model, reason, question, onChanged }: InWordsProps) {
  const [recap, setRecap] = useState<(Recap & { question: string }) | null>(null);
  if (recap && recap.question !== question) setRecap(null); // a newer one came, or its chat was deleted
  // The model asked here, until its answer, and the status when it was asked.
  const [writer, setWriter] = useState<{ model: string; before: Status | null } | null>(null);
  const [refusal, setRefusal] = useState<{ text: string; passing: Passing | null } | null>(null);
  const [ended, setEnded] = useState<Status | null>(null); // the status when the answer came, which can still show the job
  const latest = useRef(status);
  useEffect(() => { latest.current = status; });
  const turn = useRef(0); // of the starts; the answer to one that was given up is ignored
  const stopped = useRef(0); // the turn whose answer is not shown, also when it crosses the stop
  const soon = useRef(0);
  const startedAt = useRef(-Infinity);
  const endedAt = useRef(-Infinity);
  const whyId = useId();

  // Also one that was asked for before the start screen was left, or in another window: it can be stopped here.
  const old = ended !== null && status === ended;
  const elsewhere = !old && status?.working?.kind === "recap" && status.working.project_id === projectId
    ? status.working.model : null;
  const writing = writer?.model ?? elsewhere;
  const off = writing !== null || old ? null : reason;

  const passed = (what: Passing) => setRefusal((was) => (was?.passing === what ? null : was));
  useEffect(() => { if (!offline) passed("lost"); }, [offline]);
  useEffect(() => { if (status && isIdle(status)) passed("busy"); }, [status]);
  useEffect(() => { if (status && !isAdding(status.adding)) passed("adding"); }, [status]);

  function end() {
    window.clearTimeout(soon.current);
    setWriter(null);
    setEnded(latest.current);
    endedAt.current = performance.now();
    onChanged();
  }

  // A connection that died can leave the request open for good, while the job ends without it.
  const gone = writer !== null && status !== writer.before
    && !(status?.working?.kind === "recap" && status.working.project_id === projectId);
  useEffect(() => {
    if (!gone) return;
    const timer = window.setTimeout(() => {
      turn.current += 1;
      end();
      setRefusal({ text: "No answer came back. Try again.", passing: null });
    }, SHORTLY_MS);
    return () => window.clearTimeout(timer);
  }, [gone]);

  function refused(error: unknown) {
    if (!(error instanceof api.ApiError)) throw error;
    if (error.code !== "stopped") setRefusal({ text: error.message, passing: passing(error) });
  }

  async function start(chosen: string) {
    if (performance.now() - endedAt.current < DOUBLE_CLICK_MS) return; // pressed for Stop, which has just gone
    const mine = ++turn.current;
    const shown = () => mine === turn.current && mine !== stopped.current;
    startedAt.current = performance.now();
    setRecap(null);
    setRefusal(null);
    setWriter({ model: chosen, before: status });
    const answer = api.startRecap(projectId, chosen); // which comes only once the sentences are written
    onChanged();
    soon.current = window.setTimeout(onChanged, SOON_MS); // in case the app had not taken the job yet
    try {
      const written = await answer;
      if (shown()) setRecap({ ...written, question });
    } catch (error) {
      if (shown()) refused(error);
    } finally {
      if (mine === turn.current) end();
    }
  }

  async function stop() {
    if (performance.now() - startedAt.current < DOUBLE_CLICK_MS) return; // the second click of a double click
    const mine = turn.current;
    stopped.current = mine;
    try {
      await api.stopRecap(projectId);
    } catch (error) {
      stopped.current = 0;
      refused(error);
      onChanged();
      return;
    }
    if (mine !== turn.current) return;
    turn.current += 1; // the request may never end
    end();
  }

  return (
    <>
      {/* One button, so the keyboard keeps its place. */}
      <div className="actions">
        <button type="button" className="button" disabled={off !== null} aria-describedby={off === null ? undefined : whyId}
          onClick={() => (writing !== null ? stop() : model && start(model))}>
          {writing !== null ? "Stop" : "Put it into words"}
        </button>
        {off !== null && <p className="muted" id={whyId}>{off}</p>}
      </div>
      {refusal && <p className="problem" role="alert">{refusal.text}</p>}
      <div className="recap" role="status">
        {writing !== null ? <p className="working">{labelOf(writing, status)} is writing</p> : recap && (
          <>
            <p className="plain">{recap.text}</p>
            <p className="muted note-about">Written by {labelOf(recap.model, status)}. Check it against the list.</p>
          </>
        )}
      </div>
    </>
  );
}

/** Git and the files can take minutes the first time, so this is asked once for each opening of the start screen, and
    once more when the last question is another than the one that the answer counts from. */
function WhatChanged({ projectId, since, offline, asking }: Pick<Props, "projectId" | "offline" | "asking"> & { since: string }) {
  const [changes, setChanges] = useState<Changes | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [round, setRound] = useState(0);
  const [slow, setSlow] = useState(false);
  const again = useRef<string | null>(null); // the `since` that it was asked once more for
  const part = useRef<HTMLDivElement>(null);
  const headingId = useId();
  const looking = !problem && !changes;

  useEffect(() => {
    if (offline) return;
    if (changes) {
      if (again.current !== since && changes.since !== since) {
        again.current = since;
        setChanges(null);
      }
      return;
    }
    let current = true;
    setProblem(null);
    let answer = asking.get(projectId); // from before, and not there yet: never two at once
    if (!answer) {
      answer = api.getChanges(projectId).finally(() => asking.delete(projectId));
      asking.set(projectId, answer);
    }
    answer.then((found) => { if (current) setChanges(found); }, (error) => {
      if (!(error instanceof api.ApiError)) throw error;
      if (current) setProblem(error.message);
    });
    return () => { current = false; };
  }, [projectId, since, offline, round, changes]);

  useEffect(() => {
    if (!looking) return;
    const timer = window.setTimeout(() => setSlow(true), SLOW_MS);
    return () => {
      window.clearTimeout(timer);
      setSlow(false);
    };
  }, [looking]);

  const places = changes?.places.filter((place) => counted(place) !== "" || place.problem !== null) ?? [];
  const changed = places.filter((place) => counted(place) !== "").length;
  const said = problem ? "" : !changes ? "Looking for changes" : changed ? `${number(changed, "place")} changed.`
    : places.length ? `${number(places.length, "place")} could not be read.` : "No changes in the files.";
  return (
    <div className="notes-group" role="group" aria-labelledby={headingId} ref={part} tabIndex={-1}>
      <h3 className="notes-group-heading" id={headingId}>What changed</h3>
      {/* Always the same one, so that a screen reader hears what was found. The places say it to the eye. */}
      <p className={looking ? "working" : changes && places.length === 0 ? undefined : "for-screen-readers"} role="status">
        {said}
        {looking && slow && <span className="changes-hint muted">The first reading of a folder can take minutes.</span>}
      </p>
      {problem && (
        <>
          <p className="problem" role="alert">{problem}</p>
          <div className="actions">
            <button type="button" className="button" onClick={() => {
              part.current!.focus(); // the button goes
              setProblem(null);
              setRound(round + 1);
            }}>Look again</button>
          </div>
        </>
      )}
      {places.map((place) => <Place key={place.id} place={place} />)}
    </div>
  );
}

/** "4 commits, 2 files", and "" for a place without either. */
function counted({ commits, more_commits, files, more_files }: PlaceChanges): string {
  return [[commits.length + more_commits, "commit"], [files.length + more_files, "file"]]
    .filter(([amount]) => amount).map(([amount, unit]) => number(amount as number, unit as string)).join(", ");
}

function Place({ place }: { place: PlaceChanges }) {
  const { name, commits, more_commits, files, more_files, problem } = place;
  const count = counted(place);
  return (
    <>
      {count && (
        <details className="changes">
          <summary><strong>{name}</strong>{" "}<span className="muted">{count}</span></summary>
          {commits.length > 0 && (
            <ul>
              {commits.map((commit) => <li key={commit.hash}>{commit.title || <span className="muted">(no message)</span>}</li>)}
              {more_commits > 0 && <li className="muted">and {number(more_commits, "more commit")}</li>}
            </ul>
          )}
          {files.length > 0 && (
            <ul>
              {files.map((path) => <li key={path}>{path}</li>)}
              {more_files > 0 && <li className="muted">and {number(more_files, "more file")}</li>}
            </ul>
          )}
        </details>
      )}
      {problem && <p className="problem">{name} {problem}.</p>}
    </>
  );
}
