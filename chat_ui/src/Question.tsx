import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { Steps } from "./Steps";
import type { Say } from "./useChat";
import { useDraft } from "./useDraft";

type SendEdit = (text: string, say: Say) => Promise<void>;

type Props = {
  id: string;
  save?: ReactNode; // to the project's notes
  text: string;
  at: number;
  of: number;
  busy: boolean;
  blocked: string | null; // why no question can be sent, also when nothing is running
  where?: string | null; // who answers an edit, and where
  toGoogle?: boolean;
  draft: string | undefined; // the edit under way
  onStep: (to: number) => void;
  onDraft: (text: string) => void;
  onCancel: () => void;
  onEdit: SendEdit;
};

/** One question. An edit asks it again beside this one, so nothing is overwritten. */
export function Question({ id, save, text, at, of, busy, blocked, where, toGoogle, draft, onStep, onDraft, onCancel, onEdit }: Props) {
  const pressed = useRef(false); // an edit kept from before does not take the keyboard
  const editButton = useRef<HTMLButtonElement>(null);

  function cancel() {
    onCancel();
    requestAnimationFrame(() => editButton.current?.focus());
  }

  function edit() {
    pressed.current = true;
    onDraft(text);
  }

  if (draft !== undefined) {
    return <EditBox id={id} draft={draft} busy={busy} blocked={blocked} where={where} toGoogle={toGoogle} takesKeyboard={pressed.current} onDraft={onDraft}
      onCancel={cancel} onSend={onEdit} />;
  }
  return (
    <article className="question" id={`answer-${id}`} tabIndex={-1} aria-label="Your question">
      <p className="question-text">{text}</p>
      <div className="actions">
        <button type="button" className="button" ref={editButton} disabled={busy} onClick={edit}>Edit</button>
        {save}
        <Steps kind="Question" at={at} of={of} onStep={onStep} />
      </div>
    </article>
  );
}

type EditProps = {
  id: string;
  draft: string;
  busy: boolean;
  blocked: string | null;
  where?: string | null;
  toGoogle?: boolean;
  takesKeyboard: boolean;
  onDraft: (text: string) => void;
  onCancel: () => void;
  onSend: SendEdit;
};

function EditBox({ id, draft, busy, blocked, where, toGoogle = false, takesKeyboard, onDraft, onCancel, onSend }: EditProps) {
  const [problem, setProblem] = useState<string | null>(null);
  const field = useRef<HTMLTextAreaElement>(null);
  const whereId = useId();
  useEffect(() => field.current?.setSelectionRange(draft.length, draft.length), []); // a browser starts at the front
  const { sending, ready, submit, onKeyDown } = useDraft(draft, !busy && blocked === null, (changed) => onSend(changed, setProblem));
  return (
    <div className="question is-edited" id={`answer-${id}`} tabIndex={-1} role="group" aria-label="Edit your question"
      onKeyDown={(event) => { // not when the box itself has the keyboard, as after "Open message"
        if (event.key === "Escape" && !event.nativeEvent.isComposing && event.target !== event.currentTarget) onCancel();
      }}>
      <textarea className="field writing" aria-label="Your question" ref={field} value={draft} readOnly={sending} aria-describedby={blocked ?? where ? whereId : undefined} autoFocus={takesKeyboard}
        onChange={(event) => { onDraft(event.target.value); setProblem(null); }} onKeyDown={onKeyDown} />
      {problem && <p className="problem" role="alert">{problem}</p>}
      {(blocked ?? where) && <p className={toGoogle ? "next" : "muted"} id={whereId} role="status">{blocked ?? where}</p>}
      <div className="actions">
        <button type="button" className="button is-main" disabled={!ready} onClick={submit}>Send</button>
        <button type="button" className="button" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}
