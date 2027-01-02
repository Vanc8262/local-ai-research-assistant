import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, deleteEmptyChat, getChat, isConnection, makeChatPrivate, makeChatPublic, retryMessage, sendMessage, stopMessage, updateChat } from "./api";
import { endedIn, isAdding, isIdle, isRunning, type Passing, passing } from "./states";
import { newestLeaf } from "./tree";
import type { Message, OpenChat, Privacy, Scope, Status } from "./types";
import { useOldEnds, useReply } from "./useReply";
import { placeOf, type Tried } from "./useUnsent";

const MAX_TEXT = 400_000; // characters in one message, as in api.py
const DELETED = "This chat was deleted in another window.";
/** Something became private since this page heard of it. */
const PRIVATE_NOW = ["cloud_private", "private_project"];
const TOO_LONG = "This message is too long. Shorten it, or split it into parts.";

export type Question = { text: string; parentId: string | null; model: string; think: boolean; scope?: Scope };
export type Say = (problem: string | null) => void; // shows why something failed, where it was asked for

type Options = {
  made: OpenChat | null; // the chat that the start screen has just become
  status: Status | null; // the last one known
  offline: boolean;
  tried: Map<string, Tried>; // by place, see useUnsent
  onArrived: (place: string, text: string) => void; // a send that seemed to fail is in the chat after all
  onChanged: () => void; // the chat list and the status are out of date
  onMake: () => Promise<OpenChat>;
  onMade: (chat: OpenChat) => void; // it has its first question, or may have it: time to open it
  onGone: (message: string) => void;
};

/** One open chat and everything that can be done in it. With no chat, a question makes one first, and `chatId`
 * then changes to it. For any other chat the caller starts afresh. */
