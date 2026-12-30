import { type KeyboardEvent, type RefObject, useId, useLayoutEffect, useRef } from "react";
import { AddingNotice } from "./AddingNotice";
import { count, gigabytes } from "./format";
import { Meter } from "./Meter";
import type { Model, Status } from "./types";

type Props = {
  status: Status;
  selected: string | null;
  addButton: RefObject<HTMLButtonElement | null>;
  onPick: (id: string) => void;
  onFree: () => void;
  onAdd: () => void;
  onCancelAdding: () => void;
  onDismissAdding: () => void;
};

/** The header: which model answers, what is known about it, a model that is being added, and the graphics memory. */
export function ModelBar({ status, selected, addButton, onPick, onFree, onAdd, onCancelAdding, onDismissAdding }: Props) {
  const { models, missing, adding } = status;
  const model = models.find(({ id }) => id === selected);
  const aboutId = useId();
  const off = whyOff(status, model) !== null;
  const select = useRef<HTMLSelectElement>(null);
  const choseHere = useRef(false);
  useLayoutEffect(() => { // switching it off took the keyboard's place away
    if (off) return;
    if (choseHere.current && document.activeElement === document.body) select.current?.focus();
    choseHere.current = false;
  }, [off]);

  function pick(id: string) {
    choseHere.current = true;
    onPick(id);
  }

  return (
    <div className={adding ? "model-bar is-adding" : "model-bar"}>
      <div className="model-picker">
        <label htmlFor="model-select">Model</label>
        {/* A new one when it goes off: a list that is open would stay open, and nothing else closes it. */}
        <select key={off ? "off" : "on"} id="model-select" className="field model-select" ref={select} value={model?.id ?? ""} disabled={off}
          aria-describedby={aboutId} onKeyDown={openList} onChange={(event) => pick(event.target.value)}>
          <option value="" disabled>Choose a model</option>
          {models.map(({ id, label }) => <option key={id} value={id}>{label}</option>)}
          {missing.map(({ id, label, reason }) => (
            <option key={id} value={id} disabled>{label} (not available: {reason})</option>
          ))}
        </select>
        <button type="button" className="button" ref={addButton} aria-haspopup="dialog" onClick={onAdd}>Add model</button>
      </div>
      <About id={aboutId} model={model} status={status} />
      {adding && <AddingNotice adding={adding} onCancel={onCancelAdding} onDismiss={onDismissAdding} />}
      <Memory status={status} onFree={onFree} />
    </div>
  );
}

/** On Windows a key on a closed dropdown changes it at once, which would load each model on the way. Here such a key
 * opens the list, and only a choice made in there counts. */
function openList(event: KeyboardEvent<HTMLSelectElement>) {
  const { key, target, currentTarget: list, altKey, ctrlKey, metaKey } = event;
  if (target !== list || altKey) return; // in the open list, or Alt+Down, which opens it anyway
  const letter = key.length === 1 && key !== " " && !ctrlKey && !metaKey;
  if (!letter && !/^(Arrow(Up|Down|Left|Right)|Page(Up|Down)|Home|End)$/.test(key)) return;
  event.preventDefault();
  try {
    list.showPicker();
  } catch { /* A browser that cannot: Space and a click still open the list. */ }
}

function About({ id, model, status }: { id: string; model: Model | undefined; status: Status }) {
  const off = whyOff(status, model);
  if (!model) {
    const nothing = status.models.length > 0 ? "No model loads until you choose one." : "No models are installed. Add one to start.";
    return <div id={id} className="model-about"><p className="muted">{off ?? nothing}</p></div>;
  }
  const filled = model.state === "loading" && model.estimate_s
    ? Math.min(95, Math.round((100 * (status.loading_for_s ?? 0)) / model.estimate_s)) : null;
  return (
    <div className="model-about">
      <div id={id}>
        <p className="muted">{role(model)}</p>
        <p className={model.state === "off" ? "sky" : "amber"}>{off ?? stateText(model, status)}</p>
      </div>
      {filled !== null && <Meter label={`Loading ${model.label}`} percent={filled} />}
      {model.note && <p className="model-note muted">{model.note}</p>}
    </div>
  );
}

function role(model: Model): string {
  const untested = model.basis === "untested" ? " (untested)" : "";
  const jobs = model.leans.map((job) => job.charAt(0).toLowerCase() + job.slice(1)).join(", ");
  return (jobs ? `Leans ${jobs}` : "No role yet") + untested;
}

/** The app does one load or reply at a time, so a choice that would be refused cannot be made. */
function whyOff(status: Status, model: Model | undefined): string | null {
  const atWork = status.models.find(({ state }) => state !== "off");
  if (status.loading || atWork?.state === "loading") {
    if (model && model.state === "loading") {
      return model.estimate_s === null ? "Loading, not timed yet" : `Loading, usually about ${count(model.estimate_s, "second")}`;
    }
    return `Off until ${atWork?.label ?? "the other model"} has loaded`;
  }
  if (status.running) {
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

function Memory({ status, onFree }: { status: Status; onFree: () => void }) {
  const { gpu } = status;
  const percent = gpu ? Math.round((100 * gpu.used_mb) / gpu.total_mb) : 0;
  const canFree = !status.running && !status.loading && status.models.some(({ state }) => state !== "off");
  return (
    <div className="memory">
      <span>Graphics memory: {gpu ? `${gigabytes(gpu.used_mb * MB)} of ${gigabytes(gpu.total_mb * MB)} GB` : "not available"}</span>
      {gpu && (
        <div className="meter" role="img" aria-label={`${percent} percent used`}>
          <div className="meter-fill" style={{ width: `${percent}%` }} />
        </div>
      )}
      <div className="memory-line">
        <span className="muted">Unloads after {count(status.idle_s / 60, "idle minute")}</span>
        <button type="button" className="button" disabled={!canFree} onClick={onFree}>Free the graphics card</button>
      </div>
    </div>
  );
}

const MB = 1024 ** 2;
