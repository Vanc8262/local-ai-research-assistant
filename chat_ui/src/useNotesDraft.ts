import { useEffect, useRef, useState } from "react";
import * as api from "./api";
import type { Draft } from "./types";
import { onWake } from "./wake";

const FAILED_MS = 10_000;
const TIMEOUT_MS = 10_000;

type Calls = {
  onRead: (draft: Draft | null, missed: boolean) => void; // `missed`: the app could not be reached before
};

type Refused = (error: api.ApiError) => void; // an action did nothing, or got no answer

/** A chat's draft of notes, asked for again when anything has changed, which each part of a draft does. `draft` is
    undefined until it is known, and null when there is none. */
export function useNotesDraft(chatId: string, revision: number | undefined, calls: Calls) {
  const [draft, setDraft] = useState<Draft | null>();
  const [failed, setFailed] = useState<string | null>(null); // why it could not be read
  const [sending, setSending] = useState(false);
  const [round, setRound] = useState(0);
  const busy = useRef(false); // set at once, so a second press in the same moment finds it
  const turn = useRef(0); // only the answer to the last question counts, and none from before an action
  const missed = useRef(false);
  const latest = useRef(calls);
  useEffect(() => { latest.current = calls; });

  useEffect(() => {
    if (revision === undefined) {
      missed.current = true;
      return;
    }
    let timer = 0;
    async function ask() {
      const mine = ++turn.current;
      window.clearTimeout(timer);
      if (document.visibilityState === "hidden") return; // onWake asks again
      try {
        const found = await api.getDraft(chatId, AbortSignal.timeout(TIMEOUT_MS));
        if (mine !== turn.current) return;
        setDraft(found);
        setFailed(null);
        latest.current.onRead(found, missed.current);
        missed.current = false;
      } catch (error) {
        if (!(error instanceof api.ApiError)) throw error;
        if (mine !== turn.current || error.status === 404) return; // the chat is gone, which the page finds out itself
        missed.current = true;
        setFailed(error.message);
        timer = window.setTimeout(ask, FAILED_MS);
      }
    }
    ask();
    const asleep = onWake(ask);
    return () => {
      turn.current += 1;
      window.clearTimeout(timer);
      asleep();
    };
  }, [chatId, revision, round]);

  /** Does one thing and reads the draft again. False when it was refused. */
  async function act(work: () => Promise<void>, refused: Refused): Promise<boolean> {
    if (busy.current) return false;
    busy.current = true;
    setSending(true);
    try {
      await work();
      return true;
    } catch (error) {
      if (!(error instanceof api.ApiError)) throw error;
      refused(error);
      return false;
    } finally {
      busy.current = false;
      turn.current += 1;
      setSending(false);
      setRound((n) => n + 1);
    }
  }

  return {
    draft, sending,
    problem: failed, // why it could not be read
    isBusy: () => busy.current,
    start: (model: string, refused: Refused) => act(async () => setDraft(await api.startDraft(chatId, model)), refused),
    /** Stops it too. `at` is that of the draft on the page, so a newer one from another window stays. */
    drop: (at: string, refused: Refused) => act(async () => {
      await api.dropDraft(chatId, at);
      setDraft(null);
    }, refused),
    save: async (lines: Parameters<typeof api.saveDraft>[1], refused: Refused): Promise<number | null> => {
      let saved: number | null = null;
      await act(async () => {
        saved = (await api.saveDraft(chatId, lines)).saved;
        setDraft(null);
      }, refused);
      return saved;
    },
  };
}
