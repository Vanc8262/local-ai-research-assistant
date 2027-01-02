/* What the API sends. The Python side is assistant/chat/engine.py (Status) and store.py (the rest). */

export type Model = {
  id: string;
  label: string;
  leans: string[];
  basis: string;
  note: string;
  can_think: boolean;
  context: number;
  state: "ready" | "loading" | "off";
  estimate_s: number | null;
  last_used: string | null;
};

/** One of Google's models. It can be used only in a public chat. */
export type CloudModel = {
  id: string;
  label: string;
  note: string;
  can_think: boolean;
  ready: boolean; // false without a key
};

export type MissingModel = { id: string; label: string; reason: string };

export type Problem = { code: string; message: string };

/** A model on its way into the vault, or how that ended. */
export type Adding = {
  label: string;
  state: "copying" | "downloading" | "checking" | "starting" | "done" | "failed" | "cancelled";
  done_bytes: number;
  total_bytes: number;
  message: string;
  model_id: string | null; // once it is done
  can_cancel: boolean; // false once the model server starts again with it
  stored: boolean; // it is in the vault, also when what came after that failed
};

/** A model file that could be added. */
export type HubFile = {
  file: string;
  bytes: number;
  label: string; // a suggested name
  fits: boolean | null; // in the graphics card's memory; null when that is not known
  problem: string; // why it cannot be added, or ""
};
export type FoundFile = HubFile & { id: string; folder: string; license: string };
export type Found = { models_dir: string; files: FoundFile[] };
export type Looked = { repo: string; revision: string; license: string; files: HubFile[] };

export type Status = {
  models: Model[];
  cloud: CloudModel[];
  missing: MissingModel[];
  default_model: string;
  running: { message_id: string; chat_id: string; model: string } | null;
  loading: string | null;
  loading_for_s: number | null;
  last_error: Problem | null;
  gpu: { used_mb: number; total_mb: number } | null;
  idle_s: number;
  adding: Adding | null;
  revision: number; // another one after each change to a chat, in whatever window
  working: Job | null;
};

/** A draft of notes or a recap that a model is making. */
export type Job = { kind: "draft" | "recap"; project_id: string; chat_id: string | null; model: string };

/** Access for phone and laptop, as the desktop sees it. */
export type PairingCode = { code: string; expires_at: string };
export type Remote = {
  state: "off" | "starting" | "on" | "problem";
  wanted: boolean; // the switch, which stays on through a problem
  message: string | null;
  address: string | null;
  key_expires: string | null; // when Tailscale asks the desktop to sign in again
  code: PairingCode | null; // while it can be used
  starts_with_windows: boolean | null; // null where that cannot be set
};
export type Device = {
  id: string;
  name: string;
  kind: "desktop" | "remote";
  created_at: string;
  last_seen: string | null;
  this_device: boolean;
};

/** What is private never leaves the PC. A chat is public only in a public project. */
export type Privacy = "private" | "public";

/** A row of the project list. */
export type Project = {
  id: string;
  name: string;
  topic: string;
  created_at: string;
  updated_at: string;
  privacy: Privacy;
  chats: number;
};

/** A folder or repo that a project reads from. */
export type ProjectPlace = {
  id: string;
  kind: "folder" | "repo";
  name: string;
  data_files: boolean;
  path?: string; // on the desktop only
};

/** How far the files of a project are read. A "problem" without `problems` is one with the index itself. */
export type ProjectIndex = {
  state: "ready" | "reading" | "problem";
  done: number;
  of: number;
  files: number;
  skipped: { place_id: string; place: string; path: string; why: string; count?: number }[]; // no path: about the whole place
  problems: { place: string; why: string }[];
};

/** One project opened. */
export type OpenProject = Omit<Project, "chats"> & {
  instructions?: string; // on the desktop only
  shown?: string; // there too: stands for the words above, and goes back when the project is made public
  places: ProjectPlace[];
  index: ProjectIndex;
};

/** A file that is not public on GitHub as it is now. `sha` stands for its content, and is null where a release cannot help. */
export type HeldFile = {
  place_id: string;
  path: string;
  why: "key" | "partly" | "changed" | "folder" | "not_on_github";
  released: boolean; // it may leave all the same
  sha: string | null;
};

/** Which files of a project may leave the PC. On the desktop only. */
export type Leaving = {
  places: { id: string; name: string; kind: ProjectPlace["kind"]; github: "public" | "no" | "unknown"; may_leave: number;
    held_back: number }[];
  held: HeldFile[]; // no more than 500, those that can be released first
  more: number; // how many more are held back
  released: HeldFile[]; // as they are now, and no more than 500
  more_released: number;
};

export type ProjectFile = { place_id: string; path: string; place: string };

/** Which files a question may use. "picked" has whole places, and single files as the place's id and the path in it. */
export type Scope =
  | { use: "all" }
  | { use: "none" }
  | { use: "picked"; places: string[]; files: [string, string][] };

