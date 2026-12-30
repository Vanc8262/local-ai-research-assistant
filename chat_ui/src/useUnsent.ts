import { useCallback, useState } from "react";

const START = ""; // the start screen, where no chat is open

/** What is typed but not sent, by chat. In memory only: prompts are kept nowhere but in chat.db. */
export function useUnsent() {
  const [texts, setTexts] = useState<Record<string, string>>({});

  const write = useCallback((chatId: string | null, text: string) =>
    setTexts((old) => ({ ...old, [chatId ?? START]: text })), []);

  const move = useCallback((from: string | null, to: string | null) =>
    setTexts(({ [from ?? START]: text, ...rest }) =>
      (text ? { ...rest, [to ?? START]: [rest[to ?? START], text].filter(Boolean).join("\n\n") } : rest)), []);

  /** Forgets the chat's text; when `sent` is given, only if that is still the text. */
  const forget = useCallback((chatId: string, sent?: string) =>
    setTexts((old) => {
      const { [chatId]: text, ...rest } = old;
      return sent === undefined || text === sent ? rest : old;
    }), []);

  return { of: (chatId: string | null) => texts[chatId ?? START] ?? "", write, move, forget };
}