export function useChat(chatId: string | null, { made, status, offline, tried, ...calls }: Options) {
  const [chat, setChat] = useState<OpenChat | null>(null);
  if (made && !chat) setChat(made); // at once, so the box stays on the page
  const [problem, setProblem] = useState<string | null>(null); // of the last thing Van did here
  const [loadProblem, setLoadProblem] = useState<string | null>(null);
  const [ended, setEnded] = useState<Message | null>(null); // the last reply that ended while this was open
  const newest = useRef<OpenChat | null>(null); // the same as `chat`, for work that waited
  const version = useRef(0);
  const readAt = useRef<number | null | undefined>(null); // the revision the chat was last asked for at; null: ask again
  const readFailed = useRef(false);
  const mounted = useRef(true);
  const passes = useRef(new Map<Say, Passing>()); // where it says now something that will pass
  const outside = useRef(calls);
  useEffect(() => { outside.current = calls; });
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);
  useEffect(() => { newest.current ??= made; }, [made]);

  const change = useCallback((next: (chat: OpenChat) => OpenChat) => {
    if (!newest.current) return;
    version.current += 1;
    newest.current = next(newest.current);
    setChat(newest.current);
  }, []);

  const passed = useCallback((what: Passing) => {
    for (const [say, why] of passes.current) {
      if (why !== what) continue;
      say(null);
      passes.current.delete(say);
    }
  }, []);

  /** Requests whose answer got lost, but which the app did get. */
  const settle = useCallback(({ messages }: OpenChat) => {
    for (const [place, { ids, text }] of tried) {
      const asked = Object.values(ids);
      if (!messages.some(({ request_id }) => request_id !== null && asked.includes(request_id))) continue;
      tried.delete(place);
      passed("lost");
      if (text !== null) outside.current.onArrived(place, text);
    }
  }, [tried, passed]);

  /** Shows the chat as the app has it. */
  const take = useCallback((found: OpenChat) => {
    version.current += 1;
    const live = newest.current?.messages.filter(isRunning).at(-1)?.id;
    const end = found.messages.find((message) => message.id === live && !isRunning(message));
    if (end) setEnded(end); // its own stream had not said so yet
    newest.current = found;
    setChat(found);
    setLoadProblem(null);
    settle(found);
  }, [settle]);

  const reload = useCallback(async () => {
    if (chatId === null) return;
    const again = readFailed.current;
    readFailed.current = false;
    try {
      let found: OpenChat;
      let before: number;
      do { // an answer asked for before a change here would undo that change
        before = version.current;
        found = await getChat(chatId);
      } while (before !== version.current && mounted.current);
      if (mounted.current) take(found);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (!mounted.current) return;
      if (error.status === 404) return outside.current.onGone(newest.current ? DELETED : error.message);
      readFailed.current = true;
      setLoadProblem(error.message);
      if (isConnection(error) && !again) outside.current.onChanged(); // each new status tries again: no rapid loop
    }
  }, [chatId, take]);

  // Once the status fails too, the header says it for all of them, and after that it is over.
  const isOffline = useRef(offline);
  useEffect(() => {
    isOffline.current = offline;
    passed("lost");
  }, [offline, passed]);
  useEffect(() => { if (status && isIdle(status)) passed("busy"); }, [status, passed]);
  useEffect(() => { if (status && !isAdding(status.adding)) passed("adding"); }, [status, passed]);
  useEffect(() => { readAt.current = null; }, [offline, reload]);
  useEffect(() => { // another window may have changed this chat
    if (offline || (readAt.current === status?.revision && !readFailed.current)) return;
    readAt.current = status?.revision;
    reload();
  }, [offline, status, reload]);

  function finish(message: Message) {
    change((old) => ({ ...old, messages: old.messages.map((other) => (other.id === message.id ? message : other)) }));
    setEnded(message);
    calls.onChanged();
  }

  const unfinished = chat?.messages.filter(isRunning) ?? [];
  const answering = unfinished.at(-1) ?? null; // only the newest one can still be written
  useOldEnds(unfinished.slice(0, -1).map(({ id }) => id), finish);
  const live = useReply(answering?.id ?? null, { onEnd: finish, onLost: reload });

  /** Does one thing. Null if it failed, and then `say` gets why. The header can be out of view, or have nothing
   * to say because the app is reachable again. */
  async function attempt<T>(work: () => Promise<T>, say: Say = setProblem): Promise<T | null> {
    say(null);
    passes.current.delete(say);
    try {
      return await work();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (error.status === 404) await reload();
      const why = passing(error);
      if (why !== "lost" || !isOffline.current) { // else the header says it already
        say(error.message);
        if (why) passes.current.set(say, why);
      }
      if (why || PRIVATE_NOW.includes(error.code)) calls.onChanged();
      return null;
    }
  }

  /** Asks for a reply. The same request tried again keeps its id, so it can never make two. Null if the chat turns
   * out to hold the answer to an earlier try, which is then shown. */
  async function ask(place: string, request: unknown[], text: string | null,
    post: (id: string) => Promise<Message[]>): Promise<Message | null> {
    const what = JSON.stringify(request);
    const before = tried.get(place);
    const id = before?.ids[what] ?? crypto.randomUUID();
    const now: Tried = { text, ids: { ...(text !== null && before?.text === text ? before.ids : {}), [what]: id } };
    tried.set(place, now);
    let added: Message[];
    try {
      added = await post(id);
    } catch (error) {
      if (!(error instanceof ApiError) || error.code !== "moved_on") throw error;
      await reload();
      if (tried.get(place) !== now) return null; // settled: what came after is this very question
      throw error;
    }
    const reply = added[added.length - 1];
    if (tried.get(place) === now) tried.delete(place);
    setEnded(null);
    change((old) => ({
      ...old,
      messages: [...old.messages.filter((message) => !added.some(({ id }) => id === message.id)), ...added],
      active_leaf: reply.id,
    }));
    calls.onChanged();
    return reply;
  }

  /** The new answer, which is still empty. `edited` is the question that this one is another version of. */
  const send = ({ text, parentId, model, think, scope }: Question, edited?: Message, say?: Say) => attempt(async () => {
    if (text.length > MAX_TEXT && Array.from(text).length > MAX_TEXT) throw new ApiError("too_large", TOO_LONG, 0);
    const made = chatId === null ? newest.current ??= await outside.current.onMake() : null;
    const id = made?.id ?? chatId!;
    try {
      return await ask(edited ? placeOf(id, edited.id) : id, [parentId, model, think, text, scope], text, async (request_id) => {
        const { user, reply } = await sendMessage(id, { text, parent_id: parentId, model, think, request_id, follow: !edited, ...(scope && { scope }) });
        if (made) outside.current.onMade(made);
        return [user, reply];
      });
    } catch (error) {
      if (made && !await takenBack(id, error)) outside.current.onMade(made);
      throw error;
    }
  }, say);

  /** Deletes a chat that was made for a question which was then refused. False if it has to stay. */
  async function takenBack(id: string, error: unknown): Promise<boolean> {
    if (!(error instanceof ApiError) || isConnection(error)) return false; // the question may have arrived
    try {
      await deleteEmptyChat(id);
    } catch (failure) {
      if (!(failure instanceof ApiError)) throw failure;
      if (failure.status !== 404) return false;
    }
    tried.delete(id);
    newest.current = null;
    outside.current.onChanged();
    return true;
  }

  /** Answers the same question again, on any model, and from the same files if `scope` does not say others. */
  const retry = (message: Message, model: string, think: boolean, scope?: Scope) => attempt(() =>
    ask(placeOf(message.chat_id, message.id), [model, think, scope], null,
      async (request_id) => [await retryMessage(message.id, { model, think, request_id, ...(scope && { scope }) })]));

  const stop = () => attempt(async () => { if (answering) finish(await stopMessage(answering.id)); });

  /** Makes a chat without a question public or private. */
  const setPrivacy = (privacy: Privacy) => attempt(async () => {
    const { id, messages } = newest.current!;
    take(await (privacy === "public" ? makeChatPublic(id, endedIn(messages)) : makeChatPrivate(id)));
    calls.onChanged();
  });

  /** Shows the branch this message is on, at the point where it was last continued. True if that worked. */
  const show = (messageId: string) => attempt(async () => {
    if (!newest.current) return false;
    const leaf = newestLeaf(newest.current.messages, messageId);
    if (leaf === newest.current.active_leaf) return true;
    const before = version.current;
    const found = await updateChat(newest.current.id, { active_leaf: leaf });
    if (before === version.current) take(found); // whole: it can have messages that this page did not know
    else await reload();
    return true;
  });

  const messages = (chat?.messages ?? []).map((message) => {
    if (message !== answering) return message;
    const { state, content, reasoning } = live ?? { state: "waiting" as const, content: "", reasoning: "" };
    return { ...message, state, content, reasoning };
  });

  return {
    chat, messages, answering: messages.find(({ id }) => id === answering?.id) ?? null, estimate: live?.estimate ?? null,
    read: live?.read ?? null, ended,
    problem, loadProblem, forgetProblem: () => setProblem(null), reload, send, retry, stop, show, setPrivacy,
  };
}
