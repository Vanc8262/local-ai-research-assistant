/* Example data and small helpers for the tests. */
import { fireEvent, screen } from "@testing-library/react";
import type { Adding, CatchUp, Chat, CloudModel, Device, Draft, DraftLine, Message, Model, NoteLine, HeldFile, Leaving, NotePage, OpenChat, OpenProject, PlaceChanges, Project, ProjectFile, ProjectIndex, Remote, Searched, Source,
  Status } from "./types";

export function model(id: string, label: string, changes: Partial<Model> = {}): Model {
  return {
    id, label, leans: ["Research", "Coding"], basis: "measured", note: `About ${label}`, can_think: true,
    context: 32768, state: "off", estimate_s: 16.6, last_used: null, ...changes,
  };
}

export const qwen = model("qwen", "Qwen3.5 9B", { state: "ready" });
export const gemma = model("gemma", "Gemma 4 E4B", { leans: ["Quick chat", "Coordinator"], estimate_s: 13.6 });

export const lite: CloudModel = { id: "gemini-3.5-flash-lite", label: "Gemini 3.5 Flash-Lite",
  note: "Quick. Free from Google, up to a limit.", can_think: true, ready: true };
export const helium: CloudModel = { ...lite, id: "gemini-helium", label: "Gemini Helium", note: "Free from Google, up to a limit." };

export function status(changes: Partial<Status> = {}): Status {
  return {
    models: [gemma, qwen], cloud: [], missing: [], default_model: "gemma", running: null, loading: null,
    loading_for_s: null, last_error: null, gpu: { used_mb: 7987, total_mb: 12288 }, idle_s: 900, revision: 1,
    adding: null, working: null, ...changes,
  };
}

export function adding(changes: Partial<Adding> = {}): Adding {
  return { label: "Gemma 3 12B", state: "downloading", done_bytes: 3.2 * 1024 ** 3, total_bytes: 7.3 * 1024 ** 3, message: "",
    model_id: null, can_cancel: true, stored: false, ...changes };
}

export const ADDRESS = "https://desk.example.ts.net";

/** Access for phone and laptop, turned on. */
export function remote(changes: Partial<Remote> = {}): Remote {
  return { state: "on", wanted: true, message: null, address: ADDRESS, key_expires: "2027-03-12T09:00:00+00:00", code: null,
    starts_with_windows: false, ...changes };
}

export function device(id: string, name: string, changes: Partial<Device> = {}): Device {
  return { id, name, kind: "remote", created_at: "2026-12-30T10:00:00+00:00", last_seen: "2026-12-30T10:00:00+00:00",
    this_device: false, ...changes };
}

/** Chooses in the message box's dropdown, as Van does. */
export function choose(id: string) {
  fireEvent.change(screen.getByRole("combobox", { name: "Model" }), { target: { value: id } });
}

