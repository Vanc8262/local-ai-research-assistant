import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, listChats } from "./api";
import type { Chat, Status } from "./types";

/** The chat list, asked for again when any chat has changed, and at each status answer after a failure. */
export function useChatList(status: Status | null) {
  const [chats, setChats] = useState<Chat[] | null>(null); // null until it has arrived
  const [problem, setProblem] = useState<string | null>(null);
  const asked = useRef(0);
  const answered = useRef(0);

  const reload = useCallback(async () => {
    const turn = ++asked.current;
    let list: Chat[] | null = null;
    let failed: string | null = null;
    try {
      list = await listChats();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      failed = error.message;
    }
    if (turn < answered.current) return; // a newer answer came first
    answered.current = turn;
    if (list) setChats(list);
    setProblem(failed);
  }, []);

  const revision = status?.revision; // none while the app cannot be reached
  useEffect(() => { if (revision !== undefined) reload(); }, [revision, reload]);

  const failed = useRef(false);
  useEffect(() => { failed.current = problem !== null; }, [problem]);
  useEffect(() => { if (status && failed.current) reload(); }, [status, reload]);

  return { chats, problem, reload };
}
