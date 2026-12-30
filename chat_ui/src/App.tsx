import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, createChat, deleteChat, freeModel, listChats, loadModel, updateChat } from "./api";
import { ChatList } from "./ChatList";
import { ModelBar } from "./ModelBar";
import type { Chat, Status } from "./types";
import { useStatus } from "./useStatus";

export function App() {
  const { status, problem, refresh } = useStatus();
  const [chats, setChats] = useState<Chat[] | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [openId, setOpenId] = useOpenChat();
  const starting = useRef(false);
  const main = useRef<HTMLElement>(null);

  if (status && !status.models.some((model) => model.id === selected)) {
    const first = firstModel(status);
    if (first !== selected) setSelected(first);
  }

  /** Run one request and show what went wrong, if anything did. */
  const attempt = useCallback(async (work: () => Promise<void>) => {
    setFailure(null);
    try {
      await work();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      // The status call reports these two itself, and takes the message away again when they are over.
      if (error.code === "offline" || error.code === "signed_out") refresh();
      else setFailure(error.message);
    }
  }, [refresh]);

  const online = status !== null;
  const running = status?.running?.message_id;
  useEffect(() => {
    if (!online) return;
    listChats().then(setChats, (error: ApiError) => setFailure(error.message));
  }, [online, running]); // a reply that starts or ends changes the list's order and marks

  const reloadChats = async () => setChats(await listChats());

  function pick(id: string) {
    setSelected(id);
    const off = status?.models.find((model) => model.id === id)?.state === "off";
    if (off && !status?.running) attempt(async () => { await loadModel(id); refresh(); });
  }

  function show(id: string) {
    setOpenId(id);
    main.current?.focus(); // on a phone the list is below the chat, so this also scrolls up to it
  }

  async function startChat() {
    if (starting.current) return; // a double click makes one chat
    starting.current = true;
    await attempt(async () => {
      const chat = await createChat();
      await reloadChats();
      show(chat.id);
    });
    starting.current = false;
  }

  function remove(id: string) {
    attempt(async () => {
      await deleteChat(id);
      if (id === openId) setOpenId(null);
      await reloadChats();
    });
  }

  const openChat = chats?.find((chat) => chat.id === openId);
  const message = problem?.message ?? failure ?? status?.last_error?.message;

  return (
    <div className="app">
      <header className="app-header">
        {status && (
          <ModelBar status={status} selected={selected} onPick={pick}
            onFree={() => attempt(async () => { await freeModel(); refresh(); })} />
        )}
        {!status && !problem && <p className="app-waiting muted">Checking which models are ready.</p>}
        {message && <p className="app-problem" role="alert">{message}</p>}
      </header>
      <div className="app-columns">
        <ChatList chats={chats} current={openId} onOpen={show} onNew={startChat} onDelete={remove}
          onRename={(id, title) => attempt(async () => { await updateChat(id, { title }); await reloadChats(); })} />
        <main className="app-main" ref={main} tabIndex={-1}>
          {openChat ? (
            <>
              <h1 className="app-title">{openChat.title}</h1>
              <p className="muted">Nothing to show yet.</p>
            </>
          ) : (openId === null || chats) && (
            <>
              <h1 className="app-title">Pick a chat, or start a new one.</h1>
              <button type="button" className="button" onClick={startChat}>New chat</button>
            </>
          )}
        </main>
        <aside className="app-side" aria-labelledby="how-made">
          <h2 id="how-made" className="app-side-heading">How this answer was made</h2>
          <p className="muted">Nothing to show yet.</p>
        </aside>
      </div>
    </div>
  );
}

/** The loaded model, or the one loading, else the default. */
function firstModel({ models, default_model }: Status): string | null {
  const first = models.find((model) => model.state === "ready") ?? models.find((model) => model.state === "loading")
    ?? models.find((model) => model.id === default_model) ?? models[0];
  return first?.id ?? null;
}

/** The open chat's id, kept in the address (#/chat/<id>) so a refresh comes back to it. */
function useOpenChat(): [string | null, (id: string | null) => void] {
  const [id, setId] = useState(chatInAddress);
  useEffect(() => {
    const follow = () => setId(chatInAddress());
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, []);
  return [id, (next) => {
    if (next) location.hash = `#/chat/${next}`;
    else history.replaceState(null, "", location.pathname);
    setId(next);
  }];
}

const chatInAddress = () => /^#\/chat\/([\w-]+)$/.exec(location.hash)?.[1] ?? null;
