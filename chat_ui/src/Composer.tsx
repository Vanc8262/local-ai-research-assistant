import { type MouseEvent, type RefObject, useEffect, useRef } from "react";
import { useDraft } from "./useDraft";

const DOUBLE_CLICK_MS = 500;

type Props = {
  draft: string;
  label: string | null; // the model that will answer, or null when there is none
  blocked: string | null; // why nothing can be asked, such as no model
  think: boolean | null; // null for a model that cannot
  answering: boolean;
  waitingFor?: string | null; // why nothing can be sent now
  problem: string | null;
  focusFirst?: boolean;
  frame?: RefObject<HTMLDivElement | null>;
  box?: RefObject<HTMLTextAreaElement | null>;
  onDraft: (text: string) => void;
  onThink: (on: boolean) => void;
  onSend: (text: string) => Promise<unknown>;
  onStop: () => void;
};

/** The box at the bottom. While an answer is under way, Stop takes the place of Send. */
export function Composer({ draft, label, blocked, think, answering, waitingFor = null, problem, focusFirst, frame, box, onDraft, onThink,
  onSend, onStop }: Props) {
  const clickedAt = useRef(-Infinity); // on Send
  const canSend = blocked === null && !answering && waitingFor === null;
  const { sending, ready, submit, onKeyDown } = useDraft(draft, canSend, onSend);

  useEffect(() => { // a browser starts at the front of text that was kept
    if (draft) box?.current?.setSelectionRange(draft.length, draft.length);
  }, []);

  function click(event: MouseEvent) {
    const now = performance.now();
    if (!answering) {
      clickedAt.current = now;
      submit();
    } else if (now - clickedAt.current > DOUBLE_CLICK_MS) { // else the second click of a double click on Send
      onStop();
      // From the keyboard: Send is off while the box is empty, which would drop the keyboard's place.
      if (event.detail === 0) box?.current?.focus();
    }
  }

  return (
    <div className="composer" ref={frame}>
      {problem && <p className="problem" role="alert">{problem}</p>}
      {waitingFor && <p className="sky">{waitingFor}</p>}
      <div className="composer-line">
        <label className={blocked ? "sky" : "muted"} htmlFor="question-box">{blocked ?? `Ask ${label}`}</label>
        <span className="private"><Lock /> Private, stays on this PC</span>
      </div>
      <textarea id="question-box" className="field box" ref={box} value={draft} readOnly={sending} autoFocus={focusFirst}
        onChange={(event) => onDraft(event.target.value)} onKeyDown={onKeyDown} />
      <div className="composer-line">
        {think !== null && (
          <button type="button" className="button" aria-pressed={think} onClick={() => onThink(!think)}>Think</button>
        )}
        {/* One button, so the keyboard keeps its place. */}
        <button type="button" className={answering ? "button composer-send" : "button is-main composer-send"}
          disabled={!answering && !ready} onClick={click}>{answering ? "Stop" : "Send"}</button>
      </div>
    </div>
  );
}

const Lock = () => (
  <svg aria-hidden="true" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6">
    <rect x="3" y="7" width="10" height="7" rx="1.5" /><path d="M5 7V5a3 3 0 0 1 6 0v2" />
  </svg>
);