/** jsdom has `<dialog>` but cannot open or close one. */
export function fakeDialogs() {
  let before: Element | null = null;
  HTMLDialogElement.prototype.showModal = function () {
    before = document.activeElement;
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function () {
    this.open = false;
    (before as HTMLElement | null)?.focus();
    this.dispatchEvent(new Event("close"));
  };
}

export function chat(id: string, title: string, changes: Partial<Chat> = {}): Chat {
  return { id, title, project_id: null, privacy: "private", created_at: "2026-12-30T10:00:00+00:00", updated_at: "2026-12-30T10:00:00+00:00",
    running: false, ...changes };
}

export function message(id: string, parent_id: string | null, changes: Partial<Message> = {}): Message {
  return {
    id, parent_id, chat_id: "1", role: "assistant", preset: null, content: `Text of ${id}`, reasoning: "", state: "done",
    source_label: "memory", mark: "local", sent_out: 0, model: "qwen", thinking: false, settings: {}, prompt_tokens: 1204,
    completion_tokens: 356, load_s: 16.6, read_s: 0.31, total_s: 24.25, finish_reason: "stop", error: null,
    request_id: null, created_at: "2026-12-30T10:00:00+00:00", sources: [], searched: {}, ...changes,
  };
}

export const question = (id: string, parent_id: string | null, content = `Text of ${id}`): Message =>
  message(id, parent_id, { role: "user", content, model: null });

export function openChat(messages: Message[], active_leaf = messages.at(-1)?.id ?? null): OpenChat {
  return { ...chat("1", "First"), role: null, active_leaf, messages };
}

export function project(id: string, name: string, changes: Partial<Project> = {}): Project {
  return { id, name, topic: "", created_at: "2026-12-30T10:00:00+00:00", updated_at: "2026-12-30T10:00:00+00:00",
    privacy: "private", chats: 0, ...changes };
}

export const index = (changes: Partial<ProjectIndex> = {}): ProjectIndex =>
  ({ state: "ready", done: 0, of: 0, files: 412, skipped: [], problems: [], ...changes });

/** As the desktop gets it, with a folder and a repo. */
export function openProject(id: string, name: string, changes: Partial<OpenProject> = {}): OpenProject {
  return {
    id, name, topic: "What grows where", created_at: "2026-12-30T10:00:00+00:00", updated_at: "2026-12-30T10:00:00+00:00",
    privacy: "private", shown: "hash 1", instructions: "Answer in English.", index: index(),
    places: [{ id: "f", kind: "folder", name: "notes", data_files: false, path: "C:\\Users\\van\\notes" },
      { id: "r", kind: "repo", name: "app 2", data_files: true, path: "D:\\code\\app" }],
    ...changes,
  };
}

export const file = (place_id: string, path: string, place = place_id): ProjectFile => ({ place_id, path, place });

/** A passage that an answer was given. */
export const source = (n: number, changes: Partial<Source> = {}): Source =>
  ({ n, place_id: "r", place: "app", path: "README.md", first_line: 10, last_line: 40, page: null, heading: null, cells: false,
    text: `Passage ${n}`, ...changes });

/** A file that stays on the PC, in the folder of openProject(). */
export const held = (path: string, changes: Partial<HeldFile> = {}): HeldFile =>
  ({ place_id: "f", path, why: "folder", released: false, sha: `sha of ${path}`, ...changes });

/** What may leave of that project: 412 of 430 files. */
export const leaving = (files: HeldFile[] = [], changes: Partial<Leaving> = {}): Leaving => ({ places: [
  { id: "f", name: "notes", kind: "folder", github: "no", may_leave: 0, held_back: 10 },
  { id: "r", name: "app 2", kind: "repo", github: "public", may_leave: 412, held_back: 8 }],
  held: files.filter(({ released }) => !released), more: 0, released: files.filter(({ released }) => released), more_released: 0, ...changes });

/** A line of a project's notes. */
export const noteLine = (id: string, changes: Partial<NoteLine> = {}): NoteLine =>
  ({ id, heading: "decisions", text: `Line ${id}`, by: "you", said: null, at: "2026-12-30T10:00:00+00:00", chat_id: null, message_id: null,
    quote: "", mark: "local", ...changes });

export const notePage = (lines: NoteLine[] = [], number = lines.length ? 1 : 0): NotePage =>
  ({ number, at: number ? "2026-12-30T10:00:00+00:00" : null, lines, room: 6_000 });

/** What a project was left at: a question of Tuesday, December 29, 3:40 PM here. */
export function catchUp(changes: Partial<CatchUp> = {}): CatchUp {
  const at = new Date(2026, 11, 29, 15, 40).toISOString();
  return { since: at, chat: { id: "1", title: "First", message_id: "q1", question: "When do I dig?", at }, state: [],
    steps: [], drafts: [], ...changes };
}

export const placeChanges = (id: string, name: string, changes: Partial<PlaceChanges> = {}): PlaceChanges =>
  ({ id, name, kind: "repo", commits: [], more_commits: 0, files: [], more_files: 0, problem: null, ...changes });

/** A line that a model drafted. */
export const draftLine = (id: string, changes: Partial<DraftLine> = {}): DraftLine =>
  ({ id, action: "add", heading: "decisions", text: `Line ${id}`, quote: `Quote ${id}`, message_id: "a1", n: 2, role: "assistant",
    flags: [], old: null, ...changes });

/** A chat's draft of notes, ready unless said otherwise. */
export const draft = (changes: Partial<Draft> = {}): Draft =>
  ({ chat_id: "1", project_id: "p", leaf_id: "a1", model: "qwen", state: "ready", done: 1, parts: 1, dropped: 0, problem: null,
    at: "2026-12-30T10:00:00+00:00", behind: false, lines: [], silent: [], ...changes });

export const searched = (changes: Partial<Searched> = {}): Searched =>
  ({ files: 412, places: ["app", "docs"], problems: [], whole: false, scope: { use: "all" }, ...changes });

/** Stands in for `fetch` of a reply's events; a test sends them. */
export class FakeStream {
  static all: FakeStream[] = [];
  static status = 200; // of the next answers
  static get last(): FakeStream {
    return FakeStream.all[FakeStream.all.length - 1];
  }
  static reset() {
    FakeStream.all = [];
    FakeStream.status = 200;
  }
  static fetch = async (url: string, options: RequestInit = {}): Promise<Response> => {
    const stream = new FakeStream(url, options);
    FakeStream.all.push(stream);
    return stream.response;
  };

  closed = false; // by the page
  readonly headers: Headers;
  readonly response: Response;
  private body!: ReadableStreamDefaultController<Uint8Array>;

  constructor(readonly url: string, { signal, headers }: RequestInit) {
    this.headers = new Headers(headers);
    this.response = new Response(new ReadableStream<Uint8Array>({
      start: (body) => { this.body = body; },
      cancel: () => { this.closed = true; },
    }), { status: FakeStream.status, headers: { "Content-Type": "text/event-stream; charset=utf-8" } });
    signal?.addEventListener("abort", () => {
      if (!this.closed) this.body.error(signal.reason);
      this.closed = true;
    });
  }
  send(id: number, kind: string, data: unknown) {
    this.write(`id: ${id}\nevent: ${kind}\ndata: ${JSON.stringify(data)}\n\n`);
  }
  write(text: string | Uint8Array) {
    this.body.enqueue(typeof text === "string" ? new TextEncoder().encode(text) : text);
  }
  /** The connection breaks. */
  drop() {
    this.body.error(new TypeError("network error"));
  }
  /** The app closes the stream. */
  finish() {
    this.body.close();
  }
}
