import { type MouseEvent, useCallback, useEffect, useRef, useState } from "react";
import { AddingNotice } from "./AddingNotice";
import { AddModel } from "./AddModel";
import { addModel, type AddRequest, ApiError, cancelAdding, createChat, deleteChat, dismissAdding, freeModel, loadModel,
  updateChat } from "./api";
import { ChatList } from "./ChatList";
import { Conversation } from "./Conversation";
import { useKeyboardRoom } from "./keyboardRoom";
import { LookSetting } from "./LookSetting";
import { ModelPanel } from "./ModelPanel";
import { ModelPicker } from "./ModelPicker";
import { ModelState } from "./ModelState";
import { isOutside } from "./outside";
import { PairGate } from "./PairGate";
import { RemoteDialog } from "./Remote";
import { atWork, isAdding, isIdle, type Passing, passing } from "./states";
import type { OpenChat, Status } from "./types";
import { useChatList } from "./useChatList";
import { useNarrow } from "./useNarrow";
import { useOpenChat } from "./useOpenChat";
import { useStatus } from "./useStatus";
import { useUnsent } from "./useUnsent";

type Note = { text: string; failed: boolean; passing?: Passing | null };

/** The page: the chat, which a phone or laptop gets once it is paired. */
export function App() {
  useKeyboardRoom();
  return isOutside() ? <PairGate><ChatPage /></PairGate> : <ChatPage />;
}

