import { type KeyboardEvent, useRef, useState } from "react";

/** Sends what a text box holds: Enter sends, Shift+Enter makes a new line. Whoever keeps the text clears it. */
export function useDraft(draft: string, canSend: boolean, onSend: (text: string) => Promise<unknown>) {
  const [sending, setSending] = useState(false);
  const busy = useRef(false); // set at once, so a second Enter in the same moment finds it
  const ready = canSend && draft.trim() !== "";

  async function submit() {
    if (!ready || busy.current) return;
    busy.current = true;
    setSending(true);
    try {
      await onSend(draft);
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

  // Ready also while it sends: a button that is switched off loses the keyboard's place.
  return { sending, ready, submit, onKeyDown };
}
