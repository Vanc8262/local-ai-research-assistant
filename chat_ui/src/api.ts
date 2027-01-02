/* One function per API route. Every failure is an ApiError whose message can be shown as it is. */
import { isOutside } from "./outside";
import { forgetKey, keyAccepted, keyRefused, pageKey } from "./pageKey";
import { type Ending, followStream, type StreamEvent } from "./stream";
import type { CatchUp, Changes, Chat, Device, Draft, Found, HeldFile, Leaving, Looked, Message, NoteHeading, NotePage, NoteVersion, OpenChat, OpenProject, PairingCode, Privacy, Project, ProjectFile, ProjectPlace, Recap, Remote,
  Scope, Status } from "./types";

export class ApiError extends Error {
  constructor(readonly code: string, message: string, readonly status: number,
    readonly place: number | null = null) { // of a project, by its position in the list that was sent
    super(message);
  }
}

/** The app could not be reached, or does not know this browser. The status call notices both too. */
export const isConnection = (error: ApiError) => ["offline", "signed_out", "not_paired"].includes(error.code);

const OUTSIDE_TIMEOUT_MS = 60_000; // a phone that slept can wait forever on a dead connection, with the message box locked
const SLOW_TIMEOUT_MS = 600_000;
const unreachable = () => new ApiError("offline", isOutside()
  ? "Can't reach your desktop. It may be off or asleep, or Tailscale may be off on this device."
  : "The app is not running. Start it on your PC, then reload this page.", 0);
/** The app says no more than "refused", so that a stranger learns nothing. It passes when access is turned on again. */
const NOT_LET_IN = "Your desktop does not let this device in. Phone and laptop access may be off there, or this device may use "
  + "another Tailscale account.";

type Options = Omit<RequestInit, "headers"> & { headers: Record<string, string> };

/** Between a phone and the app stands Tailscale. When access ends, the connection to it stays open, and it answers in the
    app's place: a 404 that is no deleted chat, a 502, or a page. Outside, such an answer is thrown like a lost connection. */
async function appFetch(path: string, options: Options, kind: string): Promise<Response> {
  const response = await fetch(path, options);
  if (!isOutside()) return response;
  const type = response.headers.get("Content-Type");
  const isOurs = !response.ok ? refusalIn(parsed(await response.clone().text())) !== null
    : type?.startsWith(kind) || (type === null && [202, 204].includes(response.status)); // done, with nothing to say
  if (!isOurs) {
    response.body?.cancel().catch(() => {});
    throw new TypeError("not from the app");
  }
  return response;
}

/** Every request carries the page key: the app answers only a page that holds the key of its own browser. A
    refused request has done nothing, so it can be sent again with the key that took the refused one's place. */
async function withKey(path: string, options: Options, kind = "application/json"): Promise<Response> {
  const send = (key: string | null) =>
    appFetch(path, key ? { ...options, headers: { ...options.headers, "X-Local-Chat-Page": key } } : options, kind);
  let key = pageKey();
  let response = await send(key);
  if (response.status === 401 && keyRefused(key)) {
    key = pageKey();
    response = await send(key);
  }
  if (response.ok) keyAccepted(key);
  else if (response.status === 401 && isOutside()) forgetKey(key); // the pairing page comes, see PairGate
  return response;
}

/** `late` is said when a time limit of its own runs out: the app was reached, and may still be at work. */
async function request<T>(method: string, path: string, body?: object, signal?: AbortSignal, late?: string): Promise<T> {
  const headers: Record<string, string> = {};
  if (method !== "GET") headers["Content-Type"] = "application/json"; // the API refuses changes without it
  const options: Options = { method, headers };
  signal ??= isOutside() ? AbortSignal.timeout(OUTSIDE_TIMEOUT_MS) : undefined;
  if (signal) options.signal = signal;
  if (body) options.body = JSON.stringify(body);
  let response: Response;
  let text: string;
  try {
    response = await withKey(path, options);
    text = await response.text();
  } catch {
    throw late && signal?.aborted ? new ApiError("timeout", late, 0) : unreachable();
  }
  if (response.status === 401) {
    throw isOutside() ? new ApiError("not_paired", "Pair this device with a code from your desktop.", 401)
      : new ApiError("signed_out", "Start the chat on your PC to sign in here.", 401);
  }
  const data = parsed(text);
  if (response.ok && data !== undefined) return data as T;
  const refusal = refusalIn(data);
  if (isOutside() && (refusal?.code === "refused" || !refusal)) {
    throw refusal ? new ApiError("offline", NOT_LET_IN, response.status) : unreachable();
  }
  if (refusal) throw new ApiError(refusal.code, refusal.message, response.status, refusal.place);
  throw new ApiError("failed", "Something went wrong in the app. Try again.", response.status);
}

