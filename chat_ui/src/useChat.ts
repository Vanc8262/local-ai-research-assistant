import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, getChat, isConnection, retryMessage, sendMessage, stopMessage, updateChat } from "./api";
import { isIdle, isRunning, type Passing, passing } from "./states";
import { newestLeaf } from "./tree";
import type { Message, OpenChat, Status } from "./types";
import { useOldEnds, useReply } from "./useReply";
import { placeOf, type Tried } from "./useUnsent";

const MAX_TEXT = 400_000; // characters in one message, as in api.py
const DELETED = "This chat was deleted in another window.";
const TOO_LONG = "This message is too long. Shorten it, or split it into parts.";

export type Question = { text: string; parentId: string | null; model: string; think: boolean };
export type Say = (problem: string | null) => void; // shows why something failed, where it was asked for

type Options = {
  made: OpenChat | null; // the chat that the start screen has just become
  status: Status | null; // the last one known
  offline: boolean;
  tried: Map<string, Tried>; // by place, see useUnsent
  onArrived: (place: string, text: string) => void; // a send that seemed to fail is in the chat after all
  onChanged: () => void; // the chat list and the status are out of date
  onMake: () => Promise<OpenChat>;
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
    for (const [place, { id, text }] of tried) {
      if (!messages.some((message) => message.request_id === id)) continue;
      tried.delete(place);
      passed("lost");
      if (text !== null) outside.current.onArrived(place, text);
    }
  }, [tried, passed]);

  const reload = useCallback(async () => {
    if (chatId === null) return;
    try {
      let found: OpenChat;
      let before: number;
      do { // an answer asked for before a change here would undo that change
        before = version.current;
        found = await getChat(chatId);
      } while (before !== version.current && mounted.current);
      if (!mounted.current) return;
      version.current += 1;
      const live = newest.current?.messages.filter(isRunning).at(-1)?.id;
      const end = found.messages.find((message) => message.id === live && !isRunning(message));
      if (end) setEnded(end); // its own stream had not said so yet
      newest.current = found;
      setChat(found);
      setLoadProblem(null);
      settle(found);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (!mounted.current) return;
      if (error.status === 404) return outside.current.onGone(newest.current ? DELETED : error.message);
      setLoadProblem(error.message);
      if (isConnection(error)) outside.current.onChanged();
    }
  }, [chatId, settle]);

  useEffect(() => { if (!offline) passed("lost"); }, [offline, passed]); // an outage that the header told about is over
  useEffect(() => { if (status && isIdle(status)) passed("busy"); }, [status, passed]);
  const revision = status?.revision; // another window may have changed this chat
  useEffect(() => { if (!offline) reload(); }, [offline, revision, reload]);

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
      if (error.code === "moved_on" || error.status === 404) await reload();
      say(error.message);
      const why = passing(error);
      if (why) {
        passes.current.set(say, why);
        calls.onChanged();
      }
      return null;
    }
  }

  /** Asks for a reply. The same request tried again keeps its id, so it can never make two. */
  async function ask(place: string, request: unknown[], text: string | null,
    post: (id: string) => Promise<Message[]>): Promise<Message> {
    const what = JSON.stringify(request);
    const before = tried.get(place);
    const now = before?.what === what ? before : { what, text, id: crypto.randomUUID() };
    tried.set(place, now);
    const added = await post(now.id);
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
  const send = ({ text, parentId, model, think }: Question, edited?: Message, say?: Say) => attempt(async () => {
    if (text.length > MAX_TEXT && Array.from(text).length > MAX_TEXT) throw new ApiError("too_large", TOO_LONG, 0);
    if (chatId === null) newest.current ??= await outside.current.onMake();
    const id = chatId ?? newest.current!.id;
    return ask(edited ? placeOf(id, edited.id) : id, [parentId, model, think, text], text, async (request_id) => {
      const { user, reply } = await sendMessage(id, { text, parent_id: parentId, model, think, request_id, follow: !edited });
      return [user, reply];
    });
  }, say);

  /** Answers the same question again, on any model. */
  const retry = (message: Message, model: string, think: boolean) => attempt(() =>
    ask(placeOf(message.chat_id, message.id), [model, think], null,
      async (request_id) => [await retryMessage(message.id, { model, think, request_id })]));

  const stop = () => attempt(async () => { if (answering) finish(await stopMessage(answering.id)); });

  /** Shows the branch this message is on, at the point where it was last continued. True if that worked. */
  const show = (messageId: string) => attempt(async () => {
    if (!newest.current) return false;
    const leaf = newestLeaf(newest.current.messages, messageId);
    if (leaf === newest.current.active_leaf) return true;
    const { active_leaf } = await updateChat(newest.current.id, { active_leaf: leaf });
    change((old) => ({ ...old, active_leaf }));
    return true;
  });

  const messages = (chat?.messages ?? []).map((message) => {
    if (message !== answering) return message;
    const { state, content, reasoning } = live ?? { state: "waiting" as const, content: "", reasoning: "" };
    return { ...message, state, content, reasoning };
  });

  return {
    chat, messages, answering: messages.find(({ id }) => id === answering?.id) ?? null, estimate: live?.estimate ?? null, ended,
    problem, loadProblem, forgetProblem: () => setProblem(null), reload, send, retry, stop, show,
  };
}
