import { useEffect, useRef, useState } from "react";
import { followMessage } from "./api";
import { otherKeyThan, pageKey } from "./pageKey";
import type { StreamEvent } from "./stream";
import type { Message, MessageState } from "./types";

/** The parts of a running message that change, and how long its model usually takes to load. */
export type Live = { id: string; state: MessageState; content: string; reasoning: string; estimate: number | null };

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
        const { state, estimate_s } = sent as { state: MessageState; estimate_s?: number | null };
        change((old) => ({ state, estimate: estimate_s ?? old.estimate }));
      } else if (kind === "reasoning") change((old) => ({ reasoning: old.reasoning + sent.text }));
      else if (kind === "text") change((old) => ({ content: old.content + sent.text }));
      else if (kind === "end") latest.current.onEnd(sent as Message);
    }

    async function follow(messageId: string) {
      while (!signal.aborted) {
        const key = pageKey();
        setLive({ id: messageId, state: "waiting", content: "", reasoning: "", estimate: null });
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
