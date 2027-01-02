import { count } from "./format";
import { type Answerer, findModel, isGoogle, thePC, usable, whyNotHere } from "./google";
import { Meter } from "./Meter";
import { isOutside } from "./outside";
import type { Model, Status } from "./types";

/* What the dropdown is described by. The role is in the panel at the side (ModelPanel). */
export const ROLE_ID = "model-role";
export const STATE_ID = "model-state";

type Props = {
  status: Status | null;
  offline: boolean;
  selected: string | null;
  isPublic?: boolean; // the chat for the next question
  answering?: string | null; // the model of the answer that runs in the open chat
};

/** The line under the message box: what the chosen model is doing, or why another one cannot be chosen now. */
export function ModelState({ status, offline, selected, isPublic = false, answering = null }: Props) {
  const wanted = findModel(status, selected);
  const notHere = wanted ? whyNotHere(wanted, isPublic) : null;
  const model = usable(status, selected, isPublic);
  const filled = model && !isGoogle(model) && model.state === "loading" && model.estimate_s
    ? Math.min(95, Math.round((100 * (status!.loading_for_s ?? 0)) / model.estimate_s)) : null;
  return ( // there also while it says nothing, so the box above it stays where it is
    <div className="model-state">
      <p id={STATE_ID}>{status ? <State status={status} model={model} notHere={notHere} answering={answering} />
        : !offline && <span className="muted">Checking which models are ready.</span>}</p>
      {filled !== null && <Meter label={`Loading ${model!.label}`} percent={filled} />}
    </div>
  );
}

type StateProps = {
  status: Status;
  model: Answerer | undefined;
  notHere: string | null; // why the picked one cannot be used in this chat
  answering: string | null;
};

function State({ status, model, notHere, answering }: StateProps) {
  const off = whyOff(status, model, answering);
  if (!model) {
    const nothing = status.models.length > 0 ? "No model loads until you choose one." : `No models are installed. Add one ${isOutside() ? "on your desktop" : "to start"}.`;
    return <span className="muted">{off ?? notHere ?? nothing}</span>;
  }
  if (isGoogle(model)) return <span className={off ? "working" : "next"}>{off ?? `Runs on Google's servers. It loads nothing on ${thePC()}.`}</span>;
  const kind = model.state === "off" ? "next" : model.state === "ready" && off === null ? "good" : "working";
  return <span className={kind}>{off ?? stateText(model, status)}</span>;
}

/** The app does one load or reply at a time, so a choice that would be refused cannot be made. */
export function whyOff(status: Status, model: Answerer | undefined, answering: string | null = null): string | null {
  const atWork = status.models.find(({ state }) => state !== "off");
  if (status.loading || atWork?.state === "loading") {
    if (model && !isGoogle(model) && model.state === "loading") {
      return model.estimate_s === null ? "Loading, not timed yet" : `Loading, usually about ${count(model.estimate_s, "second")}`;
    }
    return `Off until ${atWork?.label ?? "the other model"} has loaded`;
  }
  if (status.working) {
    return `${status.working.kind === "recap" ? "Writing a recap" : "Drafting notes"}. You can switch when it ends`;
  }
  if (status.running) {
    const by = findModel(status, answering ?? status.running.model);
    if (by && isGoogle(by)) return `${by.label} is answering on Google's servers. You can switch when it ends`;
    // A model that is not in the list any more: the one that is loaded may have nothing to do with it.
    if (!by && status.cloud.some(({ ready }) => ready)) return "An answer is being written. You can switch when it ends";
    return `${atWork && atWork !== model ? `${atWork.label} is answering` : "Answering"}. You can switch when it ends`;
  }
  return status.adding?.state === "starting" ? `Off until ${status.adding.label} is in the list` : null;
}

function stateText(model: Model, status: Status): string {
  if (model.state === "ready") return "Loaded and ready";
  const loaded = status.models.find(({ state }) => state !== "off");
  if (!loaded) return "Loads when you send";
  return `${loaded.label} is loaded. Switching ${model.estimate_s === null ? "is not timed yet"
    : `takes about ${count(model.estimate_s, "second")}`}`;
}
