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

export type MissingModel = { id: string; label: string; reason: string };

export type Problem = { code: string; message: string };

export type Status = {
  models: Model[];
  missing: MissingModel[];
  default_model: string;
  running: { message_id: string; chat_id: string } | null;
  loading: string | null;
  loading_for_s: number | null;
  last_error: Problem | null;
  gpu: { used_mb: number; total_mb: number } | null;
  idle_s: number;
};

/** A row of the chat list. */
export type Chat = {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  running: boolean;
};

export type MessageState =
  | "waiting" | "loading" | "reading" | "writing"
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
  mark: "local" | "cloud";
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
  created_at: string;
};

/** One chat opened: its messages form a tree, oldest first, and `active_leaf` is the branch shown. */
export type OpenChat = {
  id: string;
  title: string;
  project_id: string | null;
  privacy: "private" | "public";
  role: string | null;
  active_leaf: string | null;
  created_at: string;
  updated_at: string;
  messages: Message[];
};

export type Device = {
  id: string;
  name: string;
  created_at: string;
  last_seen: string | null;
  this_device: boolean;
};
