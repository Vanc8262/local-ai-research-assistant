import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, createChat, deleteChat, freeModel, loadModel, updateChat } from "./api";
import { ChatList } from "./ChatList";
import { Conversation } from "./Conversation";
import { ModelBar } from "./ModelBar";
import { isIdle, type Passing, passing } from "./states";
import type { OpenChat, Status } from "./types";
import { useChatList } from "./useChatList";
import { useNarrow } from "./useNarrow";
import { useOpenChat } from "./useOpenChat";
import { useStatus } from "./useStatus";
import { useUnsent } from "./useUnsent";

type Note = { text: string; failed: boolean; passing?: Passing | null };

export function App() {
  const { status, problem, refresh } = useStatus();
  const { chats, problem: listProblem, reload: reloadChats } = useChatList(status);
  const [known, setKnown] = useState<Status | null>(null);
  const [note, setNote] = useState<Note | null>(null); // about the last thing done here
  const [selected, setSelected] = useState<string | null>(null);
  const [think, setThink] = useState(false);
  const { id: openId, view, made, ...place } = useOpenChat();
  const unsent = useUnsent();
  const removing = useRef<string | null>(null); // the chat that is being deleted here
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
      const passes = passing(error);
      setNote({ text: error.message, failed: true, passing: passes });
      if (passes) refresh();
    }
  }, [refresh]);

  const offline = problem !== null;
  const passed = (what: Passing) => setNote((old) => (old?.passing === what ? null : old));
  useEffect(() => { if (!offline) passed("lost"); }, [offline]);
  useEffect(() => { if (status && isIdle(status)) passed("busy"); }, [status]);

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
        if (box.current?.value) place.stay(); // with what was typed
        else place.back();
        throw error;
      }
    });
  }

  function remove(id: string) {
    attempt(async () => {
      removing.current = id;
      let answer: { message: string } | null;
      try {
        answer = await deleteChat(id);
      } finally {
        removing.current = null;
      }
      unsent.forgetChat(id);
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

  /** The open chat is not there any more. What was typed in it goes to the start screen. */
  function gone(message: string) {
    if (openId === removing.current) return; // remove() does the rest
    if (document.activeElement === box.current) toFocus.current = box;
    unsent.move(openId, null);
    if (openId) unsent.forgetChat(openId);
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
        {note && !(note.passing === "lost" && offline) && ( // the status says it already
          <div className="problem app-note">
            <p role={note.failed ? "alert" : "status"}>{note.text}</p>
            <button type="button" className="button" onClick={() => setNote(null)}>Dismiss</button>
          </div>
        )}
      </header>
      <div className="app-columns">
        {!narrow && list}
        <Conversation key={view} chatId={openId} made={made} title={chats?.find((chat) => chat.id === openId)?.title}
          status={known} offline={offline} model={selected} think={think} main={main} box={box}
          unsent={unsent}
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
