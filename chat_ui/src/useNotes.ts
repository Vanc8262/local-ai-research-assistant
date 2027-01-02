import { useEffect, useRef, useState } from "react";
import * as api from "./api";
import type { NoteHeading, NotePage } from "./types";
import { onWake } from "./wake";

const FAILED_MS = 10_000;
const TIMEOUT_MS = 10_000;

/** As in assistant/chat/notes.py, in the order on the page. */
export const HEADINGS: Record<NoteHeading, string> = { state: "Current state", decisions: "Decisions", constraints: "Constraints",
  corrections: "Corrections", questions: "Open questions", steps: "Next steps", files: "Key files" };

/** A project's notes page, asked for again when anything has changed, so a line added on the phone comes to the desktop.
    `revision` is the status's; without it nothing is asked for, and lines can still be added. Each action says whether it
    worked, and `problem` why not. */
export function useNotes(projectId: string | null, revision: number | undefined) {
  const [held, setHeld] = useState<{ project: string; page: NotePage } | null>(null);
  const [failed, setFailed] = useState<string | null>(null); // why it could not be read
  const [refused, setRefused] = useState<string | null>(null); // why the last action did nothing
  const [round, setRound] = useState(0);
  const queue = useRef<Promise<unknown>>(Promise.resolve()); // one action after the other, so no press is dropped

  /** An answer can be overtaken: the numbers only go up, so an older page never takes a newer one's place. */
  const keep = (project: string, page: NotePage) => setHeld((old) => {
    if (old?.project !== project) return { project, page };
    // Only a page that was asked for names the drafts that wait, so another keeps the ones known.
    return old.page.number > page.number ? old : { project, page: { ...page, drafts: page.drafts ?? old.page.drafts } };
  });

  async function read(project: string) {
    keep(project, await api.getNotes(project, AbortSignal.timeout(TIMEOUT_MS)));
    setFailed(null);
  }

  useEffect(() => {
    if (projectId === null || revision === undefined) return;
    let current = true;
    let timer = 0;
    async function ask() {
      window.clearTimeout(timer);
      if (document.visibilityState === "hidden") return; // onWake asks again
      try {
        await read(projectId!);
      } catch (error) {
        if (!(error instanceof api.ApiError)) throw error;
        if (!current) return;
        setFailed(error.message);
        timer = window.setTimeout(ask, FAILED_MS);
      }
    }
    ask();
    const asleep = onWake(ask);
    return () => {
      current = false;
      window.clearTimeout(timer);
      asleep();
    };
  }, [projectId, revision, round]);

  function act(work: (project: string) => Promise<NotePage>): Promise<boolean> {
    if (projectId === null) return Promise.resolve(false);
    setRefused(null);
    const done = queue.current.then(() => run(projectId, work));
    queue.current = done.catch(() => {});
    return done;
  }

  async function run(project: string, work: (project: string) => Promise<NotePage>): Promise<boolean> {
    try {
      keep(project, await work(project));
      return true;
    } catch (error) {
      if (!(error instanceof api.ApiError)) throw error;
      // The refusal comes without the page as it is now.
      if (error.code === "changed") {
        await read(project).catch((again) => { if (!(again instanceof api.ApiError)) throw again; });
      }
      setRefused(error.message);
      return false;
    }
  }

  return {
    page: held?.project === projectId ? held.page : null,
    problem: refused ?? failed,
    add: (line: Parameters<typeof api.addNote>[1]) => act((id) => api.addNote(id, line)),
    change: (line: string, change: Parameters<typeof api.changeNote>[2]) => act((id) => api.changeNote(id, line, change)),
    mark: (line: string, may_leave: boolean, old_text: string) => act((id) => api.markNote(id, line, { may_leave, old_text })),
    remove: (line: string) => act((id) => api.removeNote(id, line)),
    restore: (number: number) => act((id) => api.restoreNotes(id, number)),
    forgetProblem: () => setRefused(null),
    reload: () => setRound((n) => n + 1),
  };
}
