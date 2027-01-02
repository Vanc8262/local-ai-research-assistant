import { type RefObject, useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { AnswerActions } from "./AnswerActions";
import { SideBySide } from "./Compare";
import { ChatKind } from "./ChatKind";
import { Composer, type Places } from "./Composer";
import { FilePicker } from "./FilePicker";
import { labelOf } from "./format";
import { type Answerer, findModel, isByGoogle, isGoogle, nameOf, thePC, usable } from "./google";
import { PublicMark } from "./GoPublic";
import { HowMade } from "./HowMade";
import { HeldBackLink } from "./MayLeave";
import { NotesDraft } from "./NotesDraft";
import { isOutside } from "./outside";
import { ProjectStart } from "./ProjectStart";
import { Question } from "./Question";
import { Reply } from "./Reply";
import { SaveNote } from "./SaveNote";
import { endNote, isRestarting, isRunning, jobText, picksGone, stateText } from "./states";
import { sameScope } from "./scope";
import { Steps } from "./Steps";
import { branchTo, siblings } from "./tree";
import type { Message, OpenChat, Privacy, Project, Scope, Status } from "./types";
import { type Say, useChat } from "./useChat";
import { useFollowEnd } from "./useFollowEnd";
import { placeOf, startOf, type Unsent } from "./useUnsent";

const ALL: Scope = { use: "all" };
const NONE: Scope = { use: "none" };
const PICK_ON_PC = "Pick a model on your PC for this chat.";
const ON_THE_PC = "Pick a model on your PC for this."; // what only such a model does

type Props = {
  chatId: string | null;
  made: OpenChat | null; // the chat that the start screen has just become
  title: string | undefined;
  startIn: string | null; // the project whose start screen this is
  projects: Project[] | null;
  status: Status | null; // the last one known, also while the app cannot be reached
  offline: boolean;
  privacy: Privacy | null; // of this chat or the one that the start screen makes, as the lists have it; null until they have arrived
  model: string | null; // the one picked for the next question
  think: boolean;
  places: Places & { above: HTMLElement | null; howMade: HTMLElement | null }; // in the page around it
  main: RefObject<HTMLElement | null>;
  frame: RefObject<HTMLDivElement | null>; // of the message box
  box: RefObject<HTMLTextAreaElement | null>;
  unsent: Unsent;
  onThink: (on: boolean) => void;
  onKind: (kind: Privacy) => void; // of the chat that the start screen makes
  onAnswering: (model: string | null) => void; // which one writes here now
  onModel: (id: string) => void; // an answer has started here on this model, picked or not
  onChanged: () => void;
  onMake: () => Promise<OpenChat>;
  onMade: (chat: OpenChat) => void;
  onGone: (message: string) => void;
  onProjectGone: (id: string, message: string) => void;
  wanted: string | null; // a message of this chat to go to
  onWanted: (found: boolean) => void; // it is on its way there, or is not in the chat any more
  onOpenMessage: (chatId: string, messageId: string) => void;
  onOpenChat: (chatId: string) => void;
};

/** The open chat: its title, the shown branch, what it puts in the message box, and how the last answer was made. */
export function Conversation({ chatId, title, startIn, projects, status, offline, privacy, model, think, places, main, frame, box,
  unsent, onThink, onKind, onAnswering, onModel, onProjectGone, wanted, onWanted, onOpenMessage, onOpenChat,
  ...outside }: Props) {
  const open = useChat(chatId, {
    status, offline, tried: unsent.tried, ...outside,
    onArrived: (place, text) => {
      unsent.drop(place, text);
      showBranch();
    },
    onGone: (message) => {
      for (const { id, content } of messages) { // edits under way go where the text in the box goes
        const edited = placeOf(chatId!, id);
        if (unsent.of(edited) !== content) unsent.move(edited, chatId);
      }
      outside.onGone(message);
    },
  });
  const { chat, messages, answering, estimate, read, ended } = open;
  const busy = answering !== null;
  const [compared, setCompared] = useState<string[] | null>(null);
  const log = useRef<HTMLDivElement>(null);
  const toFocus = useRef<string | null>(null); // the answer that takes the keyboard's place, because the pressed button goes
  useEffect(() => {
    const answer = toFocus.current && document.getElementById(`answer-${toFocus.current}`);
    if (!answer) return;
    toFocus.current = null;
    answer.focus({ preventScroll: true });
  });
  const [target, setTarget] = useState<string | null>(null); // the message to bring into view, once it is on the page
  useEffect(() => {
    const found = target && document.getElementById(`answer-${target}`);
    if (!found) return;
    setTarget(null);
    found.scrollIntoView?.({ block: "start" });
    found.focus({ preventScroll: true });
  });

  const writer = answering?.model ?? null;
  useEffect(() => {
    onAnswering(writer);
    return () => onAnswering(null);
  }, [writer]);

  const kind = chat?.privacy ?? privacy; // the chat itself knows it best
  const isPublic = kind === "public" && privacy === "public"; // while the two differ nothing goes out
  const models: Answerer[] = [...status?.models ?? [], ...(isPublic ? status?.cloud.filter(({ ready }) => ready) ?? [] : [])];
  const picked = usable(status, model, isPublic);
  const job = jobText(status);
  const kindPlace = `kind of ${chatId ?? startOf(startIn)}`; // kept outside, so another screen does not free the choice
  const changing = (["private", "public"] as const).find((next) => unsent.isSending(`${kindPlace} ${next}`));
  const blocked = changing ? `Making this chat ${changing}.` : job !== null ? `${job}.` : !picked ? model !== null ? PICK_ON_PC : (status && models.length === 0 ? isOutside() ? "Add a model on your desktop first." : "Add a model first." : "Choose a model first.")
    : isRestarting(status?.adding) ? `Wait until ${status!.adding!.label} is in the list.` : null;
  const label = (id: string | null) => labelOf(id, status);
  const byGoogle = (message: Message) => isByGoogle(message, status);
  const wentOut = messages.some((message) => message.sent_out > 0 || (isRunning(message) && byGoogle(message)));
  const mayGoOut = messages.some((message) => isRunning(message) && byGoogle(message) === null);
  const notThere = chatId !== null && !chat; // what was sent of it is not known yet
  const start = startOf(startIn);
  const projectId = chatId === null ? startIn : chat?.project_id ?? null;
  const project = projects?.find(({ id }) => id === projectId);
  const [pick, setPick] = useState<{ project: string | null; scope: Scope }>({ project: projectId, scope: ALL });
  const scope = pick.project === projectId ? pick.scope : ALL; // a pick is of one project
  const setScope = (next: Scope) => setPick({ project: projectId, scope: next });
  useEffect(() => { // not when an older answer with another pick was tried again
    const used = ended && picksGone(ended) ? ended.settings.scope as Scope : null;
    if (used) setPick((old) => (sameScope(old.scope, used) ? { ...old, scope: ALL } : old));
  }, [ended]);
  const pair = compared?.map((id) => messages.find((message) => message.id === id)).filter((found) => found !== undefined);
  const comparing = pair?.length === 2 ? pair : null;
  // Two answers side by side are read from their start, and so is a project's start screen.
  const { follow, rest } = useFollowEnd(log, frame, comparing !== null || (chatId === null && startIn !== null));
  const branch = branchTo(messages, comparing ? comparing[0].parent_id : chat?.active_leaf ?? null);
  const last = branch[branch.length - 1];
  const answered = [...branch, ...(comparing ?? [])]
    .some((message) => message.role === "assistant" && !isRunning(message) && message.content.trim() !== "");
  // A draft also waits for what runs without being in the way of typing.
  const noDraft = job === null && model !== null && (!picked || isGoogle(picked)) ? ON_THE_PC : blocked ?? (busy || status?.running ? "Wait until the answer has ended."
    : status?.loading ? "Wait until the model has loaded." : null);
  /** All up to this message may leave the PC. */
  const mayGo = (id: string | null) => isPublic && branchTo(messages, id).every(({ mark }) => mark === "cloud");
  const othersFor = (message: Message) => models.filter((other) => other.id !== message.model
    && (!isGoogle(other) || mayGo(message.parent_id)));
  /** What the button says that asks the answer's own model again, or null when that cannot be done here. */
  const retryLabel = (message: Message) => {
    if (byGoogle(message) === null) return null;
    if (!byGoogle(message)) return "Retry";
    const own = models.find(({ id }) => id === message.model);
    return own && mayGo(message.parent_id) ? `Retry on ${nameOf(own)}` : null;
  };
  /** In a public project: who answers a question that follows this message and where, or why it cannot be asked there.
      An edit asks with what is before it, a new question with the whole chat. */
  function goesTo(parentId: string | null, edit = false): { where: string | null; staysHere: string | null } {
    if (!picked || project?.privacy !== "public") return { where: null, staysHere: null };
    if (!isGoogle(picked)) {
      return { where: kind === "public" || wentOut || mayGoOut ? `It answers on ${thePC()}.` : `This chat stays on ${thePC()}.`, staysHere: null };
    }
    if (mayGo(parentId)) return { where: parentId === null ? "Your question goes to Google." : `Your question and ${edit ? "the chat before it" : "this chat"} go to Google.`, staysHere: null };
    return { where: null,
      staysHere: `${edit ? "The chat before this question" : "This chat"} holds messages that stay on ${thePC()}. Start a new public chat to ask ${picked.label}.` };
  }
  // What may go of a running answer is known once it has ended, and nothing is sent before that.
  const { where, staysHere } = goesTo((last && isRunning(last) ? last.parent_id : last?.id) ?? null);
  const toGoogle = picked !== undefined && isGoogle(picked);
  const said = staysHere ?? (where ? `Ask ${picked!.label}. ${where}` : !picked && model !== null ? PICK_ON_PC : "");
  const heldBackLink = !isOutside() && project?.privacy === "public"
    && <HeldBackLink projectId={project.id} revision={offline ? undefined : status?.revision} onChanged={outside.onChanged} />;
  const explained = comparing ?? branch.filter((message) => message.role === "assistant").slice(-1);

  useEffect(() => {
    if (wanted === null || !chat) return;
    const there = messages.some(({ id }) => id === wanted);
    onWanted(there);
    if (there) goTo(wanted);
  }, [wanted, chat]);

  /** Shows the branch that holds the message, and goes there. */
  async function goTo(id: string) {
    follow(false); // or the view would go on to the end
    if (!branchTo(messages, chat!.active_leaf).some((message) => message.id === id) && !await open.show(id)) return;
    setCompared(null);
    setTarget(id);
  }

  // The message's id alone is the key of the Copy button beside it.
  const saveOf = (message: Message) => projectId !== null && (
    <SaveNote key={`${message.id} save`} projectId={projectId} privacy={project?.privacy ?? "private"} isPublic={isPublic} message={message} unsent={unsent} />
  );

  /** Shows the end of the branch that has just changed. A comparison would hide it. */
  function showBranch() {
    setCompared(null);
    follow(true);
  }

  // Until the first question. A phone can only make a chat private that is there already.
  const asksKind = project?.privacy === "public" && kind !== null
    && (chatId === null || (chat?.messages.length === 0 && (kind === "public" || !isOutside())));

  async function changeKind(next: Privacy) {
    unsent.markSending(`${kindPlace} ${next}`, true);
    const done = await open.setPrivacy(next).finally(() => unsent.markSending(`${kindPlace} ${next}`, false));
    if (done !== null && isOutside()) box.current?.focus(); // the choice goes
  }

  async function ask(text: string, parentId: string | null, edited?: Message, say?: Say): Promise<Message | null> {
    if (!picked || blocked) return null;
    const reply = await open.send({ text, parentId, model: picked.id, think: think && picked.can_think,
      scope: projectId === null ? undefined : scope }, edited, say);
    if (reply) showBranch();
    return reply;
  }

  async function send(text: string) {
    unsent.markSending(kindPlace, true); // what the chat is was decided with Send
    const reply = await ask(text, last?.id ?? null).finally(() => unsent.markSending(kindPlace, false));
    if (reply) unsent.drop(reply.chat_id, text);
  }

  async function edit(message: Message, text: string, say: Say) {
    const reply = await ask(text, message.parent_id, message, say);
    if (!reply) return;
    unsent.drop(placeOf(message.chat_id, message.id), text);
    toFocus.current = reply.id; // the edit box is gone
  }

  /** With the Think setting and the files the answer had, so the two can be compared. Files that are gone would fail again. */
  async function answerAgain(message: Message, on?: Answerer, from = picksGone(message) ? ALL : undefined) {
    const reply = await open.retry(message, on?.id ?? message.model ?? "", message.thinking && (on?.can_think ?? true), from);
    const model = reply && findModel(status, reply.model);
    if (model && !isGoogle(model)) onModel(model.id); // what goes to Google is picked by hand
    return reply;
  }

  async function retry(message: Message, on?: Answerer, from?: Scope) {
    const reply = await answerAgain(message, on, from);
    if (!reply) return;
    showBranch();
    toFocus.current = reply.id;
  }

  const answerFrom = (message: Message, { id }: Answerer) => siblings(messages, message.id)
    .filter((other) => other !== message && other.model === id && (isRunning(other) || other.content.trim() !== "")).at(-1);

  async function compare(message: Message, other: Answerer) {
    const second = answerFrom(message, other) ?? await answerAgain(message, other);
    if (second) setCompared([message.id, second.id]);
  }

  async function retrySide(message: Message, from?: Scope) {
    const reply = await answerAgain(message, undefined, from);
    if (reply) setCompared(comparing!.map(({ id }) => (id === message.id ? reply.id : id)));
  }

  async function continueFrom(message: Message) {
    if (!await open.show(message.id)) return;
    setCompared(null);
    main.current?.focus({ preventScroll: true });
  }

  function place(message: Message) {
    const versions = siblings(messages, message.id);
    return { at: versions.indexOf(message), of: versions.length,
      onStep: async (to: number) => { if (await open.show(versions[to].id)) setCompared(null); } };
  }

  return (
    <>
      <div className="app-title">
        {chatId !== null && project && <p className="app-title-project muted">In {project.name}<PublicMark privacy={project.privacy} /></p>}
        <h1 className="app-title-text">
          {chatId !== null ? title ?? chat?.title ?? "Opening the chat"
            : startIn !== null ? project?.name ?? "Opening the project" : "Ask something, or pick a chat."}
          {chatId === null && <PublicMark privacy={project?.privacy} />}
        </h1>
        {kind === "public" ? <span className="private is-public"><Globe /> Public chat</span>
          : kind === "private" && (wentOut
            ? <span className="private is-public"><Lock /> Private now. Earlier parts went to Google</span>
            : <span className="private"><Lock /> {mayGoOut || notThere ? "Private" : `Private, stays on ${thePC()}`}</span>)}
      </div>
      <div className="log" ref={log}>
        <div className="log-inside">
          {chatId === null && startIn !== null && (
            <ProjectStart id={startIn} status={status} offline={offline} model={picked?.id ?? null} reason={noDraft}
              asking={unsent.asking} onChanged={outside.onChanged} onGone={(message) => onProjectGone(startIn, message)}
              onOpenMessage={onOpenMessage} onOpenChat={onOpenChat} />
          )}
          {!chat && !offline && open.loadProblem && (
            <div className="confirm load-problem">
              <p role="alert">{open.loadProblem}</p>
              <div className="actions"><button type="button" className="button" onClick={open.reload}>Try again</button></div>
            </div>
          )}
          {chat?.messages.length === 0 && <p className="muted">No messages yet.</p>}
          {branch.map((message) => {
            const { where, staysHere } = goesTo(message.parent_id, true);
            return message.role === "user" ? (
              // The key is the place in the tree, so moving to another version keeps the keyboard's place.
              <Question key={`${message.parent_id} question`} id={message.id} save={saveOf(message)} text={message.content} busy={busy} {...place(message)}
                blocked={blocked ?? staysHere} where={where && `Ask ${picked!.label}. ${where}`} toGoogle={toGoogle} draft={unsent.of(placeOf(message.chat_id, message.id))}
                onDraft={(text) => unsent.write(placeOf(message.chat_id, message.id), text)}
                onCancel={() => unsent.drop(placeOf(message.chat_id, message.id))}
                onEdit={(text, say) => edit(message, text, say)} />
            ) : (
              <Reply key={`${message.parent_id} answer`} message={message} label={label(message.model)} estimate={estimate} read={read}
                busy={busy} byGoogle={byGoogle(message) === true} heldBackLink={heldBackLink} onWithoutFiles={retryLabel(message) ? () => retry(message, undefined, NONE) : undefined}>
                {isRunning(message) ? <Steps kind="Answer" {...place(message)} /> : (
                  <AnswerActions message={message} save={saveOf(message)} others={othersFor(message)} retryLabel={retryLabel(message)} busy={busy}
                    {...place(message)} hasAnswerFrom={(other) => answerFrom(message, other) !== undefined}
                    onRetry={(other) => retry(message, other)} onCompare={(other) => compare(message, other)} />
                )}
              </Reply>
            );
          })}
          {comparing && (
            <SideBySide answers={comparing} labelOf={label} byGoogle={(message) => byGoogle(message) === true} retryLabel={retryLabel} estimate={estimate} read={read} busy={busy} below={frame} heldBackLink={heldBackLink} saveOf={saveOf}
              onContinue={continueFrom} onRetry={(message) => retrySide(message)} onWithoutFiles={(message) => retrySide(message, NONE)} />
          )}
          {chat && chat.project_id !== null && (
            <NotesDraft key={chat.id} chatId={chat.id} privacy={project?.privacy ?? "private"} status={status} offline={offline} answered={answered}
              model={picked?.id ?? null} reason={noDraft} unsent={unsent} onChanged={outside.onChanged}
              onOpenMessage={onOpenMessage} onRest={rest} />
          )}
          <p className="for-screen-readers" role="status">
            {answering ? stateText(answering, label(answering.model), estimate, byGoogle(answering) === true) : ended && (endNote(ended) ?? "The answer is ready")}
          </p>
        </div>
      </div>
      <p className="for-screen-readers" id="where-it-goes" aria-live="polite">{said}</p>
      {(chat || chatId === null) && (
        <Composer {...places} box={box} draft={unsent.of(chatId ?? start) ?? ""} label={picked?.label ?? null} where={where} toGoogle={where !== null && toGoogle} blocked={blocked}
          think={picked?.can_think ? think : null}
          files={projectId !== null && (
            <FilePicker key={projectId} projectId={projectId} revision={offline ? undefined : status?.revision} scope={scope} onScope={setScope} />
          )} answering={busy} problem={open.problem}
          waitingFor={comparing && !busy ? "Pick which answer to continue from." : staysHere}
          focusFirst={chat?.messages.length === 0} onThink={onThink} onSend={send} onStop={open.stop}
          onDraft={(text) => { unsent.write(chatId ?? start, text); open.forgetProblem(); }} />
      )}
      {places.above && asksKind && createPortal(<ChatKind kind={kind} locked={changing !== undefined || unsent.isSending(kindPlace)} onKind={chatId === null ? onKind : changeKind} />, places.above)}
      {places.howMade && createPortal(
        <aside className="app-side-part" aria-labelledby="how-made">
          <h2 id="how-made" className="app-side-heading">
            {comparing ? "How these answers were made" : "How this answer was made"}
          </h2>
          {explained.map((message) => <HowMade key={message.id} message={message} label={label(message.model)} byGoogle={byGoogle(message)} />)}
          {explained.length === 0 && <p className="muted">Nothing to show yet.</p>}
        </aside>, places.howMade)}
    </>
  );
}

const Globe = () => (
  <svg aria-hidden="true" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4">
    <circle cx="8" cy="8" r="6.2" /><path d="M1.8 8h12.4M8 1.8c-4 3.9-4 8.5 0 12.4c4-3.9 4-8.5 0-12.4" />
  </svg>
);

const Lock = () => (
  <svg aria-hidden="true" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6">
    <rect x="3" y="7" width="10" height="7" rx="1.5" /><path d="M5 7V5a3 3 0 0 1 6 0v2" />
  </svg>
);
