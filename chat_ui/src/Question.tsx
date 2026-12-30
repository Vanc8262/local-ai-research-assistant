import { useRef, useState } from "react";
import { Steps } from "./Steps";
import { useDraft } from "./useDraft";

type Props = {
  text: string;
  at: number;
  of: number;
  busy: boolean;
  onStep: (to: number) => void;
  onEdit: (text: string) => Promise<boolean>;
};

/** One question. An edit asks it again beside this one, so nothing is overwritten. */
export function Question({ text, at, of, busy, onStep, onEdit }: Props) {
  const [editing, setEditing] = useState(false);
  const editButton = useRef<HTMLButtonElement>(null);

  function close() {
    setEditing(false);
    requestAnimationFrame(() => editButton.current?.focus());
  }

  if (editing) return <EditBox text={text} busy={busy} onCancel={close} onSend={async (changed) => {
    const sent = await onEdit(changed);
    if (sent) close();
    return sent;
  }} />;
  return (
    <article className="question" aria-label="Your question">
      <p className="question-text">{text}</p>
      <div className="actions">
        <button type="button" className="button" ref={editButton} disabled={busy} onClick={() => setEditing(true)}>Edit</button>
        <Steps kind="Question" at={at} of={of} onStep={onStep} />
      </div>
    </article>
  );
}

type EditProps = { text: string; busy: boolean; onCancel: () => void; onSend: (text: string) => Promise<boolean> };

function EditBox({ text, busy, onCancel, onSend }: EditProps) {
  const { draft, setDraft, sending, ready, submit, onKeyDown } = useDraft(text, !busy, onSend);
  return (
    <div className="question" role="group" aria-label="Edit your question"
      onKeyDown={(event) => { if (event.key === "Escape" && !event.nativeEvent.isComposing) onCancel(); }}>
      <textarea className="field box" aria-label="Your question" value={draft} readOnly={sending} autoFocus
        onChange={(event) => setDraft(event.target.value)} onKeyDown={onKeyDown} />
      <div className="actions">
        <button type="button" className="button is-main" disabled={!ready} onClick={submit}>Send</button>
        <button type="button" className="button" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}
