import { useCallback, useEffect, useRef, useState } from "react";
import type { OpenChat } from "./types";

type Open = {
  id: string | null; // null on a start screen
  project: string | null; // whose start screen it is; null while a chat is open
};
type Place = Open & {
  view: number; // another one for each chat opened, but the same when the start screen becomes the chat it made
  made: OpenChat | null; // that chat
};

const START: Open = { id: null, project: null };

function inAddress(): Open {
  const [, kind, id] = /^#\/(chat|project)\/([\w-]+)$/.exec(location.hash) ?? [];
  return kind === "chat" ? { id, project: null } : kind === "project" ? { id: null, project: id } : START;
}

/** The open chat or project, kept in the address (#/chat/<id>, #/project/<id>) so a refresh comes back to it. */
export function useOpenChat() {
  const [place, setPlace] = useState<Place>(() => ({ ...inAddress(), view: 0, made: null }));
  const latest = useRef(place); // for work that waited

  const go = useCallback((to: Open, made: OpenChat | null = null) => {
    const { id, project, view } = latest.current;
    if (to.id === id && to.project === project) return;
    latest.current = { ...to, view: made ? view : view + 1, made };
    setPlace(latest.current);
  }, []);

  useEffect(() => {
    const follow = () => go(inAddress());
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, [go]);

  function open(id: string | null) {
    if (id) location.hash = `#/chat/${id}`;
    else history.replaceState(null, "", location.pathname);
    go({ id, project: null });
  }

  return {
    ...place,
    open,
    openProject(project: string) {
      location.hash = `#/project/${project}`;
      go({ id: null, project });
    },
    /** To the start screen outside projects, if this project's one is still open. */
    closeProject(project: string) {
      if (latest.current.project === project) open(null);
    },
    /** To the start screen, from where the browser's Back leads to the chat again. */
    leave() {
      history.pushState(null, "", location.pathname);
      go(START);
    },
    /** The start screen becomes this chat, with its box as it is. Nothing if Van has opened something else since. */
    adopt(chat: OpenChat) {
      if (latest.current.id !== null || latest.current.project !== chat.project_id) return;
      location.hash = `#/chat/${chat.id}`;
      go({ id: chat.id, project: null }, chat);
    },
  };
}
