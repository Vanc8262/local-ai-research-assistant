import { type FormEvent, type KeyboardEvent, type RefObject, useRef, useState } from "react";
import { thePC } from "./google";
import { PublicMark } from "./GoPublic";
import type { Chat, Privacy, Project } from "./types";

/** What can be done with a chat, in a project or not. */
export type ChatCalls = {
  onOpen: (id: string) => void;
  onRename: (id: string, title: string) => void;
  onMove: (id: string, projectId: string | null) => void;
  onDelete: (id: string) => void;
  onLetRead: ((id: string) => void) | null; // asks whether Gemini may read a private chat; null on a phone
  onKeep: (id: string) => void; // makes a public one private
};

type Props = ChatCalls & {
  chats: Chat[] | null; // null until the list has arrived
  projects: Project[] | null; // that a chat can be moved to
  projectsFailed: boolean; // that list could not be loaded
  current: string | null;
  onNew: () => void;
};

/** The chats without a project, and any whose project is not in the list. The others are in Projects.tsx. */
export function ChatList({ chats, projects, projectsFailed, current, onNew, onDelete, ...calls }: Props) {
  const newButton = useRef<HTMLButtonElement>(null);
  const outside = chats?.filter(({ project_id }) =>
    project_id === null || (projects ? !projects.some(({ id }) => id === project_id) : projectsFailed));
  return (
    <nav className="chat-list" aria-label="Chats">
      <ListHead heading="Chats" newLabel="New chat" newButton={newButton} onNew={onNew} />
      {outside?.length === 0 && <p className="chat-list-empty muted">No chats yet.</p>}
      <ul className="chat-list-rows">
        {outside?.map((chat) => (
          <ChatRow key={chat.id} chat={chat} isCurrent={chat.id === current} projects={projects} {...calls}
            onDelete={(id) => {
              newButton.current?.focus(); // the row is about to go, and the keyboard's place with it
              onDelete(id);
            }} />
        ))}
      </ul>
    </nav>
  );
}

type HeadProps = {
  heading: string;
  newLabel: string;
  newButton: RefObject<HTMLButtonElement | null>;
  onNew: (() => void) | null; // null where nothing can be made
};

export function ListHead({ heading, newLabel, newButton, onNew }: HeadProps) {
  return (
    <div className="chat-list-head">
      <h2 className="chat-list-heading">{heading}</h2>
      {onNew && (
        <button type="button" className="button chat-list-new" ref={newButton} aria-label={newLabel} title={newLabel} onClick={onNew}>
          <svg aria-hidden="true" width="18" height="18" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.8">
            <path d="M8 2.5v11M2.5 8h11" />
          </svg>
        </button>
      )}
    </div>
  );
}

type OptionsProps = { id?: string; label: string; button: RefObject<HTMLButtonElement | null>; isOpen: boolean; onClick: () => void };

export function OptionsButton({ id, label, button, isOpen, onClick }: OptionsProps) {
  return (
    <button type="button" id={id} className="chat-row-options" ref={button} aria-label={label} aria-expanded={isOpen} onClick={onClick}>
      <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
        <circle cx="3" cy="8" r="1.5" /><circle cx="8" cy="8" r="1.5" /><circle cx="13" cy="8" r="1.5" />
      </svg>
    </button>
  );
}

/** The id of a chat's options button, which has the keyboard's place again after a move. */
export const optionsOf = (chatId: string) => `options-${chatId}`;

type RowProps = ChatCalls & { chat: Chat; isCurrent: boolean; projects: Project[] | null };

export function ChatRow({ chat, isCurrent, projects, onOpen, onRename, onMove, onDelete, onLetRead, onKeep }: RowProps) {
  const [panel, setPanel] = useState<"options" | "rename" | "move" | "delete" | null>(null);
  const optionsButton = useRef<HTMLButtonElement>(null);
  const places: { id: string | null; name: string; privacy?: Privacy }[] = [{ id: null, name: "No project" }, ...projects ?? []];
  const inPlace = places.find(({ id }) => id === chat.project_id);

  function close() {
    setPanel(null);
    optionsButton.current?.focus();
  }

  function rename(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const title = String(new FormData(event.currentTarget).get("title")).trim();
    if (title && title !== chat.title) onRename(chat.id, title);
    close();
  }

  function move(projectId: string | null) {
    close();
    if (projectId !== chat.project_id) onMove(chat.id, projectId);
  }

  function closeOnEscape(event: KeyboardEvent) {
    if (event.key === "Escape" && panel) close();
  }

  return (
    <li className={isCurrent ? "chat-row is-current" : "chat-row"} onKeyDown={closeOnEscape}>
      <div className="chat-row-line">
        <button type="button" className="chat-row-open" aria-current={isCurrent ? "page" : undefined}
          title={chat.title} onClick={() => onOpen(chat.id)}>
          <span className="chat-row-title">{chat.title}</span>
          {chat.running && <>{" "}<span className="working">Answering</span></>}
        </button>
        <OptionsButton id={optionsOf(chat.id)} label={`Options for ${chat.title}`} button={optionsButton} isOpen={panel !== null}
          onClick={() => setPanel(panel ? null : "options")} />
      </div>
      {panel === "options" && (
        <div className="chat-row-panel">
          {places.length > 1 && (
            <button type="button" className="button" onClick={() => setPanel("move")}>Move to project</button>
          )}
          {inPlace?.privacy === "public" && (chat.privacy === "public" ? (
            <button type="button" className="button" onClick={() => { close(); onKeep(chat.id); }}>Keep this chat on {thePC()}</button>
          ) : onLetRead && (
            <button type="button" className="button" aria-haspopup="dialog" onClick={() => { close(); onLetRead(chat.id); }}>Let Gemini read this chat</button>
          ))}
          <button type="button" className="button" onClick={() => setPanel("rename")}>Rename</button>
          <button type="button" className="button" onClick={() => setPanel("delete")}>Delete</button>
        </div>
      )}
      {panel === "rename" && (
        <form className="chat-row-panel" onSubmit={rename}>
          <label className="chat-row-label">
            <span className="muted">Chat name</span>
            <input name="title" className="field" defaultValue={chat.title} maxLength={200} autoComplete="off"
              autoFocus onFocus={(event) => event.target.select()} />
          </label>
          <button type="submit" className="button">Save</button>
          <button type="button" className="button" onClick={close}>Cancel</button>
        </form>
      )}
      {panel === "move" && (
        <div className="chat-row-panel is-column" role="group" aria-label={`Move ${chat.title} to`}>
          {places.map((place) => (
            <button key={place.id} type="button" className="button" aria-pressed={place === inPlace}
              autoFocus={place === (inPlace ?? places[0])} onClick={() => move(place.id)}>{place.name}<PublicMark privacy={place.privacy} /></button>
          ))}
          <button type="button" className="button" onClick={close}>Cancel</button>
        </div>
      )}
      {panel === "delete" && (
        <div className="chat-row-panel" role="group" aria-label={`Delete ${chat.title}`}>
          <p className="chat-row-question">Delete this chat? This can't be undone.</p>
          <button type="button" className="button" key="confirm" onClick={() => onDelete(chat.id)}>Delete</button>
          <button type="button" className="button" key="cancel" autoFocus onClick={close}>Cancel</button>
        </div>
      )}
    </li>
  );
}
