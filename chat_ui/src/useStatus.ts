import { useCallback, useEffect, useState } from "react";
import { ApiError, getStatus } from "./api";
import { isOutside } from "./outside";
import { isAdding, isIdle } from "./states";
import type { Status } from "./types";
import { onWake } from "./wake";

const BUSY_MS = 1_000;
const IDLE_MS = 10_000;
const LOST_MS = 3_000; // a phone or laptop that lost the desktop, which is often short
const TIMEOUT_MS = 10_000; // an app that hangs must not leave an old status on the page

type Latest = { status: Status | null; problem: ApiError | null };

/** The app's status, asked every second while a model loads, replies or is added, and every 10 seconds otherwise. Also
    at once when the page comes back into view. */
export function useStatus(): Latest & { refresh: () => void } {
  const [latest, setLatest] = useState<Latest>({ status: null, problem: null });
  const [round, setRound] = useState(0);
  const refresh = useCallback(() => setRound((n) => n + 1), []);

  useEffect(() => {
    let current = true; // a refresh starts a new round, and a late answer to the old one is dropped
    let timer = 0;
    async function ask() {
      let next: Latest;
      try {
        next = { status: await getStatus(AbortSignal.timeout(TIMEOUT_MS)), problem: null };
      } catch (error) {
        next = { status: null, problem: error as ApiError }; // an old status would show a model that may be gone
      }
      if (!current) return;
      setLatest(next);
      const busy = next.status !== null && (!isIdle(next.status) || isAdding(next.status.adding));
      timer = window.setTimeout(ask, busy ? BUSY_MS : next.problem && isOutside() ? LOST_MS : IDLE_MS);
    }
    ask();
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [round]);

  useEffect(() => onWake(refresh), [refresh]);

  return { ...latest, refresh };
}
