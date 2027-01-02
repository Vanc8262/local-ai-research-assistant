import { useEffect, useId, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { ApiError, getChat, makeChatPublic } from "./api";
import { number } from "./format";
import { AT_GOOGLE_FREE, DOUBLE_CLICK_MS } from "./GoPublic";
import { endedIn } from "./states";

type Props = {
  id: string; // of a private chat in a public project
  onChanged: () => void;
  onClosed: () => void;
};

/** Says that a whole private chat may be sent to Google, and asks. */
export function ReadChat({ id, onChanged, onClosed }: Props) {
  const [chat, setChat] = useState<{ title: string; messages: number } | null>(null); // as it was when it was agreed to
  const [problem, setProblem] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const busy = useRef(false); // set at once, so the second press of a double one finds it
  const shownAt = useRef(-Infinity); // when another number took the place of the one that was read
  const dialog = useRef<HTMLDialogElement>(null);
  const cancel = useRef<HTMLButtonElement>(null);
  const headingId = useId();
  const textId = useId();

  useEffect(() => {
    if (!dialog.current!.open) dialog.current!.showModal();
    cancel.current?.focus({ preventScroll: true });
    read(null);
  }, [id]);

  /** `why` it is read again, which is said once the chat is there. */
  async function read(why: string | null) {
    setChat(null);
    setProblem(null);
    try {
      const { title, messages } = await getChat(id);
      setChat({ title, messages: endedIn(messages) });
      setProblem(why);
      shownAt.current = performance.now();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setProblem(error.message);
    }
  }

  async function agree() {
    if (!chat || busy.current || performance.now() - shownAt.current < DOUBLE_CLICK_MS) return;
    busy.current = true;
    setSending(true);
    setProblem(null);
    try {
      await makeChatPublic(id, chat.messages);
      onChanged();
      dialog.current?.close();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      onChanged(); // what the page shows may not be so any more
      if (error.code === "chat_changed") await read(error.message);
      else setProblem(error.code === "offline" ? `${error.message} Gemini may be able to read the chat all the same.` : error.message);
    } finally {
      busy.current = false;
      setSending(false);
    }
  }

  return createPortal( // see GoPublic
    <dialog className="dialog" ref={dialog} aria-labelledby={headingId} aria-describedby={textId} onClose={onClosed}
      onCancel={(event) => { if (busy.current) event.preventDefault(); }}>
      <div className="dialog-inside">
        <div className="dialog-head"><h2 className="dialog-heading" id={headingId}>Let Gemini read this chat?</h2></div>
        <div className="dialog-body dialog-step" id={textId}>
          {problem && <p className="problem" role="alert">{problem}</p>}
          {/* Always the same one, so that a screen reader says what comes once the chat is there. */}
          <div className="dialog-step" role="status">
            {chat ? (
            <>
              <p className="summary plain">{chat.title}</p>
              <p>{`The whole chat may then be sent to Google: ${number(chat.messages, "message")}, with every version of a question or an answer.`}</p>
              <p>A private chat reads everything. So its answers can hold text from files and notes that stay on this PC, and that text goes with them.</p>
            </>
            ) : !problem && <p className="muted">Opening the chat.</p>}
          </div>
          {!chat && problem && <div className="actions"><button type="button" className="button" onClick={() => read(null)}>Look again</button></div>}
          <p>{AT_GOOGLE_FREE}</p>
        </div>
        <div className="dialog-foot actions">
          <button type="button" className="button is-main" aria-disabled={sending || !chat || undefined} onClick={agree}>Let Gemini read it</button>
          <button type="button" className="button" ref={cancel} aria-disabled={sending || undefined}
            onClick={() => { if (!busy.current) dialog.current?.close(); }}>Cancel</button>
          {sending && <span className="working" role="status">Making it public.</span>}
        </div>
      </div>
    </dialog>, document.body);
}
