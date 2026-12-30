import { type KeyboardEvent, useRef, useState } from "react";

/** A text box that sends: Enter sends, Shift+Enter makes a new line, and a failed send keeps the text. */
export function useDraft(start: string, canSend: boolean, onSend: (text: string) => Promise<boolean>) {
  const [draft, setDraft] = useState(start);
  const [sending, setSending] = useState(false);
  const busy = useRef(false); // set at once, so a second Enter in the same moment finds it
  const ready = canSend && draft.trim() !== "";

  async function submit() {
    if (!ready || busy.current) return;
    busy.current = true;
    setSending(true);
    try {
      if (await onSend(draft)) setDraft("");
    } finally {
      busy.current = false;
      setSending(false);
    }
  }

  function onKeyDown(event: KeyboardEvent) {
    // keyCode 229: Safari ends a composition before the Enter that ended it.
    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing || event.keyCode === 229) return;
    event.preventDefault();
    submit();
  }

  return { draft, setDraft, sending, ready: ready && !sending, submit, onKeyDown };
}
