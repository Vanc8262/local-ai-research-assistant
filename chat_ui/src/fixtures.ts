/* Example data for the tests. */
import type { Chat, Model, Status } from "./types";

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
