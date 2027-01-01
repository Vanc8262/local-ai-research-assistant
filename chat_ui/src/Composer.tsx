import { type MouseEvent, type ReactNode, type RefObject, useEffect, useRef } from "react";
import { createPortal } from "react-dom";
import { useDraft } from "./useDraft";

const DOUBLE_CLICK_MS = 500;

/** Where its parts go in the message box. The model's dropdown stands between them and belongs to the page: it has to
 * stay as it is, open or loading, when another chat takes this one's place. */
export type Places = { words: HTMLElement | null; actions: HTMLElement | null };

type Props = Places & {
  draft: string;
  label: string | null; // the model that will answer, or null when there is none
  where?: string | null; // where the question goes, in a public project
  toGoogle?: boolean;
  blocked: string | null; // why nothing can be asked, such as no model
  files?: ReactNode; // the button that says which files are used, in a project
  think: boolean | null; // null for a model that cannot
  answering: boolean;
  waitingFor?: string | null; // why nothing can be sent now
  problem: string | null;
  focusFirst?: boolean;
  box?: RefObject<HTMLTextAreaElement | null>;
  onDraft: (text: string) => void;
  onThink: (on: boolean) => void;
  onSend: (text: string) => Promise<unknown>;
  onStop: () => void;
};

/** What a chat puts in the message box. While an answer is under way, Stop takes the place of Send. */
export function Composer({ words, actions, draft, label, where, toGoogle = false, blocked, files, think, answering, waitingFor = null, problem, focusFirst, box,
  onDraft, onThink, onSend, onStop }: Props) {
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
    <>
      {words && createPortal(
        <>
          {problem && <p className="problem" role="alert">{problem}</p>}
          {waitingFor && <p className="next">{waitingFor}</p>}
          <label className={blocked || toGoogle ? "next" : "muted"} htmlFor="question-box">{blocked ?? (where ? `Ask ${label}. ${where}` : `Ask ${label}`)}</label>
          <textarea id="question-box" className="writing" ref={box} value={draft} readOnly={sending} autoFocus={focusFirst}
            onChange={(event) => onDraft(event.target.value)} onKeyDown={onKeyDown} />
        </>, words)}
      {actions && createPortal(
        <>
          {files}
          {think !== null && (
            <button type="button" className="button is-inside" aria-pressed={think} onClick={() => onThink(!think)}>Think</button>
          )}
          {/* One button, so the keyboard keeps its place. */}
          <button type="button" className={answering ? "button ask-send" : "button is-main ask-send"}
            disabled={!answering && !ready} onClick={click}>{answering ? "Stop" : "Send"}</button>
        </>, actions)}
    </>
  );
}
