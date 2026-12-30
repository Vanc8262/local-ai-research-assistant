import { type RefObject, useRef, useState } from "react";
import { AnswerActions } from "./AnswerActions";
import { SideBySide } from "./Compare";
import { Composer } from "./Composer";
import { labelOf } from "./format";
import { HowMade } from "./HowMade";
import { Question } from "./Question";
import { Reply } from "./Reply";
import { endNote, isRunning, stateText } from "./states";
import { Steps } from "./Steps";
import { branchTo, siblings } from "./tree";
import type { Message, Model, Status } from "./types";
import { useChat } from "./useChat";
import { useFollowEnd } from "./useFollowEnd";

type Props = {
  chatId: string | null;
  title: string | undefined;
  status: Status | null; // the last one known, also while the app cannot be reached
  offline: boolean;
  model: string | null; // the one picked for the next question
  think: boolean;
  main: RefObject<HTMLElement | null>;
  onThink: (on: boolean) => void;
  onNew: () => void;
  onChanged: () => void;
  onOpen: (id: string) => void;
  onGone: (message: string) => void;
};

/** The open chat: the shown branch, the box under it, and how the last answer was made. */
export function Conversation({ chatId, title, status, offline, model, think, main, onThink, onNew, ...outside }: Props) {
  const open = useChat(chatId, { running: status?.running, offline, ...outside });
  const { chat, messages, answering, estimate, ended } = open;
  const [compared, setCompared] = useState<string[] | null>(null);
  const log = useRef<HTMLDivElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const follow = useFollowEnd(log, box);

  const models = status?.models ?? [];
  const picked = models.find(({ id }) => id === model);
  const label = (id: string | null) => labelOf(id, status);
  const pair = compared?.map((id) => messages.find((message) => message.id === id)).filter((found) => found !== undefined);
  const comparing = pair?.length === 2 ? pair : null;
  const branch = branchTo(messages, comparing ? comparing[0].parent_id : chat?.active_leaf ?? null);
  const last = branch[branch.length - 1];
  const explained = comparing ?? branch.filter((message) => message.role === "assistant").slice(-1);
  const running = messages.find(isRunning);

  async function ask(text: string, parentId: string | null): Promise<boolean> {
    if (!picked) return false;
    follow(true);
    return open.send({ text, parentId, model: picked.id, think: think && picked.can_think });
  }

  /** With the Think setting the answer had, so the two can be compared. */
  function retry(message: Message, on: Model | undefined, onReply?: (reply: Message) => void) {
    follow(onReply === undefined); // two answers side by side are read from their start
    const canThink = on ? on.can_think : true;
    open.retry(message, on?.id ?? message.model ?? "", message.thinking && canThink, onReply);
  }

  const answerFrom = (message: Message, { id }: Model) => siblings(messages, message.id)
    .filter((other) => other !== message && other.model === id && (isRunning(other) || other.content.trim() !== "")).at(-1);

  function compare(message: Message, other: Model) {
    const found = answerFrom(message, other);
    if (found) {
      follow(false);
      setCompared([message.id, found.id]);
    } else retry(message, other, (reply) => setCompared([message.id, reply.id]));
  }

  async function continueFrom(message: Message) {
    if (!await open.show(message.id)) return;
    setCompared(null);
    main.current?.focus({ preventScroll: true });
  }

  function place(message: Message) {
    const versions = siblings(messages, message.id);
    return { at: versions.indexOf(message), of: versions.length,
      onStep: (to: number) => { open.show(versions[to].id); } };
  }

  return (
    <>
      <main className="app-main" ref={main} tabIndex={-1}>
        <h1 className="app-title">
          {chatId === null ? "Pick a chat, or start a new one." : title ?? chat?.title ?? "Opening the chat"}
        </h1>
        <div className="log" ref={log}>
          <div className="log-inside">
            {chatId === null && <button type="button" className="button log-new" onClick={onNew}>New chat</button>}
            {!chat && !offline && open.loadProblem && (
              <div className="confirm">
                <p role="alert">{open.loadProblem}</p>
                <div className="actions"><button type="button" className="button" onClick={open.reload}>Try again</button></div>
              </div>
            )}
            {chat?.messages.length === 0 && <p className="muted">No messages yet.</p>}
            {branch.map((message) => (message.role === "user" ? (
              // The key is the place in the tree, so moving to another version keeps the keyboard's place.
              <Question key={`${message.parent_id} question`} text={message.content} busy={answering} {...place(message)}
                onEdit={(text) => ask(text, message.parent_id)} />
            ) : (
              <Reply key={`${message.parent_id} answer`} message={message} label={label(message.model)} estimate={estimate}>
                {isRunning(message) ? <Steps kind="Answer" {...place(message)} /> : (
                  <AnswerActions message={message} others={models.filter(({ id }) => id !== message.model)} busy={answering}
                    {...place(message)} hasAnswerFrom={(other) => answerFrom(message, other) !== undefined}
                    onRetry={(other) => retry(message, other)} onCompare={(other) => compare(message, other)} />
                )}
              </Reply>
            )))}
            {comparing && (
              <SideBySide answers={comparing} labelOf={label} estimate={estimate} busy={answering} onContinue={continueFrom}
                onRetry={(message) => retry(message, undefined, (reply) => setCompared(
                  comparing.map(({ id }) => (id === message.id ? reply.id : id))))} />
            )}
            <p className="for-screen-readers" role="status">
              {running ? stateText(running, label(running.model), estimate) : ended && (endNote(ended) ?? "The answer is ready")}
            </p>
          </div>
        </div>
        {(chat || chatId === null) && (
          <Composer frame={box} label={picked?.label ?? null} think={picked?.can_think ? think : null} answering={answering}
            waitingFor={comparing && !answering ? "Pick which answer to continue from." : null} problem={open.problem}
            focusFirst={chat?.messages.length === 0} onThink={onThink} onSend={(text) => ask(text, last?.id ?? null)}
            onStop={open.stop} onTyping={open.forgetProblem} />
        )}
      </main>
      <aside className="app-side" aria-labelledby="how-made">
        <h2 id="how-made" className="app-side-heading">
          {comparing ? "How these answers were made" : "How this answer was made"}
        </h2>
        {explained.map((message) => <HowMade key={message.id} message={message} label={label(message.model)} />)}
        {explained.length === 0 && <p className="muted">Nothing to show yet.</p>}
      </aside>
    </>
  );
}
