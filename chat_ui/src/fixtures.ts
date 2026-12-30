/* Example data for the tests. */
import type { Chat, Message, Model, OpenChat, Status } from "./types";

export function model(id: string, label: string, changes: Partial<Model> = {}): Model {
  return {
    id, label, leans: ["Research", "Coding"], basis: "measured", note: `About ${label}`, can_think: true,
    context: 32768, state: "off", estimate_s: 16.6, last_used: null, ...changes,
  };
}

export const qwen = model("qwen", "Qwen3.5 9B", { state: "ready" });
export const gemma = model("gemma", "Gemma 4 E4B", { leans: ["Quick chat", "Coordinator"], estimate_s: 13.6 });

export function status(changes: Partial<Status> = {}): Status {
  return {
    models: [gemma, qwen], missing: [], default_model: "gemma", running: null, loading: null,
    loading_for_s: null, last_error: null, gpu: { used_mb: 7987, total_mb: 12288 }, idle_s: 900, ...changes,
  };
}

export function chat(id: string, title: string, changes: Partial<Chat> = {}): Chat {
  return { id, title, created_at: "2026-12-30T10:00:00+00:00", updated_at: "2026-12-30T10:00:00+00:00",
    running: false, ...changes };
}

export function message(id: string, parent_id: string | null, changes: Partial<Message> = {}): Message {
  return {
    id, parent_id, chat_id: "1", role: "assistant", preset: null, content: `Text of ${id}`, reasoning: "", state: "done",
    source_label: "memory", mark: "local", model: "qwen", thinking: false, settings: {}, prompt_tokens: 1204,
    completion_tokens: 356, load_s: 16.6, read_s: 0.31, total_s: 24.25, finish_reason: "stop", error: null,
    request_id: null, created_at: "2026-12-30T10:00:00+00:00", ...changes,
  };
}

export const question = (id: string, parent_id: string | null, content = `Text of ${id}`): Message =>
  message(id, parent_id, { role: "user", content, model: null });

export function openChat(messages: Message[], active_leaf = messages.at(-1)?.id ?? null): OpenChat {
  return { ...chat("1", "First"), project_id: null, privacy: "private", role: null, active_leaf, messages };
}

/** Stands in for the browser's EventSource; a test sends the events. */
export class FakeSource {
  static all: FakeSource[] = [];
  static get last(): FakeSource {
    return FakeSource.all[FakeSource.all.length - 1];
  }
  readyState = 1;
  private heard: Record<string, ((event: unknown) => void)[]> = {};

  constructor(readonly url: string) {
    FakeSource.all.push(this);
  }
  addEventListener(kind: string, listener: (event: unknown) => void) {
    (this.heard[kind] ??= []).push(listener);
  }
  close() {
    this.readyState = 2;
  }
  send(seq: number, kind: string, data: unknown) {
    for (const listener of this.heard[kind] ?? []) listener({ lastEventId: String(seq), data: JSON.stringify(data) });
  }
  /** A drop the browser mends itself, or with `closed` one it gives up on, such as a 401 or 404. */
  fail(closed: boolean) {
    this.readyState = closed ? 2 : 0;
    for (const listener of this.heard.error ?? []) listener({});
  }
}
