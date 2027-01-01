import { useCallback, useState } from "react";

const START = ""; // the start screen, where no chat is open

/** What was asked and has no answer yet. Each request tried again keeps its id, so the app can never do it twice.
 * The same text on another setting is another request, and any of them may have arrived. No text for a retry. */
export type Tried = { text: string | null; ids: Record<string, string> };

/** The place of an edit or a retry. The box of a chat has the chat's id. */
export const placeOf = (chatId: string, messageId: string) => `${chatId} ${messageId}`;

/** The place of a start screen's text: that of a project, or the one outside them. */
export const startOf = (projectId: string | null) => (projectId === null ? null : `project ${projectId}`);

/** What is typed but not sent, by place. In memory only: prompts are kept nowhere but in chat.db. */
export function useUnsent() {
  const [texts, setTexts] = useState<Record<string, string>>({});
  const [tried] = useState(() => new Map<string, Tried>());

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
    setTexts((old) => Object.fromEntries(Object.entries(old).filter(([place]) => !inChat(place))));
  }, [tried]);

  return {
    /** Undefined where nothing is being written. */
    of: (place: string | null): string | undefined => texts[place ?? START],
    tried, write, move, drop, forgetChat,
  };
}

export type Unsent = ReturnType<typeof useUnsent>;
