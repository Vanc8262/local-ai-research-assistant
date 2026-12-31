import { type ReactNode, useCallback, useEffect, useState, useSyncExternalStore } from "react";
import { ApiError, getMe } from "./api";
import { PairPage } from "./PairPage";
import { followKey, pageKey } from "./pageKey";
import { onWake } from "./wake";

const AGAIN_MS = 3_000;
const TIMEOUT_MS = 10_000;
const REMOVED = "This device is not paired any more. Pair it again with a new code from your desktop.";
const NOT_KEPT = "This browser did not keep the pairing. Leave private browsing or allow cookies, then use a new code.";

/** On a phone or laptop: the chat once this device is paired, and before that only the pairing page.
 *
 * Being paired takes a cookie, which the page cannot see, and the page key. The page key stands for both: api.ts forgets it
 * as soon as the desktop refuses the two, and without it nothing is asked. So half of a pairing leads here, once. */
export function PairGate({ children }: { children: ReactNode }) {
  const key = useSyncExternalStore(followKey, pageKey);
  const [before, setBefore] = useState(key);
  const [open, setOpen] = useState(false);
  const [justPaired, setJustPaired] = useState(false);
  const [why, setWhy] = useState<string | null>(null); // it is on the pairing page again
  if (key !== before) {
    setBefore(key);
    if (key === null) {
      setOpen(false);
      setWhy(justPaired ? NOT_KEPT : REMOVED);
      setJustPaired(false);
    }
  }
  const accepted = useCallback(() => {
    setJustPaired(false);
    setOpen(true);
  }, []);

  if (key === null) return <PairPage why={why} onPaired={() => setJustPaired(true)} />;
  return open ? children : <Opening onAccepted={accepted} />;
}

/** Asks the desktop whether it knows this device, until it answers. */
function Opening({ onAccepted }: { onAccepted: () => void }) {
  const [problem, setProblem] = useState<string | null>(null);
  useEffect(() => {
    let round = 0;
    let timer = 0;
    async function ask() {
      const mine = ++round; // a late answer to an earlier question is dropped
      window.clearTimeout(timer);
      let failed: string | null = null;
      try {
        await getMe(AbortSignal.timeout(TIMEOUT_MS));
      } catch (error) {
        if (!(error instanceof ApiError)) throw error;
        failed = error.message;
      }
      if (mine !== round) return;
      if (failed === null) return onAccepted();
      setProblem(failed);
      timer = window.setTimeout(ask, AGAIN_MS);
    }
    ask();
    const stop = onWake(ask);
    return () => {
      round = -1;
      window.clearTimeout(timer);
      stop();
    };
  }, [onAccepted]);
  return (
    <main className="pair-page">
      {problem ? <p className="problem" role="alert">{problem}</p> : <p className="muted" role="status">Opening your chats.</p>}
    </main>
  );
}
