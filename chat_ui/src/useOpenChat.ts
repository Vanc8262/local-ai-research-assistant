import { useCallback, useEffect, useRef, useState } from "react";
import type { OpenChat } from "./types";

type Place = {
  id: string | null; // null on the start screen
  view: number; // another one for each chat opened, but the same when the start screen becomes the chat it made
  made: OpenChat | null; // that chat
};

const inAddress = () => /^#\/chat\/([\w-]+)$/.exec(location.hash)?.[1] ?? null;

/** The open chat, kept in the address (#/chat/<id>) so a refresh comes back to it. */
export function useOpenChat() {
  const [place, setPlace] = useState<Place>(() => ({ id: inAddress(), view: 0, made: null }));
  const latest = useRef(place); // for work that waited

  const go = useCallback((id: string | null, made: OpenChat | null = null) => {
    const { id: before, view } = latest.current;
    if (id === before) return;
    latest.current = { id, view: made ? view : view + 1, made };
    setPlace(latest.current);
  }, []);

  useEffect(() => {
    const follow = () => go(inAddress());
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, [go]);

  return {
    ...place,
    open(id: string | null) {
      if (id) location.hash = `#/chat/${id}`;
      else history.replaceState(null, "", location.pathname);
      go(id);
    },
    /** Shows the start screen until a new chat is there. The address still has the old chat, for back(). */
    leave: () => go(null),
    back() {
      if (latest.current.id === null) go(inAddress());
    },
    /** Makes the start screen the place to be, if it still is what is shown. */
    stay() {
      if (latest.current.id === null) history.replaceState(null, "", location.pathname);
    },
    /** The start screen becomes this chat, with its box as it is. Nothing if Van has opened another one since. */
    adopt(chat: OpenChat) {
      if (latest.current.id !== null) return;
      location.hash = `#/chat/${chat.id}`;
      go(chat.id, chat);
    },
  };
}
