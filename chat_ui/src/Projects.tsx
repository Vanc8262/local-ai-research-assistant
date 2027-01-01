import { useRef, useState } from "react";
import { ChatRow, type ChatCalls, ListHead, OptionsButton } from "./ChatList";
import { PublicMark } from "./GoPublic";
import type { Chat, Project } from "./types";

type Props = ChatCalls & {
  projects: Project[] | null; // null until the list has arrived
  chats: Chat[] | null;
  current: string | null; // the open chat
  currentProject: string | null; // whose start screen is open
  canChange: boolean; // on the desktop
  onOpenProject: (id: string) => void;
  onNewProject: () => void;
  onEditProject: (id: string) => void;
  onDeleteProject: (id: string) => void;
};

/** The projects, each with its chats under it. */
export function Projects({ projects, chats, current, currentProject, canChange, onOpenProject, onNewProject, onEditProject,
  onDeleteProject, ...calls }: Props) {
  const newButton = useRef<HTMLButtonElement>(null);
  return (
    <nav className="chat-list" aria-label="Projects">
      <ListHead heading="Projects" newLabel="New project" newButton={newButton} onNew={canChange ? () => {
        newButton.current?.focus(); // Safari does not at a click, and the dialog gives the keyboard back to what has it
        onNewProject();
      } : null} />
      {projects?.length === 0 && <p className="chat-list-empty muted">No projects yet.</p>}
      <ul className="chat-list-rows">
        {projects?.map((project) => {
          const inside = chats?.filter((chat) => chat.project_id === project.id) ?? [];
          return (
            <li key={project.id}>
              <ProjectRow project={project} isCurrent={project.id === currentProject} canChange={canChange}
                onOpen={() => onOpenProject(project.id)} onEdit={() => onEditProject(project.id)}
                onDelete={() => {
                  newButton.current?.focus(); // the row is about to go, and the keyboard's place with it
                  onDeleteProject(project.id);
                }} />
              {inside.length > 0 && (
                <ul className="chat-list-rows project-chats" aria-label={`Chats in ${project.name}`}>
                  {inside.map((chat) => (
                    <ChatRow key={chat.id} chat={chat} isCurrent={chat.id === current} projects={projects} {...calls}
                      onDelete={(id) => {
                        document.getElementById(`project-${project.id}`)?.focus(); // as above
                        calls.onDelete(id);
                      }} />
                  ))}
                </ul>
              )}
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

type RowProps = {
  project: Project;
  isCurrent: boolean;
  canChange: boolean;
  onOpen: () => void;
  onEdit: () => void;
  onDelete: () => void;
};

function ProjectRow({ project: { id, name, privacy }, isCurrent, canChange, onOpen, onEdit, onDelete }: RowProps) {
  const [panel, setPanel] = useState<"options" | "delete" | null>(null);
  const optionsButton = useRef<HTMLButtonElement>(null);

  function close() {
    setPanel(null);
    optionsButton.current?.focus();
  }

  return (
    <div className={isCurrent ? "chat-row is-current" : "chat-row"}
      onKeyDown={(event) => { if (event.key === "Escape" && panel) close(); }}>
      <div className="chat-row-line">
        <button type="button" id={`project-${id}`} className="chat-row-open project-open" aria-current={isCurrent ? "page" : undefined}
          title={name} onClick={onOpen}>
          <Folder /><span className="chat-row-title">{name}</span><PublicMark privacy={privacy} />
        </button>
        {canChange && (
          <OptionsButton label={`Options for project ${name}`} button={optionsButton} isOpen={panel !== null}
            onClick={() => setPanel(panel ? null : "options")} />
        )}
      </div>
      {panel === "options" && (
        <div className="chat-row-panel">
          <button type="button" className="button" onClick={() => { close(); onEdit(); }}>Edit</button>
          <button type="button" className="button" onClick={() => setPanel("delete")}>Delete</button>
        </div>
      )}
      {panel === "delete" && (
        <div className="chat-row-panel" role="group" aria-label={`Delete ${name}`}>
          <p className="chat-row-question">Delete this project? Its chats and your files stay.</p>
          <button type="button" className="button" key="confirm" onClick={() => { setPanel(null); onDelete(); }}>Delete</button>
          <button type="button" className="button" key="cancel" autoFocus onClick={close}>Cancel</button>
        </div>
      )}
    </div>
  );
}

const Folder = () => (
  <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4">
    <path d="M1.8 12.5v-9h4.4l1.5 1.8h6.5v7.2z" strokeLinejoin="round" />
  </svg>
);
