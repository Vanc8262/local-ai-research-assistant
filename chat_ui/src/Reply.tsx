import { type ReactNode, useEffect, useRef, useState } from "react";
import { readSoFar } from "./format";
import { Markdown } from "./Markdown";
import { HeldBack, originOf, SearchedFiles, Sources, WithSources } from "./Sources";
import { AT_GOOGLE, endNote, isRunning, stateText } from "./states";
import type { Message, Scope } from "./types";
import type { Read } from "./useReply";

type Props = {
  message: Message;
  label: string;
  estimate: number | null;
  read?: Read | null; // of the project's files, for the running answer
  busy?: boolean;
  byGoogle?: boolean; // one of Google's models writes it
  heldBackLink?: ReactNode; // to the files that were held back
  onWithoutFiles?: () => void;
  children?: ReactNode;
};

/** One answer: what the model said, how far it is or why it ended early, and what it is based on. */
export function Reply({ message, label, estimate, read, busy, byGoogle = false, heldBackLink, onWithoutFiles, children }: Props) {
  const running = isRunning(message);
  const note = running ? null : endNote(message);
  const text = usePaced(message.content, running);
  const [cited, setCited] = useState<number[]>([]);
  const notFound = message.source_label === "not_found";
  const fromFiles = message.source_label === "files";
  const named = fromFiles || notFound ? message.sources.filter(({ n }) => cited.includes(n)) : [];
  const sent = fromFiles || notFound ? message.sources.map(({ n }) => n).join(" ") : "";
  const scope = message.settings.scope as Scope | undefined;
  const notKnownYet = running && scope !== undefined && scope.use !== "none"; // the app checks that at the end
  return (
    <article className="reply" id={`answer-${message.id}`} tabIndex={-1} aria-label={`Answer from ${label}`}>
      {message.reasoning && (
        <details className="thinking">
          <summary>Thinking</summary>
          <p className="plain muted">{message.reasoning}</p>
        </details>
      )}
      {/* The status line at the end of the conversation says this to a screen reader. */}
      {running && !text && (
        <p className="reply-state" aria-hidden="true">
          {stateText(message, label, estimate, byGoogle)}
          {read && <>{" "}<span className="project-count muted">{readSoFar(read.done, read.of)}</span></>}
        </p>
      )}
      <WithSources key={message.id} message={message}>
        {text && <div className="answer"><Markdown text={text} sent={sent} onCited={setCited} /></div>}
        {running && text && byGoogle && <p className="reply-state" aria-hidden="true">{AT_GOOGLE}</p>}
        {note && <p className="reply-note">{note}</p>}
        {!running && message.sent_out > 0 && (
          <p className="muted">{text ? `Answered by ${label} on Google's servers` : "Google's servers were asked"}</p>
        )}
        {named.length > 0 ? <p className="muted">{originOf(named)}</p>
          : text && !notFound && !notKnownYet && <p className="muted">From the model's memory, unchecked</p>}
        {(fromFiles || notFound) && <Sources message={message} cited={cited} />}
      </WithSources>
      <SearchedFiles searched={message.searched} notFound={notFound} />
      {!running && message.searched.held_back !== undefined && <HeldBack message={message}>{heldBackLink}</HeldBack>}
      {notFound && !running && onWithoutFiles && (
        <div className="actions">
          <button type="button" className="button" disabled={busy} onClick={onWithoutFiles}>
            {byGoogle ? "Ask Google without the files" : "Answer without the files"}
          </button>
        </div>
      )}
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
