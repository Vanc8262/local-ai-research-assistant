/* What the page says about an answer that is under way or that ended early, and which failures pass by themselves. */
import { type ApiError, isConnection } from "./api";
import { count, labelOf } from "./format";
import type { Adding, Message, MessageState, Model, Status } from "./types";

const RUNNING: MessageState[] = ["waiting", "searching", "loading", "reading", "writing"];

export const isRunning = (message: Message) => RUNNING.includes(message.state);

/** What the app is told when a chat is made public: how many messages the page showed as ended, on all branches. */
export const endedIn = (messages: Message[]) => messages.filter((message) => !isRunning(message)).length;

/** While Google's servers answer. */
export const AT_GOOGLE = "Google's servers are answering";

export function stateText(message: Message, label: string, estimate: number | null, byGoogle = false): string {
  if (message.state === "waiting") return "Getting ready";
  if (message.state === "searching") return "Searching the files";
  if (message.state === "loading") {
    return `Loading ${label}, ${estimate === null ? "not timed yet" : `usually about ${count(estimate, "second")}`}`;
  }
  if (byGoogle) return AT_GOOGLE;
  if (message.state === "reading") return "Reading the conversation";
  return message.content ? "Writing the answer" : "Thinking before it answers";
}

/** The files picked for it are all gone, by the app's own words. */
export const picksGone = ({ state, error }: Message) =>
  state === "error" && error === "The chosen files are no longer in this project.";

/** Why an answer is not whole, or null when it is. */
export function endNote(message: Message): string | null {
  if (message.state === "stopped") return "Stopped";
  if (message.state === "interrupted") return "Interrupted when the app closed";
  if (message.state === "error") return message.error || "Something went wrong in the app.";
  return message.finish_reason === "length" ? "Cut off at the length limit" : null;
}

/** Failures that are over by themselves: once the app is reachable, or once the answer, load or
    import under way has ended. */
export type Passing = "lost" | "busy" | "adding";

export const passing = (error: ApiError): Passing | null =>
  (isConnection(error) ? "lost" : error.code === "busy" ? "busy"
    : error.code === "adding" || error.code === "restarting" ? "adding" : null);

/** The one that loads, else the one that is loaded: the server can still hold one while the next starts loading. */
export const atWork = (models: Model[]) =>
  models.find(({ state }) => state === "loading") ?? models.find(({ state }) => state === "ready");

export const isIdle = (status: Status) => status.running === null && status.loading === null && !status.working;

/** What the model does while it drafts notes or writes a recap, without its full stop. Null when no job runs. */
export const jobText = (status: Status | null) => (status?.working
  ? `${labelOf(status.working.model, status)} is ${status.working.kind === "recap" ? "writing a recap" : "reading a chat for notes"}`
  : null);

const ADDING: Adding["state"][] = ["copying", "downloading", "checking", "starting"];

/** The model server is down for a moment, to start again with the new model. */
export const isRestarting = (adding: Adding | null | undefined) => adding?.state === "starting" && !adding.can_cancel;

/** False also for one that has ended. */
export const isAdding = (adding: Adding | null | undefined) => !!adding && ADDING.includes(adding.state);
