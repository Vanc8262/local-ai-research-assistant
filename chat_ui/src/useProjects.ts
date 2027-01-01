import { useEffect, useRef, useState } from "react";
import { ApiError, getProject, listProjects } from "./api";
import type { OpenProject, Status } from "./types";
import { useList } from "./useChatList";
import { onWake } from "./wake";

const READING_MS = 2_000;
const FAILED_MS = 10_000;
const TIMEOUT_MS = 10_000;
const DELETED = "This project was deleted in another window.";

/** The project list. */
export const useProjects = (status: Status | null) => useList(status, listProjects);

/** One project, asked for again when a chat or project has changed, and every 2 seconds while its files are read. Not
    while the page is hidden. `revision` is the status's, and undefined while the app cannot be reached. */
export function useProject(id: string, revision: number | undefined, onGone: (message: string) => void) {
  const [project, setProject] = useState<OpenProject | null>(null); // null until it has arrived
  const [problem, setProblem] = useState<string | null>(null);
  const [round, setRound] = useState(0);
  const known = useRef(false);
  const gone = useRef(onGone);
  useEffect(() => { gone.current = onGone; });

  useEffect(() => {
    if (revision === undefined) return;
    let turn = 0; // only the answer to the last question counts
    let timer = 0;
    async function ask() {
      const mine = ++turn;
      window.clearTimeout(timer);
      if (document.visibilityState === "hidden") return; // onWake asks again
      try {
        const found = await getProject(id, AbortSignal.timeout(TIMEOUT_MS));
        if (mine !== turn) return;
        known.current = true;
        setProject(found);
        setProblem(null);
        if (found.index.state === "reading") timer = window.setTimeout(ask, READING_MS);
      } catch (error) {
        if (!(error instanceof ApiError)) throw error;
        if (mine !== turn) return;
        if (error.status === 404) return gone.current(known.current ? DELETED : error.message);
        setProblem(error.message);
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
  }, [id, revision, round]);

  return { project, problem, reload: () => setRound((n) => n + 1) };
}
