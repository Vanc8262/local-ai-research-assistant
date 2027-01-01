import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, listChats } from "./api";
import type { Status } from "./types";

/** The chat list. */
export const useChatList = (status: Status | null) => useList(status, listChats);

/** A list of the app, asked for again when any chat or project has changed, and at each status answer after a failure. */
export function useList<T>(status: Status | null, ask: () => Promise<T[]>) {
  const [list, setList] = useState<T[] | null>(null); // null until it has arrived
  const [problem, setProblem] = useState<string | null>(null);
  const asked = useRef(0);
  const answered = useRef(0);

  const reload = useCallback(async () => {
    const turn = ++asked.current;
    let found: T[] | null = null;
    let failed: string | null = null;
    try {
      found = await ask();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      failed = error.message;
    }
    if (turn < answered.current) return; // a newer answer came first
    answered.current = turn;
    if (found) setList(found);
    setProblem(failed);
  }, [ask]);

  const revision = status?.revision; // none while the app cannot be reached
  useEffect(() => { if (revision !== undefined) reload(); }, [revision, reload]);

  const failed = useRef(false);
  useEffect(() => { failed.current = problem !== null; }, [problem]);
  useEffect(() => { if (status && failed.current) reload(); }, [status, reload]);

  return { list, problem, reload };
}
