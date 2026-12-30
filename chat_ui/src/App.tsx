import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, createChat, deleteChat, freeModel, loadModel, updateChat } from "./api";
import { ChatList } from "./ChatList";
import { Conversation } from "./Conversation";
import { ModelBar } from "./ModelBar";
import type { Status } from "./types";
import { useChatList } from "./useChatList";
import { useNarrow } from "./useNarrow";
import { useStatus } from "./useStatus";

export function App() {
  const { status, problem, refresh } = useStatus();
  const { chats, problem: listProblem, reload: reloadChats } = useChatList(status);
  const [known, setKnown] = useState<Status | null>(null);
  const [note, setNote] = useState<{ text: string; failed: boolean } | null>(null); // about the last thing done here
  const [selected, setSelected] = useState<string | null>(null);
  const [think, setThink] = useState(false);
  const [openId, setOpenId] = useOpenChat();
  const starting = useRef(false);
  const main = useRef<HTMLElement>(null);
  const toChat = useRef(false);
  const narrow = useNarrow();

  if (status && status !== known) setKnown(status);
  if (status && !status.models.some((model) => model.id === selected)) {
    const first = firstModel(status);
    if (first !== selected) setSelected(first);
  }

  /** Run one request and show what went wrong, if anything did. */
  const attempt = useCallback(async (work: () => Promise<void>) => {
    setNote(null);
    try {
      await work();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      // The status call reports these two itself, and takes the message away again when they are over.
      if (error.code === "offline" || error.code === "signed_out") refresh();
      else setNote({ text: error.message, failed: true });
    }
  }, [refresh]);

  function pick(id: string) {
    setSelected(id);
    const off = status?.models.find((model) => model.id === id)?.state === "off";
    if (off && !status?.running) attempt(async () => { await loadModel(id); refresh(); });
  }

  function show(id: string) {
    toChat.current = true;
    if (id === openId) goToChat();
    else setOpenId(id);
  }

  function goToChat() {
    if (toChat.current) main.current?.focus(); // in a narrow window the list is below the chat, so this also scrolls
    toChat.current = false;
  }
  useEffect(goToChat, [openId]); // once the new chat has taken the old one's place

  async function startChat() {
    if (starting.current) return; // a double click makes one chat
    starting.current = true;
    try {
      await attempt(async () => {
        const chat = await createChat();
        reloadChats();
        show(chat.id);
      });
    } finally {
      starting.current = false;
    }
  }

  function remove(id: string) {
    attempt(async () => {
      const answer = await deleteChat(id);
      if (id === openId) setOpenId(null);
      if (answer?.message) setNote({ text: answer.message, failed: false });
      await reloadChats();
    });
  }

  function changed() {
    setNote(null);
    refresh();
    reloadChats();
  }

  function gone(message: string) {
    setOpenId(null);
    setNote({ text: message, failed: true });
    reloadChats();
  }

  // The status call already says it when the app cannot be reached, which is why the others failed too.
  const problems = problem ? [problem.message]
    : [...new Set([listProblem, status?.last_error?.message])].filter((text) => text !== null && text !== undefined);

  const list = (
    <ChatList key="chats" chats={chats} current={openId} onOpen={show} onNew={startChat} onDelete={remove}
      onRename={(id, title) => attempt(async () => { await updateChat(id, { title }); await reloadChats(); })} />
  );
  return (
    <div className="app">
      <header className="app-header">
        {status && (
          <ModelBar status={status} selected={selected} onPick={pick}
            onFree={() => attempt(async () => { await freeModel(); refresh(); })} />
        )}
        {!status && !problem && <p className="app-waiting muted">Checking which models are ready.</p>}
        {problems.map((text) => <p key={text} className="problem" role="alert">{text}</p>)}
        {note && (
          <div className="problem app-note">
            <p role={note.failed ? "alert" : "status"}>{note.text}</p>
            <button type="button" className="button" onClick={() => setNote(null)}>Dismiss</button>
          </div>
        )}
      </header>
      <div className="app-columns">
        {!narrow && list}
        <Conversation key={openId ?? "none"} chatId={openId} title={chats?.find((chat) => chat.id === openId)?.title}
          status={known} offline={problem !== null} model={selected} think={think} main={main} onThink={setThink}
          onNew={startChat} onChanged={changed} onOpen={setOpenId} onGone={gone} />
        {narrow && list}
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
