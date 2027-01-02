import { useEffect, useRef, useState } from "react";
import * as api from "./api";
import { madeMeanwhile } from "./google";
import type { NoteHeading, NotePage, Privacy } from "./types";
import { onWake } from "./wake";

const FAILED_MS = 10_000;
const TIMEOUT_MS = 10_000;

/** What came of an action. `privacy`: that of the project, when it was refused because the page had shown the other one. */
type Result = { done: boolean; privacy?: Privacy };
const REFUSED: Result = { done: false };

/** As in assistant/chat/notes.py, in the order on the page. */
export const HEADINGS: Record<NoteHeading, string> = { state: "Current state", decisions: "Decisions", constraints: "Constraints",
  corrections: "Corrections", questions: "Open questions", steps: "Next steps", files: "Key files" };

/** What the project is by now, when that is not what the page showed. */
export async function otherPrivacy(project: string, shown: Privacy): Promise<Privacy | undefined> {
  try {
    const { privacy } = await api.getProject(project);
    return privacy === shown ? undefined : privacy;
  } catch (error) {
    if (!(error instanceof api.ApiError)) throw error;
    return undefined;
  }
}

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

  /** `shown` is what the page showed of the project, for words that may leave the PC if it is public. */
  function act(work: (project: string) => Promise<NotePage>, shown?: Privacy, fromChat = false): Promise<Result> {
    if (projectId === null) return Promise.resolve(REFUSED);
    setRefused(null);
    const done = queue.current.then(() => run(projectId, work, shown, fromChat));
    queue.current = done.catch(() => {});
    return done;
  }

  async function run(project: string, work: (project: string) => Promise<NotePage>, shown: Privacy | undefined, fromChat: boolean): Promise<Result> {
    try {
      keep(project, await work(project));
      return { done: true };
    } catch (error) {
      if (!(error instanceof api.ApiError)) throw error;
      // The refusal comes without the page as it is now.
      let now: Privacy | undefined;
      if (error.code === "changed") {
        [, now] = await Promise.all([read(project).catch((again) => { if (!(again instanceof api.ApiError)) throw again; }),
          shown && otherPrivacy(project, shown)]);
      }
      setRefused(now ? madeMeanwhile(now, fromChat) : error.message);
      return { done: false, privacy: now };
    }
  }

  return {
    page: held?.project === projectId ? held.page : null,
    problem: refused ?? failed,
    add: (line: Parameters<typeof api.addNote>[1]) => act((id) => api.addNote(id, line), line.privacy, line.message_id !== null),
    change: (line: string, change: Parameters<typeof api.changeNote>[2]) => act((id) => api.changeNote(id, line, change), change.privacy),
    mark: (line: string, may_leave: boolean, old_text: string) => act((id) => api.markNote(id, line, { may_leave, old_text })),
    remove: (line: string) => act((id) => api.removeNote(id, line)),
    restore: (number: number, privacy: Privacy) => act((id) => api.restoreNotes(id, number, privacy), privacy),
    forgetProblem: () => setRefused(null),
    reload: () => setRound((n) => n + 1),
  };
}
