import { type MouseEvent, useCallback, useEffect, useRef, useState } from "react";
import { AddingNotice } from "./AddingNotice";
import { AddModel } from "./AddModel";
import { addModel, type AddRequest, ApiError, cancelAdding, changeProject, createChat, createProject, deleteChat, deleteProject,
  dismissAdding, freeModel, loadModel, makeChatPrivate, type ProjectBody, updateChat } from "./api";
import { ChatList, optionsOf } from "./ChatList";
import { Conversation } from "./Conversation";
import { useKeyboardRoom } from "./keyboardRoom";
import { LookSetting } from "./LookSetting";
import { ModelPanel } from "./ModelPanel";
import { ModelPicker } from "./ModelPicker";
import { ModelState } from "./ModelState";
import { findModel, isGoogle, usable } from "./google";
import { isOutside } from "./outside";
import { PairGate } from "./PairGate";
import { ProjectDialog } from "./ProjectDialog";
import { Projects } from "./Projects";
import { ReadChat } from "./ReadChat";
import { RemoteDialog } from "./Remote";
import { atWork, isAdding, isIdle, type Passing, passing } from "./states";
import type { OpenChat, Privacy, Status } from "./types";
import { useChatList } from "./useChatList";
import { useNarrow } from "./useNarrow";
import { useOpenChat } from "./useOpenChat";
import { useProjects } from "./useProjects";
import { useStatus } from "./useStatus";
import { startOf, useUnsent } from "./useUnsent";

type Editing = { id: string | null }; // of a project; null for a new one
type Note = { text: string; failed: boolean; passing?: Passing | null };

/** The page: the chat, which a phone or laptop gets once it is paired. */
export function App() {
  useKeyboardRoom();
  return isOutside() ? <PairGate><ChatPage /></PairGate> : <ChatPage />;
}

