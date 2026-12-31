/* One function per API route. Every failure is an ApiError whose message can be shown as it is. */
import { isOutside } from "./outside";
import { forgetKey, keyAccepted, keyRefused, pageKey } from "./pageKey";
import { type Ending, followStream, type StreamEvent } from "./stream";
import type { Chat, Device, Found, Looked, Message, OpenChat, PairingCode, Remote, Status } from "./types";

export class ApiError extends Error {
  constructor(readonly code: string, message: string, readonly status: number) {
    super(message);
  }
}

/** The app could not be reached, or does not know this browser. The status call notices both too. */
export const isConnection = (error: ApiError) => ["offline", "signed_out", "not_paired"].includes(error.code);

const OUTSIDE_TIMEOUT_MS = 60_000; // a phone that slept can wait forever on a dead connection, with the message box locked
const unreachable = () => new ApiError("offline", isOutside()
  ? "Can't reach your desktop. It may be off or asleep, or Tailscale may be off on this device."
  : "The app is not running. Start it on your PC, then reload this page.", 0);
/** The app says no more than "refused", so that a stranger learns nothing. It passes when access is turned on again. */
const NOT_LET_IN = "Your desktop does not let this device in. Phone and laptop access may be off there, or this device may use "
  + "another Tailscale account.";

/** Every request carries the page key: the app answers only a page that holds the key of its own browser. A
    refused request has done nothing, so it can be sent again with the key that took the refused one's place. */
async function withKey(path: string, options: RequestInit & { headers: Record<string, string> }): Promise<Response> {
  const send = (key: string | null) =>
    fetch(path, key ? { ...options, headers: { ...options.headers, "X-Local-Chat-Page": key } } : options);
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

async function request<T>(method: string, path: string, body?: object, signal?: AbortSignal): Promise<T> {
  const headers: Record<string, string> = {};
  if (method !== "GET") headers["Content-Type"] = "application/json"; // the API refuses changes without it
  const options: RequestInit & { headers: Record<string, string> } = { method, headers };
  signal ??= isOutside() ? AbortSignal.timeout(OUTSIDE_TIMEOUT_MS) : undefined;
  if (signal) options.signal = signal;
  if (body) options.body = JSON.stringify(body);
  let response: Response;
  let text: string;
  try {
    response = await withKey(path, options);
    text = await response.text();
  } catch {
    throw unreachable();
  }
  if (response.status === 401) {
    throw isOutside() ? new ApiError("not_paired", "Pair this device with a code from your desktop.", 401)
      : new ApiError("signed_out", "Start the chat on your PC to sign in here.", 401);
  }
  const data = parsed(text);
  if (response.ok && data !== undefined) return data as T;
  const { code, message } = (data ?? {}) as { code?: unknown; message?: unknown };
  if (isOutside() && code === "refused") throw new ApiError("offline", NOT_LET_IN, response.status);
  if (typeof code === "string" && typeof message === "string") throw new ApiError(code, message, response.status);
  if (isOutside() && [502, 503, 504].includes(response.status)) throw unreachable(); // Tailscale found no app behind it
  throw new ApiError("failed", "Something went wrong in the app. Try again.", response.status);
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
export const createChat = () => request<OpenChat>("POST", "/api/chats");
export const getChat = (id: string) => request<OpenChat>("GET", chatPath(id));
export const updateChat = (id: string, changes: { title?: string; active_leaf?: string }) =>
  request<OpenChat>("PATCH", chatPath(id), changes);
/** Says something only when the deleted text is not off the disk yet. */
export const deleteChat = (id: string) => request<{ message: string } | null>("DELETE", chatPath(id));

/** Refused as "not_empty" when a question has come into it, also from another window. */
export const deleteEmptyChat = (id: string) => request<{ message: string } | null>("DELETE", `${chatPath(id)}?if_empty=1`);

/** `request_id` is made once per press, so the same send tried twice makes one reply. */
export type Ask = { model: string; think: boolean; request_id: string };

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
    return withKey(`${messagePath(id)}/events`, { headers, signal });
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
