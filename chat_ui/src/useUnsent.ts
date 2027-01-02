import { useCallback, useState } from "react";
import type { Passing } from "./states";
import type { Changes, NoteHeading, Privacy } from "./types";

const START = ""; // the start screen, where no chat is open

/** What was asked and has no answer yet. Each request tried again keeps its id, so the app can never do it twice.
 * The same text on another setting is another request, and any of them may have arrived. No text for a retry. */
export type Tried = { text: string | null; ids: Record<string, string> };

/** A "Save to notes" form under a message. `id` is another one each time it is opened, and `privacy` what
 * the page showed of the project then. */
export type NoteDraft = { id: string; text: string; heading: NoteHeading; quote: string; privacy: Privacy };

/** What was ticked or changed in one line of a draft of notes. `editing` is its form while that is open. */
export type Pick = { checked?: boolean; text?: string; heading?: NoteHeading; editing?: { text: string; heading: NoteHeading } };

/** What the last save or other press on a chat's draft came to. `at` is that of the draft it was about, and null without
    one. `lost`: a save that got no answer, so it may have happened. `unread`: the draft has not been read since. */
export type Outcome = { at: string | null; text: string; failed: boolean; passing: Passing | null; lost?: boolean;
  unread?: boolean };

/** The place of an edit or a retry. The box of a chat has the chat's id. */
export const placeOf = (chatId: string, messageId: string) => `${chatId} ${messageId}`;

/** The place of a start screen's text: that of a project, or the one outside them. */
export const startOf = (projectId: string | null) => (projectId === null ? null : `project ${projectId}`);

/** What is typed but not sent, by place. In memory only: prompts are kept nowhere but in chat.db. */
export function useUnsent() {
  const [texts, setTexts] = useState<Record<string, string>>({});
  const [tried] = useState(() => new Map<string, Tried>());
  // Not typed, but also kept while another screen is shown: what changed in a project, while it is asked for.
  const [asking] = useState(() => new Map<string, Promise<Changes>>());
  const [notes, setNotes] = useState<Record<string, NoteDraft>>({}); // by the place of the message
  const [sending, setSending] = useState<string[]>([]); // the forms and choices that are on their way to the app

  const [picks, setPicks] = useState<Record<string, Record<string, Pick>>>({}); // by chat, then by line of its draft

  const pickLine = useCallback((chatId: string, lineId: string, changes: Pick) => setPicks((old) =>
    ({ ...old, [chatId]: { ...old[chatId], [lineId]: { ...old[chatId]?.[lineId], ...changes } } })), []);

  const forgetPicks = useCallback((chatId: string) => setPicks(({ [chatId]: gone, ...rest }) => rest), []);

  const [outcomes, setOutcomes] = useState<Record<string, Outcome>>({}); // by chat

  const changeOutcome = useCallback((chatId: string, change: (old: Outcome | undefined) => Outcome | null | undefined) =>
    setOutcomes((old) => {
      const next = change(old[chatId]);
      if (next === old[chatId]) return old;
      const { [chatId]: gone, ...rest } = old;
      return next ? { ...rest, [chatId]: next } : rest;
    }), []);

  const markSending = useCallback((id: string, on: boolean) =>
    setSending((old) => (on ? [...old, id] : old.filter((other) => other !== id))), []);

  const writeNote = useCallback((place: string, draft: NoteDraft) => setNotes((old) => ({ ...old, [place]: draft })), []);

  /** Forgets the form there; when `sent` is given, only if it is still as it was sent. */
  const dropNote = useCallback((place: string, sent?: NoteDraft) =>
    setNotes((old) => {
      const { [place]: draft, ...rest } = old;
      return sent === undefined || draft === sent ? rest : old;
    }), []);

  const write = useCallback((place: string | null, text: string) =>
    setTexts((old) => ({ ...old, [place ?? START]: text })), []);

  const move = useCallback((from: string | null, to: string | null) =>
    setTexts(({ [from ?? START]: text, ...rest }) =>
      (text ? { ...rest, [to ?? START]: [rest[to ?? START], text].filter(Boolean).join("\n\n") } : rest)), []);

  /** Forgets the text there; when `sent` is given, only if that is still the text. */
  const drop = useCallback((place: string, sent?: string) =>
    setTexts((old) => {
      const { [place]: text, ...rest } = old;
      return sent === undefined || text === sent ? rest : old;
    }), []);

  /** Forgets everything of a chat, its edits too. */
  const forgetChat = useCallback((chatId: string) => {
    const inChat = (place: string) => place === chatId || place.startsWith(placeOf(chatId, ""));
    for (const place of tried.keys()) if (inChat(place)) tried.delete(place);
    const others = <T,>(old: Record<string, T>) => Object.fromEntries(Object.entries(old).filter(([place]) => !inChat(place)));
    setTexts(others);
    setNotes(others);
    setPicks(others);
    setOutcomes(others);
  }, [tried]);

  return {
    /** Undefined where nothing is being written. */
    of: (place: string | null): string | undefined => texts[place ?? START],
    noteOf: (place: string): NoteDraft | undefined => notes[place],
    isSending: (id: string) => sending.includes(id),
    picksOf: (chatId: string): Record<string, Pick> => picks[chatId] ?? {},
    pickLine, forgetPicks,
    outcomeOf: (chatId: string): Outcome | undefined => outcomes[chatId],
    changeOutcome,
    asking, tried, write, move, drop, forgetChat, writeNote, dropNote, markSending,
  };
}

export type Unsent = ReturnType<typeof useUnsent>;