function ChatPage() {
  const outside = isOutside(); // adding models and letting devices in are for the desktop
  const { status, problem, refresh } = useStatus();
  const { chats, problem: listProblem, reload: reloadChats } = useChatList(status);
  const [known, setKnown] = useState<Status | null>(null);
  const [note, setNote] = useState<Note | null>(null); // about the last thing done here
  const [selected, setSelected] = useState<string | null>(null); // the model for the next question
  const [think, setThink] = useState(false);
  const { id: openId, view, made, ...place } = useOpenChat();
  const unsent = useUnsent();
  const [dialog, setDialog] = useState(false);
  const opened = useRef<object | null>(null); // that opening of it, for an add that waited
  const [remoteDialog, setRemoteDialog] = useState(false);
  const remoteButton = useRef<HTMLButtonElement>(null);
  const addButton = useRef<HTMLButtonElement>(null);
  const removing = useRef<string | null>(null); // the chat that is being deleted here
  const making = useRef<Promise<OpenChat> | null>(null);
  const main = useRef<HTMLElement>(null);
  const frame = useRef<HTMLDivElement>(null);
  const box = useRef<HTMLTextAreaElement>(null);
  const [words, setWords] = useState<HTMLElement | null>(null); // where the open chat puts its parts, see Composer
  const [actions, setActions] = useState<HTMLElement | null>(null);
  const [howMade, setHowMade] = useState<HTMLElement | null>(null);
  const toFocus = useRef<typeof main | typeof box | null>(null);
  const narrow = useNarrow();

  if (status && status !== known) {
    setKnown(status);
    // The choice follows the model at work. Only one that was off before counts: a status that still shows the model
    // before must not undo a pick. Never the default: Van chooses.
    const before = known?.models.filter(({ state }) => state !== "off").map(({ id }) => id) ?? [];
    const started = atWork(status.models.filter(({ id }) => !before.includes(id)));
    if (started) setSelected(started.id);
    else if (!status.models.some(({ id }) => id === selected)) setSelected(atWork(status.models)?.id ?? null);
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
  useEffect(() => { if (status && !isAdding(status.adding)) passed("adding"); }, [status]);

  function pick(id: string) {
    setSelected(id);
    const off = status?.models.find((model) => model.id === id)?.state === "off";
    if (off && !status?.running) attempt(async () => { await loadModel(id); refresh(); });
    if (status?.adding?.model_id === id) dismissAdding().then(refresh, () => {}); // "ready to choose" is old now
  }

  /** The message box looks like one field, so a click on an empty part of it goes to the text. */
  function clickBox({ target }: MouseEvent) {
    const empty = (target as Element).matches(".ask-box, .ask-words, .ask-controls, .ask-actions");
    if (empty && (window.getSelection()?.isCollapsed ?? true)) box.current?.focus();
  }

  function showDialog(open: boolean) {
    opened.current = open ? {} : null;
    setDialog(open);
    // The dialog gives the keyboard back to its button, unless a click there had not given it one, as in Safari.
    if (!open && document.activeElement === document.body) addButton.current?.focus();
  }

  function closeRemote() {
    setRemoteDialog(false);
    if (document.activeElement === document.body) remoteButton.current?.focus(); // as in showDialog
  }

  /** Null, or why it was refused. The dialog shows that, or the header once it is closed. */
  async function add(request: AddRequest): Promise<ApiError | null> {
    const from = opened.current;
    try {
      await addModel(request);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (opened.current !== from) setNote({ text: error.message, failed: true, passing: passing(error) });
      if (passing(error)) refresh();
      return error;
    }
    setNote(null);
    refresh();
    return null;
  }

  function dismissAdded() {
    addButton.current?.focus(); // the pressed button goes away
    attempt(async () => { await dismissAdding(); refresh(); });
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

  /** While one is being made, whoever asks gets that same one. */
  function makeChat(): Promise<OpenChat> {
    making.current ??= createChat().finally(() => { making.current = null; });
    return making.current;
  }

  /** The start screen becomes the new chat. */
  function openMade(chat: OpenChat) {
    unsent.move(null, chat.id);
    place.adopt(chat);
    reloadChats();
  }

  function startNew() {
    toFocus.current = box;
    if (openId === null) goToChat();
    else place.leave();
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
    <div key="chats" className="app-chats">
      <ChatList chats={chats} current={openId} onOpen={show} onNew={startNew} onDelete={remove}
        onRename={(id, title) => attempt(async () => { await updateChat(id, { title }); await reloadChats(); })} />
      {!outside && (
        <div className="remote-open">
          <button type="button" className="button" ref={remoteButton} aria-haspopup="dialog" onClick={() => setRemoteDialog(true)}>
            Phone and laptop
          </button>
        </div>
      )}
      <LookSetting />
    </div>
  );
  return (
    <div className="app">
      {!narrow && list}
      <div key="chat" className="app-middle">
        <header className="app-header">
          {problems.map((text) => <p key={text} className="problem" role="alert">{text}</p>)}
          {note && !(note.passing === "lost" && offline) && ( // the status says it already
            <div className="problem app-note">
              <p role={note.failed ? "alert" : "status"}>{note.text}</p>
              <button type="button" className="button" onClick={() => setNote(null)}>Dismiss</button>
            </div>
          )}
        </header>
        <main className="app-main" ref={main} tabIndex={-1}>
          <Conversation key={view} chatId={openId} made={made} title={chats?.find((chat) => chat.id === openId)?.title}
            status={known} offline={offline} model={selected} think={think} places={{ words, actions, howMade }} main={main}
            frame={frame} box={box} unsent={unsent}
            onThink={setThink} onModel={setSelected} onMake={makeChat} onMade={openMade} onChanged={changed} onGone={gone} />
          <div className="ask" ref={frame}>
            {status?.adding && (
              <AddingNotice adding={status.adding} onDismiss={dismissAdded}
                onCancel={() => attempt(async () => { await cancelAdding(); refresh(); })} />
            )}
            <div className="ask-box" onClick={clickBox}>
              <div className="ask-words" ref={setWords} />
              <div className="ask-controls">
                <ModelPicker status={known} offline={offline} selected={selected} addButton={addButton} onPick={pick}
                  onAdd={outside ? null : () => showDialog(true)} />
                <div className="ask-actions" ref={setActions} />
              </div>
            </div>
            <ModelState status={status} offline={offline} selected={selected} />
          </div>
        </main>
      </div>
      <div key="side" className="app-side">
        <ModelPanel model={known?.models.find(({ id }) => id === selected)} status={status}
          onFree={() => attempt(async () => { await freeModel(); refresh(); })} />
        <div ref={setHowMade} />
      </div>
      {narrow && list}
      {dialog && <AddModel status={known} onAdd={add} onClosed={() => showDialog(false)} />}
      {remoteDialog && <RemoteDialog onClosed={closeRemote} />}
    </div>
  );
}