/** What every error of the app has, or null when this is none. */
function refusalIn(data: unknown): { code: string; message: string; place: number | null } | null {
  const { code, message, place } = (data ?? {}) as { code?: unknown; message?: unknown; place?: unknown };
  if (typeof code !== "string" || typeof message !== "string") return null;
  return { code, message, place: typeof place === "number" ? place : null };
}

/** The reply's JSON: null for an empty reply, undefined when it is not JSON. */
function parsed(text: string): unknown {
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return undefined;
  }
}

const chatPath = (id: string) => `/api/chats/${encodeURIComponent(id)}`;
const messagePath = (id: string) => `/api/messages/${encodeURIComponent(id)}`;

export const getStatus = (signal?: AbortSignal) => request<Status>("GET", "/api/status", undefined, signal);

/** On a phone or laptop: whether the desktop knows it. */
export const getMe = (signal?: AbortSignal) => request<{ kind: Device["kind"]; name: string }>("GET", "/api/me", undefined, signal);
export const pairDevice = (code: string, name: string) => request<{ page_key: string }>("POST", "/api/pair", { code, name });

// On the desktop only
export const getRemote = (signal?: AbortSignal) => request<Remote>("GET", "/api/remote", undefined, signal);
export const turnRemote = (on: boolean) => request<unknown>("POST", `/api/remote/${on ? "on" : "off"}`);
export const newCode = () => request<PairingCode>("POST", "/api/remote/code");
export const startWithWindows = (on: boolean) => request<null>("POST", "/api/remote/startup", { on });
export const listDevices = (signal?: AbortSignal) => request<Device[]>("GET", "/api/devices", undefined, signal);
export const removeDevice = (id: string) => request<null>("DELETE", `/api/devices/${encodeURIComponent(id)}`);

export const listChats = () => request<Chat[]>("GET", "/api/chats");
/** A public one only in a public project. */
export const createChat = (projectId: string | null = null, isPublic = false) =>
  request<OpenChat>("POST", "/api/chats", projectId === null ? undefined : { project_id: projectId, ...(isPublic && { public: true }) });
export const getChat = (id: string) => request<OpenChat>("GET", chatPath(id));
export const updateChat = (id: string, changes: { title?: string; active_leaf?: string; project_id?: string | null }) =>
  request<OpenChat>("PATCH", chatPath(id), changes);
export const makeChatPrivate = (id: string) => request<OpenChat>("PUT", `${chatPath(id)}/privacy`, { public: false });
/** On the desktop only. `seen` is how many messages the page showed as ended, on all branches: with another number it is
    refused as "chat_changed". */
export const makeChatPublic = (id: string, seen: number) =>
  request<OpenChat>("PUT", `${chatPath(id)}/privacy`, { public: true, seen });
/** Says something only when the deleted text is not off the disk yet. */
export const deleteChat = (id: string) => request<{ message: string } | null>("DELETE", chatPath(id));

/** Refused as "not_empty" when a question has come into it, also from another window. */
export const deleteEmptyChat = (id: string) => request<{ message: string } | null>("DELETE", `${chatPath(id)}?if_empty=1`);

const projectPath = (id: string) => `/api/projects/${encodeURIComponent(id)}`;

