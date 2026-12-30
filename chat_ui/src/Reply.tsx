import { type ReactNode, useEffect, useRef, useState } from "react";
import { Markdown } from "./Markdown";
import { endNote, isRunning, stateText } from "./states";
import type { Message } from "./types";

type Props = { message: Message; label: string; estimate: number | null; children?: ReactNode };

/** One answer: what the model said, how far it is or why it ended early, and what it is based on. */
export function Reply({ message, label, estimate, children }: Props) {
  const running = isRunning(message);
  const note = running ? null : endNote(message);
  const text = usePaced(message.content, running);
  return (
    <article className="reply" id={`answer-${message.id}`} tabIndex={-1} aria-label={`Answer from ${label}`}>
      {message.reasoning && (
        <details className="thinking">
          <summary>Thinking</summary>
          <p className="plain muted">{message.reasoning}</p>
        </details>
      )}
      {/* The status line at the end of the conversation says this to a screen reader. */}
      {running && !text && <p className="reply-state" aria-hidden="true">{stateText(message, label, estimate)}</p>}
      {text && <div className="answer"><Markdown key={message.id} text={text} /></div>}
      {note && <p className="reply-note">{note}</p>}
      {text && <p className="muted">From the model's memory, unchecked</p>}
      {children}
    </article>
  );
}

/** Parsing takes longer as a text grows, so a long live one is shown in bigger steps. */
function usePaced(text: string, live: boolean): string {
  const [shown, setShown] = useState("");
  const latest = useRef(text);
  const timer = useRef(0);
  useEffect(() => {
    latest.current = text;
    if (!live || shown === text || timer.current) return;
    timer.current = window.setTimeout(() => {
      timer.current = 0;
      setShown(latest.current);
    }, shown ? 50 + text.length / 100 : 0);
  });
  useEffect(() => () => {
    window.clearTimeout(timer.current);
    timer.current = 0;
  }, []);
  return live ? (text.startsWith(shown) ? shown : "") : text;
}
