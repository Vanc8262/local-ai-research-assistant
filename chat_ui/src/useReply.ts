import { useEffect, useRef, useState } from "react";
import { followMessage } from "./api";
import { otherKeyThan, pageKey } from "./pageKey";
import type { StreamEvent } from "./stream";
import type { Message, MessageState } from "./types";

/** How many of a project's files are read, while it searches. */
export type Read = { done: number; of: number };

/** The parts of a running message that change, and how long its model usually takes to load. */
export type Live = { id: string; state: MessageState; content: string; reasoning: string; estimate: number | null; read: Read | null };

type Handlers = {
  onEnd: (message: Message) => void;
  /** The app refused the stream: this browser is signed out, or the message is gone. */
  onLost: () => Promise<void>;
};

/** Follows a running reply. Its events are sent from the first one on, so the text starts empty. */
export function useReply(id: string | null, handlers: Handlers): Live | null {
  const [live, setLive] = useState<Live | null>(null);
  const latest = useRef(handlers);
  useEffect(() => { latest.current = handlers; });

  useEffect(() => {
    if (id === null) return;
    const leaving = new AbortController();
    const { signal } = leaving;
    const change = (next: (live: Live) => Partial<Live>) => setLive((old) => old && { ...old, ...next(old) });

    function take({ kind, data }: StreamEvent) {
      const sent = JSON.parse(data);
      if (kind === "state") {
        const { state, estimate_s, done, of } = sent as { state: MessageState; estimate_s?: number | null } & Partial<Read>;
        change((old) => ({ state, estimate: estimate_s ?? old.estimate, read: done !== undefined && of ? { done, of } : null }));
      } else if (kind === "reasoning") change((old) => ({ reasoning: old.reasoning + sent.text }));
      else if (kind === "text") change((old) => ({ content: old.content + sent.text }));
      else if (kind === "end") latest.current.onEnd(sent as Message);
    }

    async function follow(messageId: string) {
      while (!signal.aborted) {
        const key = pageKey();
        setLive({ id: messageId, state: "waiting", content: "", reasoning: "", estimate: null, read: null });
        const ending = await followMessage(messageId, take, signal);
        if (ending === "end" || ending === "left") return;
        await latest.current.onLost();
        if (ending === "gone") return;
        await otherKeyThan(key, signal); // asking again with the same key would be refused again
      }
    }

    follow(id);
    return () => leaving.abort();
  }, [id]);

  return live?.id === id ? live : null;
}

/** Waits for the end of older replies that the chat still calls unfinished. The app runs one reply at a time, so
 * nothing writes these any more: their end could not be saved, and asking for it makes the app try again.
 */
export function useOldEnds(ids: string[], onEnd: (message: Message) => void) {
  const latest = useRef(onEnd);
  useEffect(() => { latest.current = onEnd; });
  const joined = ids.join(" ");
  useEffect(() => {
    const leaving = new AbortController();
    for (const id of joined.split(" ").filter(Boolean)) {
      followMessage(id, ({ kind, data }) => { if (kind === "end") latest.current(JSON.parse(data)); }, leaving.signal);
    }
    return () => leaving.abort();
  }, [joined]);
}