function ChatPage() {
  const outside = isOutside(); // adding models and letting devices in are for the desktop
  const { status, problem, refresh } = useStatus();
  const { list: chats, problem: listProblem, reload: reloadChats } = useChatList(status);
  const { list: projects, problem: projectsProblem, reload: reloadProjects } = useProjects(status);
  const [wanted, setWanted] = useState<{ chatId: string; messageId: string } | null>(null); // to go to, once it is open
  const [known, setKnown] = useState<Status | null>(null);
  const [note, setNote] = useState<Note | null>(null); // about the last thing done here
  const [selected, setSelected] = useState<string | null>(null); // the model for the next question
  const [think, setThink] = useState(false);
  const [answering, setAnswering] = useState<string | null>(null); // the model that writes in the open chat
  const [privateNext, setPrivateNext] = useState<string[]>([]); // public projects whose next chat was chosen to be private
  const { id: openId, view, made, ...place } = useOpenChat();
  const unsent = useUnsent();
  const [dialog, setDialog] = useState(false);
  const opened = useRef<object | null>(null); // that opening of it, for an add that waited
  const [remoteDialog, setRemoteDialog] = useState(false);
  const remoteButton = useRef<HTMLButtonElement>(null);
  const addButton = useRef<HTMLButtonElement>(null);
  const [editing, setEditing] = useState<Editing | null>(null); // the project's dialog
  const [reading, setReading] = useState<string | null>(null); // the private chat that Gemini may get to read
  const edited = useRef<Editing | null>(null); // the same, for a save that waited
  const newProject = useRef<string | null>(null); // its start screen comes once the dialog is closed
  const removing = useRef<string | null>(null); // the chat or project that is being deleted here
  const moved = useRef<string | null>(null); // the chat whose row comes back in another list
  const making = useRef<{ project: string | null; isPublic: boolean; chat: Promise<OpenChat> } | null>(null);
  const main = useRef<HTMLElement>(null);
  const frame = useRef<HTMLDivElement>(null);
  const box = useRef<HTMLTextAreaElement>(null);
  const [words, setWords] = useState<HTMLElement | null>(null); // where the open chat puts its parts, see Composer
  const [above, setAbove] = useState<HTMLElement | null>(null);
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
    const wanted = findModel(status, selected); // one of Google's needs no graphics card, so it stays
    if (started && !(wanted && isGoogle(wanted))) setSelected(started.id);
    else if (!wanted) setSelected(atWork(status.models)?.id ?? null);
  }

  // A chat is public only when the app said so, and its project too.
  const openRow = openId === null ? null : chats?.find(({ id }) => id === openId) ?? (made?.id === openId ? made : undefined);
  const projectId = openId === null ? place.project : openRow?.project_id ?? null;
  const inPublicProject = projects?.find(({ id }) => id === projectId)?.privacy === "public";
  const privacy: Privacy | null = openRow === undefined || (projectId !== null && projects === null) ? null
    : inPublicProject && (openRow ? openRow.privacy === "public" : !privateNext.includes(projectId!)) ? "public" : "private";
  const isPublic = privacy === "public";

  function chooseKind(kind: Privacy) {
    setPrivateNext((old) => [...old.filter((id) => id !== projectId), ...(kind === "private" ? [projectId!] : [])]);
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

  function showProject(id: string, focus: typeof main | typeof box = main) {
    toFocus.current = focus;
    if (id === place.project) goToChat();
    else place.openProject(id);
  }

  /** In the project whose start screen is open. While one is being made there, whoever asks gets that same one. */
  function makeChat(): Promise<OpenChat> {
    const { project } = place;
    if (making.current?.project !== project || making.current.isPublic !== isPublic) {
      const mine = { project, isPublic, chat: (isPublic ? createChat(project, true) : createChat(project)).finally(() => { if (making.current === mine) making.current = null; }) };
      making.current = mine;
    }
    return making.current!.chat;
  }

  /** The start screen becomes the new chat. */
  function openMade(chat: OpenChat) {
    unsent.move(startOf(chat.project_id), chat.id);
    setPrivateNext((old) => old.filter((id) => id !== chat.project_id));
    place.adopt(chat);
    reloadChats();
  }

  const noMessage = () => setNote({ text: "That message is no longer there.", failed: true });

  function openMessage(chatId: string, messageId: string) {
    setNote(null);
    setWanted({ chatId, messageId });
    show(chatId);
  }
  useEffect(() => { // something else was opened before it arrived
    if (wanted && wanted.chatId !== openId) setWanted(null);
  }, [openId]);

  function startNew() {
    toFocus.current = box;
    if (openId === null && place.project === null) goToChat();
    else place.leave();
  }

  /** Deletes a chat or a project, and then does the rest here. */
  function remove(id: string, ask: (id: string) => Promise<{ message: string } | null>, after: () => void) {
    attempt(async () => {
      removing.current = id;
      let answer: { message: string } | null;
      try {
        answer = await ask(id);
      } finally {
        removing.current = null;
      }
      after();
      if (answer?.message) setNote({ text: answer.message, failed: false });
      await Promise.all([reloadChats(), reloadProjects()]);
    });
  }

  const removeChat = (id: string) => remove(id, deleteChat, () => {
    unsent.forgetChat(id);
    if (id === openId) place.open(null);
    refresh(); // what its project was left at is another question now
  });

  const removeProject = (id: string) => remove(id, deleteProject, () => {
    closeProject(id);
    refresh(); // an open chat of it has no project now
  });

  /** It is not there any more. What was typed on its start screen goes to the one outside projects. */
  function closeProject(id: string) {
    unsent.move(startOf(id), null);
    place.closeProject(id);
  }

  function projectGone(id: string, message: string) {
    if (id === removing.current) return; // removeProject() does the rest
    if (document.activeElement === box.current) toFocus.current = box;
    closeProject(id);
    setNote({ text: message, failed: true });
    reloadProjects();
  }

  function moveChat(id: string, project_id: string | null) {
    attempt(async () => {
      await updateChat(id, { project_id });
      moved.current = id;
      changed();
    });
  }
  useEffect(() => {
    if (moved.current && document.activeElement === document.body) document.getElementById(optionsOf(moved.current))?.focus();
    moved.current = null;
  }, [chats]);

  function edit(what: Editing | null) {
    edited.current = what;
    setEditing(what);
  }

  function editClosed() {
    edit(null);
    if (newProject.current) showProject(newProject.current, box);
    newProject.current = null;
  }

  /** Null, or why it was refused, as in add(). */
  async function saveProject({ privacy, ...body }: ProjectBody & { privacy?: Privacy }): Promise<ApiError | null> {
    const from = edited.current!;
    let saved: { id: string };
    try {
      saved = await (from.id === null ? createProject(body) : changeProject(from.id, { ...body, privacy: privacy! }));
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (edited.current !== from) setNote({ text: error.message, failed: true, passing: passing(error) });
      if (passing(error)) refresh();
      return error;
    }
    if (from.id === null && edited.current === from) newProject.current = saved.id;
    changed();
    return null;
  }

  function changed() {
    setNote(null);
    refresh();
    reloadChats();
    reloadProjects();
  }

  /** The open chat is not there any more. What was typed in it goes to the start screen. */
  function gone(message: string) {
    if (openId === removing.current) return; // remove() does the rest
    if (document.activeElement === box.current) toFocus.current = box;
    unsent.move(openId, null);
    if (openId) unsent.forgetChat(openId);
    place.open(null);
    if (wanted?.chatId === openId) noMessage();
    else setNote({ text: message, failed: true });
    reloadChats();
  }

  // The status call already says it when the app cannot be reached, which is why the others failed too.
  const problems = problem ? [problem.message]
    : [...new Set([listProblem, projectsProblem, status?.last_error?.message])].filter((text) => text !== null && text !== undefined);

  const chatCalls = { onOpen: show, onMove: moveChat, onDelete: removeChat, onRename: (id: string, title: string) =>
    attempt(async () => { await updateChat(id, { title }); await reloadChats(); }),
    onLetRead: outside ? null : setReading, onKeep: (id: string) => attempt(async () => { await makeChatPrivate(id); changed(); }) };
  const list = (
    <div key="chats" className="app-chats">
      <div className="chat-lists">
        <Projects projects={projects} chats={chats} current={openId} currentProject={place.project} canChange={!outside}
          onOpenProject={(id) => showProject(id)} onNewProject={() => edit({ id: null })} onEditProject={(id) => edit({ id })}
          onDeleteProject={removeProject} {...chatCalls} />
        <ChatList chats={chats} projects={projects} projectsFailed={projectsProblem !== null} current={openId} onNew={startNew}
          {...chatCalls} />
      </div>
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
            startIn={place.project} projects={projects} status={known} offline={offline} privacy={privacy} model={selected} think={think}
            places={{ above, words, actions, howMade }} main={main} frame={frame} box={box} unsent={unsent}
            onThink={setThink} onKind={chooseKind} onAnswering={setAnswering} onModel={setSelected} onMake={makeChat} onMade={openMade} onChanged={changed} onGone={gone}
            onProjectGone={projectGone} onOpenMessage={openMessage} onOpenChat={show}
            wanted={wanted?.chatId === openId ? wanted.messageId : null}
            onWanted={(found) => { setWanted(null); if (!found) noMessage(); }} />
          <div className="ask" ref={frame}>
            {status?.adding && (
              <AddingNotice adding={status.adding} onDismiss={dismissAdded}
                onCancel={() => attempt(async () => { await cancelAdding(); refresh(); })} />
            )}
            <div className="ask-above" ref={setAbove} />
            <div className="ask-box" onClick={clickBox}>
              <div className="ask-words" ref={setWords} />
              <div className="ask-controls">
                <ModelPicker status={known} offline={offline} selected={selected} inPublicProject={inPublicProject} isPublic={isPublic}
                  answering={answering} addButton={addButton} onPick={pick}
                  onAdd={outside ? null : () => showDialog(true)} />
                <div className="ask-actions" ref={setActions} />
              </div>
            </div>
            <ModelState status={status} offline={offline} selected={selected} isPublic={isPublic} answering={answering} />
          </div>
        </main>
      </div>
      <div key="side" className="app-side">
        <ModelPanel model={usable(known, selected, isPublic)} status={status}
          onFree={() => attempt(async () => { await freeModel(); refresh(); })} />
        <div ref={setHowMade} />
      </div>
      {narrow && list}
      {dialog && <AddModel status={known} onAdd={add} onClosed={() => showDialog(false)} />}
      {editing && <ProjectDialog id={editing.id} onSave={saveProject} onClosed={editClosed} />}
      {reading && <ReadChat id={reading} onChanged={changed} onClosed={() => setReading(null)} />}
      {remoteDialog && <RemoteDialog onClosed={closeRemote} />}
    </div>
  );
}
