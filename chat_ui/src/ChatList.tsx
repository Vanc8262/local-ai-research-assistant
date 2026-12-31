import { type FormEvent, type KeyboardEvent, useRef, useState } from "react";
import type { Chat } from "./types";

type Props = {
  chats: Chat[] | null; // null until the list has arrived
  current: string | null;
  onOpen: (id: string) => void;
  onNew: () => void;
  onRename: (id: string, title: string) => void;
  onDelete: (id: string) => void;
};

export function ChatList({ chats, current, onOpen, onNew, onRename, onDelete }: Props) {
  const newButton = useRef<HTMLButtonElement>(null);
  return (
    <nav className="chat-list" aria-label="Chats">
      <div className="chat-list-head">
        <h2 className="chat-list-heading">Chats</h2>
        <button type="button" className="button chat-list-new" ref={newButton} aria-label="New chat" title="New chat" onClick={onNew}>
          <svg aria-hidden="true" width="18" height="18" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.8">
            <path d="M8 2.5v11M2.5 8h11" />
          </svg>
        </button>
      </div>
      {chats?.length === 0 && <p className="chat-list-empty muted">No chats yet.</p>}
      <ul className="chat-list-rows">
        {chats?.map((chat) => (
          <ChatRow key={chat.id} chat={chat} isCurrent={chat.id === current} onOpen={() => onOpen(chat.id)}
            onRename={(title) => onRename(chat.id, title)}
            onDelete={() => {
              newButton.current?.focus(); // the row is about to go, and the keyboard's place with it
              onDelete(chat.id);
            }} />
        ))}
      </ul>
    </nav>
  );
}

type RowProps = {
  chat: Chat;
  isCurrent: boolean;
  onOpen: () => void;
  onRename: (title: string) => void;
  onDelete: () => void;
};

function ChatRow({ chat, isCurrent, onOpen, onRename, onDelete }: RowProps) {
  const [panel, setPanel] = useState<"options" | "rename" | "delete" | null>(null);
  const optionsButton = useRef<HTMLButtonElement>(null);

  function close() {
    setPanel(null);
    optionsButton.current?.focus();
  }

  function rename(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const title = String(new FormData(event.currentTarget).get("title")).trim();
    if (title && title !== chat.title) onRename(title);
    close();
  }

  function closeOnEscape(event: KeyboardEvent) {
    if (event.key === "Escape" && panel) close();
  }

  return (
    <li className={isCurrent ? "chat-row is-current" : "chat-row"} onKeyDown={closeOnEscape}>
      <div className="chat-row-line">
        <button type="button" className="chat-row-open" aria-current={isCurrent ? "page" : undefined}
          title={chat.title} onClick={onOpen}>
          <span className="chat-row-title">{chat.title}</span>
          {chat.running && <>{" "}<span className="working">Answering</span></>}
        </button>
        <button type="button" className="chat-row-options" ref={optionsButton} aria-label={`Options for ${chat.title}`}
          aria-expanded={panel !== null} onClick={() => setPanel(panel ? null : "options")}>
          <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
            <circle cx="3" cy="8" r="1.5" /><circle cx="8" cy="8" r="1.5" /><circle cx="13" cy="8" r="1.5" />
          </svg>
        </button>
      </div>
      {panel === "options" && (
        <div className="chat-row-panel">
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
      {panel === "delete" && (
        <div className="chat-row-panel" role="group" aria-label={`Delete ${chat.title}`}>
          <p className="chat-row-question">Delete this chat? This can't be undone.</p>
          <button type="button" className="button" key="confirm" onClick={onDelete}>Delete</button>
          <button type="button" className="button" key="cancel" autoFocus onClick={close}>Cancel</button>
        </div>
      )}
    </li>
  );
}
