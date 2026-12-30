/* What the page says about an answer that is under way or that ended early, and which failures pass by themselves. */
import { type ApiError, isConnection } from "./api";
import { count } from "./format";
import type { Message, MessageState, Status } from "./types";

const RUNNING: MessageState[] = ["waiting", "loading", "reading", "writing"];

export const isRunning = (message: Message) => RUNNING.includes(message.state);

export function stateText(message: Message, label: string, estimate: number | null): string {
  if (message.state === "waiting") return "Getting ready";
  if (message.state === "loading") {
    return `Loading ${label}, ${estimate === null ? "not timed yet" : `usually about ${count(estimate, "second")}`}`;
  }
  if (message.state === "reading") return "Reading the conversation";
  return message.content ? "Writing the answer" : "Thinking before it answers";
}

/** Why an answer is not whole, or null when it is. */
export function endNote(message: Message): string | null {
  if (message.state === "stopped") return "Stopped";
  if (message.state === "interrupted") return "Interrupted when the app closed";
  if (message.state === "error") return message.error || "Something went wrong in the app.";
  return message.finish_reason === "length" ? "Cut off at the length limit" : null;
}

/** Failures that are over by themselves: once the app is reachable, or once the answer or load under way has ended. */
export type Passing = "lost" | "busy";

export const passing = (error: ApiError): Passing | null =>
  (isConnection(error) ? "lost" : error.code === "busy" ? "busy" : null);

export const isIdle = (status: Status) => status.running === null && status.loading === null;