/** A line of a project's notes, under one of the headings in useNotes.ts. "both": the model's line, with words that the
    person changed. */
export type NoteLine = {
  id: string;
  heading: NoteHeading;
  text: string;
  by: "you" | "model" | "both";
  said: "you" | "model" | null; // whose message it came from, also when that is gone; null for a typed line
  at: string;
  chat_id: string | null; // of the message it was saved from, while that chat is there
  message_id: string | null;
  quote: string;
  mark: "local" | "cloud"; // whether it may leave the PC while the project is public
};

export type NoteHeading = "state" | "decisions" | "constraints" | "corrections" | "questions" | "steps" | "files";

/** A project's notes page, or an earlier version of it. */
export type NotePage = { number: number; at: string | null; lines: NoteLine[]; room: number;
  drafts?: WaitingDraft[] }; // sent only when the page is asked for

/** A chat whose draft of notes is ready. `lines` says how many it has. */
export type WaitingDraft = { chat_id: string; title: string; lines: number };

/** Where a project was left off. Without a question `since` and `chat` are null. */
export type CatchUp = {
  since: string | null;
  chat: { id: string; title: string; message_id: string; question: string; at: string } | null; // of the last question
  state: NoteLine[];
  steps: NoteLine[];
  drafts: WaitingDraft[];
};

/** What changed in one folder or repo since the last question. `problem` follows the place's name. */
export type PlaceChanges = {
  id: string;
  name: string;
  kind: ProjectPlace["kind"];
  commits: { hash: string; at: string; title: string }[];
  more_commits: number;
  files: string[];
  more_files: number;
  problem: string | null;
};

export type Changes = { since: string | null; places: PlaceChanges[] };

/** A model's two sentences about where a project was left off. */
export type Recap = { text: string; model: string };

/** A line that a model drafted from a chat, or the removal of `old`, a line of the page that one of them makes outdated. */
export type DraftLine = {
  id: string;
  action: "add" | "remove";
  heading: NoteHeading;
  text: string;
  quote: string;
  message_id: string;
  n: number; // of the message, from 1 on the drafted branch
  role: Message["role"];
  flags: ("model_said" | "order" | "hidden")[];
  old: { id: string; text: string; by?: NoteLine["by"] } | null; // a draft from before has no "by", or "you"
};

/** A chat's draft of notes. `lines` and `silent` come once it is ready. */
export type Draft = {
  chat_id: string;
  project_id: string;
  leaf_id: string;
  model: string;
  state: "running" | "ready" | "failed";
  done: number; // of the parts; all of them while the lines are compared with the page
  parts: number;
  dropped: number;
  problem: string | null;
  at: string; // tells it from the draft before
  behind: boolean; // the chat has gone on since
  lines: DraftLine[];
  silent: { first: number; last: number; message_id: string }[]; // messages that no line came from
};

export type NoteVersion = { number: number; at: string; count: number };

/** A passage that the model was given, with the number it was given under. */
export type Source = {
  n: number;
  place_id: string;
  place: string;
  path: string;
  first_line: number; // of a notebook, the cell
  last_line: number;
  page: number | null; // of a PDF
  heading: string | null;
  text: string;
  cells: boolean;
};

export type Searched = {
  files: number;
  places: string[];
  problems: { place: string; why: string }[];
  whole: boolean; // the model was given everything there is
  scope: Scope;
  missing?: number; // of the picked places and files, how many are gone
  held_back?: number; // in a public chat: files that were not used, because they may not leave the PC
};

/** A row of the chat list. */
export type Chat = {
  id: string;
  title: string;
  project_id: string | null;
  privacy: Privacy;
  created_at: string;
  updated_at: string;
  running: boolean;
};

export type MessageState =
  | "waiting" | "searching" | "loading" | "reading" | "writing"
  | "done" | "stopped" | "error" | "interrupted";

export type Message = {
  id: string;
  chat_id: string;
  parent_id: string | null;
  role: "user" | "assistant";
  preset: string | null;
  content: string;
  reasoning: string;
  state: MessageState;
  source_label: string | null;
  mark: "local" | "cloud"; // where it may go. An answer that is still running has "local" until it ends
  sent_out: number; // requests for it that left the PC; 0 while it runs
  model: string | null;
  thinking: boolean;
  settings: Record<string, unknown>;
  prompt_tokens: number | null;
  completion_tokens: number | null;
  load_s: number | null;
  read_s: number | null;
  total_s: number | null;
  finish_reason: string | null;
  error: string | null;
  request_id: string | null;
  sources: Source[];
  searched: Partial<Searched>; // empty where nothing was searched
  created_at: string;
};

/** One chat opened: its messages form a tree, oldest first, and `active_leaf` is the branch shown. */
export type OpenChat = {
  id: string;
  title: string;
  project_id: string | null;
  privacy: Privacy;
  role: string | null;
  active_leaf: string | null;
  created_at: string;
  updated_at: string;
  messages: Message[];
};
