import { type ReactNode, useEffect, useRef, useState } from "react";
import { CompareConfirm } from "./Compare";
import { Steps } from "./Steps";
import type { Message, Model } from "./types";

const COPIED_MS = 2_000;

type Props = {
  message: Message;
  others: Model[]; // the installed models that did not write this answer
  at: number;
  of: number;
  busy: boolean;
  save?: ReactNode; // to the project's notes
  hasAnswerFrom: (model: Model) => boolean;
  onStep: (to: number) => void;
  onRetry: (model?: Model) => void; // on its own model when none is given
  onCompare: (model: Model) => void;
};

/** What can be done with an answer that has ended. */
export function AnswerActions({ message, others, at, of, busy, save, hasAnswerFrom, onStep, onRetry, onCompare }: Props) {
  const [picking, setPicking] = useState<"retry" | "compare" | null>(null);
  const [asking, setAsking] = useState<Model | null>(null);
  const [about, setAbout] = useState(message.id);
  if (about !== message.id) { // another answer took this place
    setAbout(message.id);
    setPicking(null);
    setAsking(null);
  }
  const retryButton = useRef<HTMLButtonElement>(null); // on another model
  const compareButton = useRef<HTMLButtonElement>(null);
  const whole = message.state === "done";
  const [only] = others;
  const several = others.length > 1;

  function toggle(list: "retry" | "compare") {
    setAsking(null);
    setPicking(picking === list ? null : list);
  }

  function choose(what: "retry" | "compare", model: Model) {
    setPicking(null);
    (what === "retry" ? retryButton : compareButton).current?.focus(); // the pressed one goes away, and it can be refused
    if (what === "retry") onRetry(model);
    else if (hasAnswerFrom(model)) onCompare(model);
    else setAsking(model);
  }

  function closeConfirm() {
    setAsking(null);
    compareButton.current?.focus();
  }

  const onOther = (what: "retry" | "compare") => (several ? toggle(what) : choose(what, only));
  const listProps = (what: "retry" | "compare") => (several ? { "aria-expanded": picking === what } : {});

  return (
    <>
      <div className="actions">
        {message.content && <CopyButton key={message.id} text={message.content} />}
        {save}
        <button type="button" className="button" disabled={busy} onClick={() => onRetry()}>Retry</button>
        {only && (
          <button type="button" className="button" ref={retryButton} disabled={busy} {...listProps("retry")}
            onClick={() => onOther("retry")}>
            Retry on {several ? "another model" : only.label}
          </button>
        )}
        {only && whole && (
          <button type="button" className="button" ref={compareButton} disabled={busy} {...listProps("compare")}
            onClick={() => onOther("compare")}>Compare both answers</button>
        )}
        <Steps kind="Answer" at={at} of={of} onStep={onStep} />
      </div>
      {picking && !busy && (
        <div className="actions" role="group" aria-label={picking === "retry" ? "Retry on" : "Compare with"}>
          <span className="muted">{picking === "retry" ? "Retry on" : "Compare with"}</span>
          {others.map((model) => (
            <button type="button" className="button" key={model.id} onClick={() => choose(picking, model)}>{model.label}</button>
          ))}
        </div>
      )}
      {asking && !busy && (
        <CompareConfirm model={asking} onRun={() => { closeConfirm(); onCompare(asking); }} onCancel={closeConfirm} />
      )}
    </>
  );
}

export function CopyButton({ text, label = "Copy" }: { text: string; label?: string }) {
  const [said, setSaid] = useState<string | null>(null);
  const timer = useRef(0);
  useEffect(() => () => window.clearTimeout(timer.current), []);

  async function copy() {
    let result = "Copied";
    try {
      await navigator.clipboard.writeText(text);
    } catch { // the browser refused, or has no clipboard for this page
      result = "Could not copy";
    }
    setSaid(result);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setSaid(null), COPIED_MS);
  }

  return <button type="button" className="button" onClick={copy}><span aria-live="polite">{said ?? label}</span></button>;
}
