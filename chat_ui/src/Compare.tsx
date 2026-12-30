import { useEffect, useRef } from "react";
import { count } from "./format";
import { Reply } from "./Reply";
import { endNote, isRunning } from "./states";
import type { Message, Model } from "./types";

type ConfirmProps = { model: Model; onRun: () => void; onCancel: () => void };

/** Says what a comparison will do, before anything runs. */
export function CompareConfirm({ model, onRun, onCancel }: ConfirmProps) {
  const time = model.estimate_s === null ? "The switch has not been timed yet."
    : `The switch takes about ${count(model.estimate_s, "second")}.`;
  return (
    <div className="confirm" role="group" aria-label="Compare both answers">
      <p>Runs this question on {model.label}.{model.state !== "ready" && ` ${time}`}</p>
      <div className="actions">
        <button type="button" className="button is-main" autoFocus onClick={onRun}>Run it</button>
        <button type="button" className="button" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

type Props = {
  answers: Message[]; // the first one, and the one it is compared with
  labelOf: (model: string | null) => string;
  estimate: number | null;
  busy: boolean;
  onContinue: (message: Message) => void;
  onRetry: (message: Message) => void;
};

/** Two answers to one question, beside each other, or below each other in a narrow window. */
export function SideBySide({ answers, labelOf, estimate, busy, onContinue, onRetry }: Props) {
  const sides = useRef<HTMLDivElement>(null);
  const before = useRef<string[]>([]);
  const ids = answers.map(({ id }) => id);
  useEffect(() => { // the pressed button is gone, and in a narrow window the new answer is further down
    const added = ids.filter((id) => !before.current.includes(id)).at(-1); // of two, the one compared with
    before.current = ids;
    if (added === undefined) return;
    const side = sides.current?.children[ids.indexOf(added)] as HTMLElement | undefined;
    side?.focus({ preventScroll: true });
    side?.scrollIntoView?.({ block: "start" });
  }, [ids.join(" ")]);
  return (
    <div className="side-by-side" ref={sides}>
      {answers.map((message) => (
        <section key={message.id} tabIndex={-1} className="side"
          aria-label={labelOf(message.model)}>
          <h2 className="side-heading">{labelOf(message.model)}</h2>
          <Reply message={message} label={labelOf(message.model)} estimate={estimate}>
            <div className="actions">
              <button type="button" className="button" onClick={() => onContinue(message)}>Continue from this one</button>
              {!isRunning(message) && endNote(message) && (
                <button type="button" className="button" disabled={busy} onClick={() => onRetry(message)}>Retry</button>
              )}
            </div>
          </Reply>
        </section>
      ))}
    </div>
  );
}