export const listProjects = () => request<Project[]>("GET", "/api/projects");
export const getProject = (id: string, signal?: AbortSignal) => request<OpenProject>("GET", projectPath(id), undefined, signal);
export const makeProjectPrivate = (id: string) => request<OpenProject>("PUT", `${projectPath(id)}/privacy`, { public: false });
/** On the desktop only. `shown` came with the words that were read: when they are others by now it is refused as
    "shown_changed". */
export const makeProjectPublic = (id: string, shown: string | undefined) =>
  request<OpenProject>("PUT", `${projectPath(id)}/privacy`, { public: true, shown });
/** Waits for the first reading of the files, which can take minutes. */
export const listFiles = (id: string) => request<ProjectFile[]>("GET", `${projectPath(id)}/files`);

/** On the desktop only. The first look can take half a minute. */
export const getLeaving = (id: string) => request<Leaving>("GET", `${projectPath(id)}/leaving`);
export type Releasable = Pick<HeldFile, "place_id" | "path" | "sha">;
/** There too. A file is released with the content that its row stood for. Those that were not are named, as with other
    content by now. */
export const releaseFiles = (id: string, files: Releasable[]) =>
  request<{ not_released: Pick<HeldFile, "place_id" | "path">[] }>("POST", `${projectPath(id)}/release`,
    { files: files.map(({ place_id, path, sha }) => ({ place_id, path, sha })), release: true });
export const takeBackFile = (id: string, { place_id, path }: Pick<HeldFile, "place_id" | "path">) =>
  request<unknown>("POST", `${projectPath(id)}/release`, { files: [{ place_id, path }], release: false });

const notesPath = (id: string) => `${projectPath(id)}/notes`;
const notePath = (id: string, line: string) => `${notesPath(id)}/${encodeURIComponent(line)}`;

export const getNotes = (id: string, signal?: AbortSignal) => request<NotePage>("GET", notesPath(id), undefined, signal);
/** `privacy` is what the page showed of the project, here and below: when it is the other one by now, nothing is saved and
    this is refused as "changed". */
export const addNote = (id: string, line: { heading: NoteHeading; text: string; message_id: string | null; quote: string; privacy: Privacy }) =>
  request<NotePage>("POST", notesPath(id), line);
/** `old_text` is the line as it was shown: one that reads differently by now is refused as "changed". */
export const changeNote = (id: string, line: string, change: { old_text: string; heading: NoteHeading; text: string; privacy: Privacy }) =>
  request<NotePage>("PATCH", notePath(id, line), change);
/** On the desktop only: whether the line may leave the PC. `old_text` as above. */
export const markNote = (id: string, line: string, mark: { may_leave: boolean; old_text: string }) =>
  request<NotePage>("PUT", `${notePath(id, line)}/mark`, mark);
export const removeNote = (id: string, line: string) => request<NotePage>("DELETE", notePath(id, line));
export const noteVersions = (id: string) => request<NoteVersion[]>("GET", `${notesPath(id)}/versions`);
export const noteVersion = (id: string, number: number) => request<NotePage>("GET", `${notesPath(id)}/versions/${number}`);
export const restoreNotes = (id: string, number: number, privacy: Privacy) =>
  request<NotePage>("POST", `${notesPath(id)}/versions/${number}/restore`, { privacy });

const draftPath = (chatId: string) => `${chatPath(chatId)}/draft`;

export const getDraft = (chatId: string, signal?: AbortSignal) => request<Draft | null>("GET", draftPath(chatId), undefined, signal);
export const startDraft = (chatId: string, model: string) => request<Draft>("POST", draftPath(chatId), { model });
/** Stops it too. Nothing happens when the chat has another draft by now than the one of `at`. */
export const dropDraft = (chatId: string, at: string) =>
  request<null>("DELETE", `${draftPath(chatId)}?at=${encodeURIComponent(at)}`);
/** How many lines came to the notes page, and how many went. */
export type Saved = { saved: number; removed: number };
export const saveDraft = (chatId: string, lines: { id: string; heading: NoteHeading; text: string }[], privacy: Privacy) =>
  request<Saved>("POST", `${draftPath(chatId)}/save`, { lines, privacy });

