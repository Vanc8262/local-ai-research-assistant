import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, getRemote, listDevices, newCode, removeDevice, startWithWindows, turnRemote } from "./api";
import type { Device, Remote } from "./types";

const AGAIN_MS = 2_000;
const FAILURES = 3; // in a row, before it is said: one is soon over
const TIMEOUT_MS = 10_000;
const CODE_ENDED = "That code can't be used any more. Make a new one.";

export type News = { text: string; good: boolean };

type Latest = { remote: Remote | null; devices: Device[]; problem: string | null };

/** Access for phone and laptop as the app has it now, asked again every 2 seconds, and what can be changed about it. */
export function useRemote() {
  const [latest, setLatest] = useState<Latest>({ remote: null, devices: [], problem: null });
  const [failed, setFailed] = useState<string | null>(null); // the last thing done here
  const [news, setNews] = useState<News | null>(null); // what came of the code
  const [round, setRound] = useState(0);
  const known = useRef<Set<string> | null>(null); // devices
  const shown = useRef(false); // a code
  const failures = useRef(0);
  const busy = useRef(false);

  useEffect(() => {
    let current = true; // a late answer to an earlier round is dropped
    let timer = 0;
    async function ask() {
      let next: Latest | ((old: Latest) => Latest);
      let failure: ApiError | null = null;
      try {
        const limit = AbortSignal.timeout(TIMEOUT_MS);
        const remote = await getRemote(limit);
        next = { remote, devices: await listDevices(limit), problem: null }; // in this order: a code that was used has its device
      } catch (error) {
        if (!(error instanceof ApiError)) throw error;
        failure = error;
        next = error.code === "signed_out" ? { remote: null, devices: [], problem: error.message }
          : (old) => (old.remote && failures.current < FAILURES ? old : { ...old, problem: error.message });
      }
      if (!current) return;
      failures.current = failure ? failures.current + 1 : 0;
      if (typeof next === "object" && next.remote) next = { ...next, remote: compare(next.remote, next.devices) };
      setLatest(next);
      timer = window.setTimeout(ask, AGAIN_MS);
    }

    /** Says what became of the code. The answer about it can be older than the one about the devices. */
    function compare(remote: Remote, devices: Device[]): Remote {
      const paired = known.current ? devices.filter(({ id, kind }) => kind === "remote" && !known.current!.has(id)) : [];
      known.current = new Set(devices.map(({ id }) => id));
      const code = paired.length > 0 ? null : remote.code;
      if (paired.length > 0) setNews({ text: `${paired.map(({ name }) => name).join(", ")} is paired.`, good: true });
      else if (shown.current && !code && remote.state === "on") setNews({ text: CODE_ENDED, good: false });
      shown.current = code !== null;
      return { ...remote, code };
    }

    ask();
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [round]);

  /** One change at a time. True if it worked. */
  const change = useCallback(async (work: () => Promise<unknown>): Promise<boolean> => {
    if (busy.current) return false;
    busy.current = true;
    setFailed(null);
    try {
      await work();
      return true;
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setFailed(error.message);
      return false;
    } finally {
      busy.current = false;
      setRound((n) => n + 1);
    }
  }, []);

  return {
    ...latest, failed, news,
    turn: (on: boolean) => change(() => turnRemote(on)),
    startup: (on: boolean) => change(() => startWithWindows(on)),
    remove: (id: string) => change(() => removeDevice(id)),
    addDevice: () => change(async () => {
      const code = await newCode();
      setNews(null);
      shown.current = true;
      setLatest((old) => ({ ...old, remote: old.remote && { ...old.remote, code } }));
    }),
  };
}
