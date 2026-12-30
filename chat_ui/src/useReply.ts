import { useEffect, useRef, useState } from "react";
import { followMessage } from "./api";
import type { Message, MessageState } from "./types";

const AGAIN_MS = 3_000;
const CLOSED = 2; // EventSource.CLOSED

/** The parts of a running message that change, and how long its model usually takes to load. */
export type Live = { id: string; state: MessageState; content: string; reasoning: string; estimate: number | null };

type Handlers = {
  onEnd: (message: Message) => void;
  /** The stream was refused, and EventSource cannot say why. Followed again later unless this clears the id. */
  onLost: () => Promise<void>;
};

/** Follows a running reply. Its events are sent from the first one on, so the text starts empty. */
export function useReply(id: string | null, handlers: Handlers): Live | null {
  const [live, setLive] = useState<Live | null>(null);
  const latest = useRef(handlers);
  useEffect(() => { latest.current = handlers; });

  useEffect(() => {
    if (id === null) return;
    let current = true;
    let timer = 0;
    let source: EventSource;

    function open(messageId: string) {
      let seen = 0;
      source = followMessage(messageId);
      setLive({ id: messageId, state: "waiting", content: "", reasoning: "", estimate: null });

      /** After a dropped connection the browser asks for what is missing; anything sent twice is skipped. */
      function on<T>(kind: string, take: (data: T) => void) {
        source.addEventListener(kind, (event: MessageEvent<string>) => {
          const seq = Number(event.lastEventId);
          if (!current || seq <= seen) return;
          seen = seq;
          take(JSON.parse(event.data) as T);
        });
      }
      const change = (next: (live: Live) => Partial<Live>) => setLive((old) => old && { ...old, ...next(old) });

      on<{ state: MessageState; estimate_s?: number | null }>("state", ({ state, estimate_s }) =>
        change((old) => ({ state, estimate: estimate_s ?? old.estimate })));
      on<{ text: string }>("reasoning", ({ text }) => change((old) => ({ reasoning: old.reasoning + text })));
      on<{ text: string }>("text", ({ text }) => change((old) => ({ content: old.content + text })));
      on<Message>("end", (message) => {
        source.close();
        latest.current.onEnd(message);
      });
      source.addEventListener("error", async () => {
        if (!current || source.readyState !== CLOSED) return; // otherwise the browser connects again by itself
        await latest.current.onLost();
        if (current) timer = window.setTimeout(open, AGAIN_MS, messageId);
      });
    }

    open(id);
    return () => {
      current = false;
      window.clearTimeout(timer);
      source.close();
    };
  }, [id]);

  return live?.id === id ? live : null;
}