export const getCatchUp = (id: string, signal?: AbortSignal) =>
  request<CatchUp>("GET", `${projectPath(id)}/catch-up`, undefined, signal);
/** Both wait: for the first reading of the files, or for the model. A recap can be stopped on the desktop, so only a
    phone gives up on one by itself. */
export const getChanges = (id: string) => request<Changes>("GET", `${projectPath(id)}/changes`, undefined,
  AbortSignal.timeout(SLOW_TIMEOUT_MS), "Looking for changes took too long.");
export const startRecap = (id: string, model: string) => request<Recap>("POST", `${projectPath(id)}/recap`, { model },
  isOutside() ? AbortSignal.timeout(SLOW_TIMEOUT_MS) : undefined, "The recap took too long.");
export const stopRecap = (id: string) => request<null>("DELETE", `${projectPath(id)}/recap`);

// On the desktop only
/** A place with an `id` is one the project has. Sent with the path it came with, it is not checked again. */
export type ProjectBody = Pick<Project, "name" | "topic"> & {
  instructions: string;
  places: (Pick<ProjectPlace, "kind" | "data_files"> & { id?: string; name?: string; path: string })[];
};
export const createProject = (body: ProjectBody) => request<OpenProject>("POST", "/api/projects", body);
/** `privacy` is what the page showed: when it is the other one by now, this is refused as "changed". */
export const changeProject = (id: string, body: ProjectBody & { privacy: Privacy }) => request<OpenProject>("PUT", projectPath(id), body);
/** Says something only when the deleted text is not off the disk yet. */
export const deleteProject = (id: string) => request<{ message: string } | null>("DELETE", projectPath(id));
/** Also tries files again that gave no text. How far it is, the project itself says. */
export const refreshProject = (id: string) => request<null>("POST", `${projectPath(id)}/refresh`);
/** Answers once the folder window on the desktop is closed. Null: without a choice. */
export const pickFolder = () => request<{ path: string | null }>("POST", "/api/folders/pick");

/** `request_id` is made once per press, so the same send tried twice makes one reply. `scope` is for a chat in a project;
    without it a retry uses the files of the answer before. */
export type Ask = { model: string; think: boolean; request_id: string; scope?: Scope };

/** With `follow` the app refuses it when something comes after the parent already: this page is out of date. */
export const sendMessage = (chatId: string, ask: Ask & { text: string; parent_id: string | null; follow: boolean }) =>
  request<{ user: Message; reply: Message }>("POST", `${chatPath(chatId)}/messages`, ask);
export const retryMessage = (id: string, ask: Ask) => request<Message>("POST", `${messagePath(id)}/retry`, ask);
export const stopMessage = (id: string) => request<Message>("POST", `${messagePath(id)}/stop`);
/** Gives `take` the reply's events from the first one on, also across lost connections, until its end. */
export const followMessage = (id: string, take: (event: StreamEvent) => void, signal: AbortSignal): Promise<Ending> =>
  followStream((last, signal) => {
    const headers: Record<string, string> = {};
    if (last !== null) headers["Last-Event-ID"] = String(last);
    return withKey(`${messagePath(id)}/events`, { headers, signal }, "text/event-stream");
  }, take, signal);

export const loadModel = (id: string) => request<unknown>("POST", `/api/models/${encodeURIComponent(id)}/load`);
export const freeModel = () => request<unknown>("POST", "/api/models/free");

export type AddRequest =
  | { source: "pc"; id: string; label: string; why: string; license: string }
  | { source: "hub"; repo: string; revision: string; file: string; label: string; why: string };

export const findModels = () => request<Found>("GET", "/api/models/found");
/** The app then asks huggingface.co about this name. */
export const lookForModels = (repo: string) => request<Looked>("POST", "/api/models/look", { repo });
export const addModel = (what: AddRequest) => request<unknown>("POST", "/api/models/add", what);
export const cancelAdding = () => request<unknown>("POST", "/api/models/add/cancel");
export const dismissAdding = () => request<unknown>("POST", "/api/models/add/dismiss");
