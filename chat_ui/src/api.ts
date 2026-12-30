/* One function per API route. Every failure is an ApiError whose message can be shown as it is. */
import type { Chat, Device, Message, OpenChat, Status } from "./types";

export class ApiError extends Error {
  constructor(readonly code: string, message: string, readonly status: number) {
    super(message);
  }
}

async function request<T>(method: string, path: string, body?: object, signal?: AbortSignal): Promise<T> {
  const options: RequestInit = { method };
  if (signal) options.signal = signal;
  if (method !== "GET") options.headers = { "Content-Type": "application/json" }; // the API refuses changes without it
  if (body) options.body = JSON.stringify(body);
  let response: Response;
  let text: string;
  try {
    response = await fetch(path, options);
    text = await response.text();
  } catch {
    throw new ApiError("offline", "The app is not running. Start it on your PC, then reload this page.", 0);
  }
  if (response.status === 401) {
    throw new ApiError("signed_out", "Start the chat on your PC to sign in here.", 401);
  }
  const data = parsed(text);
  if (response.ok && data !== undefined) return data as T;
  const { code, message } = (data ?? {}) as { code?: unknown; message?: unknown };
  if (typeof code === "string" && typeof message === "string") throw new ApiError(code, message, response.status);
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

export const listChats = () => request<Chat[]>("GET", "/api/chats");
export const createChat = () => request<OpenChat>("POST", "/api/chats");
export const getChat = (id: string) => request<OpenChat>("GET", chatPath(id));
export const updateChat = (id: string, changes: { title?: string; active_leaf?: string }) =>
  request<OpenChat>("PATCH", chatPath(id), changes);
/** Says something only when the deleted text is not off the disk yet. */
export const deleteChat = (id: string) => request<{ message: string } | null>("DELETE", chatPath(id));

/** `request_id` is made once per press, so the same send tried twice makes one reply. */
export type Ask = { model: string; think: boolean; request_id: string };

export const sendMessage = (chatId: string, ask: Ask & { text: string; parent_id: string | null }) =>
  request<{ user: Message; reply: Message }>("POST", `${chatPath(chatId)}/messages`, ask);
export const retryMessage = (id: string, ask: Ask) => request<Message>("POST", `${messagePath(id)}/retry`, ask);
export const stopMessage = (id: string) => request<Message>("POST", `${messagePath(id)}/stop`);
/** The browser reconnects by itself and names the last event it saw. */
export const followMessage = (id: string) => new EventSource(`${messagePath(id)}/events`);

export const loadModel = (id: string) => request<unknown>("POST", `/api/models/${encodeURIComponent(id)}/load`);
export const freeModel = () => request<unknown>("POST", "/api/models/free");

export const listDevices = () => request<Device[]>("GET", "/api/devices");
export const removeDevice = (id: string) => request<unknown>("DELETE", `/api/devices/${encodeURIComponent(id)}`);
