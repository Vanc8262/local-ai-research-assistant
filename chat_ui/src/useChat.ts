import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, getChat, retryMessage, sendMessage, stopMessage, updateChat } from "./api";
import { isRunning } from "./states";
import { newestLeaf } from "./tree";
import type { Message, OpenChat, Status } from "./types";
import { useOldEnds, useReply } from "./useReply";

const MAX_TEXT = 400_000; // characters in one message, as in api.py
const TOO_LONG = "This message is too long. Shorten it, or split it into parts.";

export type Question = { text: string; parentId: string | null; model: string; think: boolean };

type Options = {
  made: OpenChat | null; // the chat that the start screen has just become
  running: Status["running"] | undefined;
  offline: boolean;
  onChanged: () => void; // the chat list and the status are out of date
  onMake: () => Promise<OpenChat>;
  onGone: (message: string) => void;
};

/** One open chat and everything that can be done in it. With no chat, a question makes one first, and `chatId`
 * then changes to it. For any other chat the caller starts afresh. */
export function useChat(chatId: string | null, { made, running, offline, onChanged, onMake, onGone }: Options) {
  const [chat, setChat] = useState<OpenChat | null>(null);
  if (made && !chat) setChat(made); // at once, so the box stays on the page
  const [problem, setProblem] = useState<string | null>(null); // of the last thing Van did here
  const [loadProblem, setLoadProblem] = useState<string | null>(null);
  const [ended, setEnded] = useState<Message | null>(null); // the last reply that ended while this was open
  const newest = useRef<OpenChat | null>(null); // the same as `chat`, for work that waited
  const version = useRef(0);
  const mounted = useRef(true);
  const tried = useRef<{ what: string; text: string | null; id: string } | null>(null); // a send that failed
  const outside = useRef({ onChanged, onMake, onGone });
  useEffect(() => { outside.current = { onChanged, onMake, onGone }; });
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
      newest.current = found;
      setChat(found);
      setLoadProblem(null);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (!mounted.current) return;
      if (error.status === 404) return outside.current.onGone(error.message);
      setLoadProblem(error.message);
      if (isConnection(error)) outside.current.onChanged();
    }
  }, [chatId]);

  useEffect(() => { if (!offline) reload(); }, [offline, reload]);

  // Another tab may have asked something here.
  const unseen = running?.chat_id === chatId && chat !== null
    && !chat.messages.some((message) => message.id === running?.message_id) ? running?.message_id : undefined;
  useEffect(() => { if (unseen) reload(); }, [unseen, reload]);

  function finish(message: Message) {
    change((old) => ({ ...old, messages: old.messages.map((other) => (other.id === message.id ? message : other)) }));
    setEnded(message);
    onChanged();
  }

  const unfinished = chat?.messages.filter(isRunning) ?? [];
  const answering = unfinished.at(-1) ?? null; // only the newest one can still be written
  useOldEnds(unfinished.slice(0, -1).map(({ id }) => id), finish);
  const live = useReply(answering?.id ?? null, { onEnd: finish, onLost: reload });

  /** Does one thing. Null if it failed, and then `say` gets why, unless the page's header says it. */
  async function attempt<T>(work: () => Promise<T>, say = setProblem as (problem: string | null) => void): Promise<T | null> {
    say(null);
    try {
      return await work();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (isConnection(error)) onChanged();
      else say(error.message);
      return null;
    }
  }

  const arrived = (requestId: string) => newest.current?.messages.find((message) => message.request_id === requestId);

  /** Asks for a reply. The same request tried again keeps its id, so it can never make two. */
  async function ask(what: unknown[], text: string | null,
    post: (id: string) => Promise<Message[]>): Promise<Message> {
    const key = JSON.stringify(what);
    if (tried.current?.what !== key || arrived(tried.current.id)) tried.current = { what: key, text, id: crypto.randomUUID() };
    const added = await post(tried.current.id);
    const reply = added[added.length - 1];
    tried.current = null;
    setEnded(null);
    change((old) => ({
      ...old,
      messages: [...old.messages.filter((message) => !added.some(({ id }) => id === message.id)), ...added],
      active_leaf: reply.id,
    }));
    onChanged();
    return reply;
  }

  /** The new answer, which is still empty. */
  const send = ({ text, parentId, model, think }: Question, say?: (problem: string | null) => void) => attempt(async () => {
    if (text.length > MAX_TEXT && Array.from(text).length > MAX_TEXT) throw new ApiError("too_large", TOO_LONG, 0);
    const last = tried.current;
    const there = last?.text === text && arrived(last.id);
    if (there) {
      tried.current = null; // it had arrived after all, and is on the page by now
      return there;
    }
    if (chatId === null) newest.current ??= await outside.current.onMake();
    const id = chatId ?? newest.current!.id;
    return ask([parentId, model, think, text], text, async (request_id) => {
      const { user, reply } = await sendMessage(id, { text, parent_id: parentId, model, think, request_id });
      return [user, reply];
    });
  }, say);

  /** Answers the same question again, on any model. */
  const retry = (message: Message, model: string, think: boolean) => attempt(() =>
    ask([message.id, model, think], null, async (request_id) => [await retryMessage(message.id, { model, think, request_id })]));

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

/** The status call notices these too, and shows them for the whole page. */
const isConnection = (error: ApiError) => error.code === "offline" || error.code === "signed_out";
