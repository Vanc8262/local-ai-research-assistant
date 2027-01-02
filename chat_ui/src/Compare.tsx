import { type ReactNode, type RefObject, useEffect, useRef } from "react";
import { count } from "./format";
import { type Answerer, isGoogle } from "./google";
import { Reply } from "./Reply";
import { endNote, isRunning } from "./states";
import type { Message } from "./types";
import type { Read } from "./useReply";

type ConfirmProps = { model: Answerer; onRun: () => void; onCancel: () => void };

/** Says what a comparison will do, before anything runs. */
export function CompareConfirm({ model, onRun, onCancel }: ConfirmProps) {
  const what = isGoogle(model) ? `Sends this question to Google, with the chat before it. ${model.label} answers there.`
    : `Runs this question on ${model.label}.${model.state === "ready" ? "" : model.estimate_s === null
      ? " The switch has not been timed yet." : ` The switch takes about ${count(model.estimate_s, "second")}.`}`;
  return (
    <div className="confirm" role="group" aria-label="Compare both answers">
      <p>{what}</p>
      <div className="actions">
        <button type="button" className="button is-main" autoFocus onClick={onRun}>Run it</button>
        <button type="button" className="button" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

const START_PX = 120; // of an answer: its model's name and the first lines

type Props = {
  answers: Message[]; // the first one, and the one it is compared with
  labelOf: (model: string | null) => string;
  byGoogle: (message: Message) => boolean;
  retryLabel: (message: Message) => string | null; // null when its model cannot be asked here
  estimate: number | null;
  read: Read | null;
  busy: boolean;
  below: RefObject<HTMLElement | null>; // the box, which can cover the end of the page
  heldBackLink?: ReactNode; // see Reply
  saveOf?: (message: Message) => ReactNode; // the button that saves from an answer to the project's notes
  onContinue: (message: Message) => void;
  onRetry: (message: Message) => void;
  onWithoutFiles: (message: Message) => void;
};

/** Two answers to one question, beside each other, or below each other in a narrow window. */
export function SideBySide({ answers, labelOf, byGoogle, retryLabel, estimate, read, busy, below, heldBackLink, saveOf, onContinue, onRetry, onWithoutFiles }: Props) {
  const sides = useRef<HTMLDivElement>(null);
  const before = useRef<string[]>([]);
  const ids = answers.map(({ id }) => id);
  useEffect(() => { // the pressed button is gone, and in a narrow window the new answer is further down
    const added = ids.filter((id) => !before.current.includes(id)).at(-1); // of two, the one compared with
    before.current = ids;
    if (added === undefined) return;
    const side = sides.current?.children[ids.indexOf(added)] as HTMLElement | undefined;
    side?.focus({ preventScroll: true });
    // From the question on, if the start of both answers then fits.
    sides.current?.previousElementSibling?.scrollIntoView?.({ block: "start" });
    const end = Math.min(window.innerHeight, below.current?.getBoundingClientRect().top ?? Infinity);
    const lowest = Math.max(...[...sides.current?.children ?? []].map((other) => other.getBoundingClientRect().top));
    if (lowest + START_PX > end) side?.scrollIntoView?.({ block: "start" });
  }, [ids.join(" ")]);
  return (
    <div className="side-by-side" ref={sides}>
      {answers.map((message) => (
        <section key={message.id} tabIndex={-1} className="side"
          aria-label={labelOf(message.model)}>
          <h2 className="side-heading">{labelOf(message.model)}</h2>
          <Reply message={message} label={labelOf(message.model)} estimate={estimate} read={read} busy={busy}
            byGoogle={byGoogle(message)} heldBackLink={heldBackLink} onWithoutFiles={retryLabel(message) ? () => onWithoutFiles(message) : undefined}>
            <div className="actions">
              <button type="button" className="button" onClick={() => onContinue(message)}>Continue from this one</button>
              {!isRunning(message) && saveOf?.(message)}
              {!isRunning(message) && endNote(message) && retryLabel(message) && (
                <button type="button" className="button" disabled={busy} onClick={() => onRetry(message)}>{retryLabel(message)}</button>
              )}
            </div>
          </Reply>
        </section>
      ))}
    </div>
  );
}
