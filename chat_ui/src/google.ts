/* Google's models beside those on the PC: which can be used here, and the words that say where a question goes. */
import { isOutside } from "./outside";
import type { CloudModel, Message, Model, Status } from "./types";

/** One that can answer. */
export type Answerer = Model | CloudModel;

export const isGoogle = (model: Answerer): model is CloudModel => !("state" in model);

/** The model with this id. One on the PC comes first, as in the app, so no name can turn it into one that is not. */
export const findModel = (status: Status | null, id: string | null): Answerer | undefined =>
  status?.models.find((model) => model.id === id) ?? status?.cloud.find((model) => model.id === id);

/** Why a model of Google cannot be used here, and what to do. Null when it can, and for a model on the PC. */
export function whyNotHere(model: Answerer, isPublic: boolean): string | null {
  if (!isGoogle(model)) return null;
  if (!isPublic) return `${model.label} can only be used in a public chat of a public project.`;
  return model.ready ? null : `Set GEMINI_API_KEY on the desktop, then start the chat again, to use ${model.label}.`;
}

/** The picked model, if it can be used here. One that cannot is never replaced by another. */
export function usable(status: Status | null, id: string | null, isPublic: boolean): Answerer | undefined {
  const model = findModel(status, id);
  return model && whyNotHere(model, isPublic) === null ? model : undefined;
}

/** Whether an answer is one that Google is asked for. Sent requests say so also when the app does not offer its model any more. */
export const isByGoogle = (message: Message, status: Status | null) => message.sent_out > 0
  || (!status?.models.some(({ id }) => id === message.model) && (status?.cloud.some(({ id }) => id === message.model) ?? false));

/** On a button that asks it. */
export const nameOf = (model: Answerer) => (isGoogle(model) ? `${model.label} (Google)` : model.label);

/** The PC, as this device calls it. */
export const thePC = () => (isOutside() ? "your PC" : "this PC");
