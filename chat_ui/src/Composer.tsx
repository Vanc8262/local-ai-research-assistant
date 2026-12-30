import { type RefObject, useRef } from "react";
import { useDraft } from "./useDraft";

const DOUBLE_CLICK_MS = 500;

type Props = {
  label: string | null; // the model that will answer, or null when there is none
  think: boolean | null; // null for a model that cannot
  answering: boolean;
  waitingFor?: string | null; // why nothing can be sent now
  problem: string | null;
  focusFirst?: boolean;
  frame?: RefObject<HTMLDivElement | null>;
  onThink: (on: boolean) => void;
  onSend: (text: string) => Promise<boolean>;
  onStop: () => void;
  onTyping?: () => void;
};

/** The box at the bottom. While an answer is under way, Stop takes the place of Send. */
export function Composer({ label, think, answering, waitingFor = null, problem, focusFirst, frame, onThink, onSend, onStop,
  onTyping }: Props) {
  const sentAt = useRef(-Infinity);
  const canSend = label !== null && !answering && waitingFor === null;
  const { draft, setDraft, sending, ready, submit, onKeyDown } = useDraft("", canSend, async (text) => {
    const sent = await onSend(text);
    sentAt.current = performance.now();
    return sent;
  });

  function stop() {
    // The second click of a double click on Send lands on Stop.
    if (performance.now() - sentAt.current > DOUBLE_CLICK_MS) onStop();
  }

  return (
    <div className="composer" ref={frame}>
      {problem && <p className="problem" role="alert">{problem}</p>}
      {waitingFor && <p className="sky">{waitingFor}</p>}
      <div className="composer-line">
        <label className="muted" htmlFor="question-box">{label ? `Ask ${label}` : "No model to ask"}</label>
        <span className="private"><Lock /> Private, stays on this PC</span>
      </div>
      <textarea id="question-box" className="field box" value={draft} readOnly={sending} autoFocus={focusFirst}
        onChange={(event) => { setDraft(event.target.value); onTyping?.(); }} onKeyDown={onKeyDown} />
      <div className="composer-line">
        {think !== null && (
          <button type="button" className="button" aria-pressed={think} onClick={() => onThink(!think)}>Think</button>
        )}
        {/* One button, so the keyboard keeps its place. */}
        <button type="button" className={answering ? "button composer-send" : "button is-main composer-send"}
          disabled={!answering && !ready} onClick={answering ? stop : submit}>{answering ? "Stop" : "Send"}</button>
      </div>
    </div>
  );
}

const Lock = () => (
  <svg aria-hidden="true" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6">
    <rect x="3" y="7" width="10" height="7" rx="1.5" /><path d="M5 7V5a3 3 0 0 1 6 0v2" />
  </svg>
);
