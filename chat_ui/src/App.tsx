import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, createChat, deleteChat, freeModel, loadModel, updateChat } from "./api";
import { ChatList } from "./ChatList";
import { Conversation } from "./Conversation";
import { ModelBar } from "./ModelBar";
import type { OpenChat, Status } from "./types";
import { useChatList } from "./useChatList";
import { useNarrow } from "./useNarrow";
import { useOpenChat } from "./useOpenChat";
import { useStatus } from "./useStatus";
import { useUnsent } from "./useUnsent";

export function App() {
  const { status, problem, refresh } = useStatus();
  const { chats, problem: listProblem, reload: reloadChats } = useChatList(status);
  const [known, setKnown] = useState<Status | null>(null);
  const [note, setNote] = useState<{ text: string; failed: boolean } | null>(null); // about the last thing done here
  const [selected, setSelected] = useState<string | null>(null);
  const [think, setThink] = useState(false);
  const { id: openId, view, made, ...place } = useOpenChat();
  const unsent = useUnsent();
  const making = useRef<Promise<OpenChat> | null>(null);
  const main = useRef<HTMLElement>(null);
  const box = useRef<HTMLTextAreaElement>(null);
  const toFocus = useRef<typeof main | typeof box | null>(null);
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
    toFocus.current = main;
    if (id === openId) goToChat();
    else place.open(id);
  }

  function goToChat() {
    toFocus.current?.current?.focus(); // in a narrow window the list is below the chat, so this also scrolls
    toFocus.current = null;
  }
  useEffect(goToChat, [view]); // once the new chat has taken the old one's place

  /** The start screen becomes the new chat. While one is being made, whoever asks gets that same one. */
  function makeChat(): Promise<OpenChat> {
    making.current ??= createChat().then((chat) => {
      unsent.move(null, chat.id);
      place.adopt(chat);
      reloadChats();
      return chat;
    }).finally(() => { making.current = null; });
    return making.current;
  }

  function startChat() {
    toFocus.current = box; // so what is typed from now on goes into the new chat
    if (openId === null) goToChat();
    else place.leave();
    return attempt(async () => {
      try {
        await makeChat();
      } catch (error) {
        if (box.current?.value) place.open(null); // stay with what was typed
        else place.back();
        throw error;
      }
    });
  }

  function remove(id: string) {
    attempt(async () => {
      const answer = await deleteChat(id);
      unsent.forget(id);
      if (id === openId) place.open(null);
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
    unsent.move(openId, null);
    place.open(null);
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
        <Conversation key={view} chatId={openId} made={made} title={chats?.find((chat) => chat.id === openId)?.title}
          status={known} offline={problem !== null} model={selected} think={think} main={main} box={box}
          draft={unsent.of(openId)} onDraft={(text) => unsent.write(openId, text)} onSent={unsent.forget}
          onThink={setThink} onNew={startChat} onMake={makeChat} onChanged={changed} onGone={gone} />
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
