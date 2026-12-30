import { useId, useRef, useState } from "react";
import type { MissingModel, Model, Status } from "./types";

const IN_BAR = 3;

type Props = {
  status: Status;
  selected: string | null;
  onPick: (id: string) => void;
  onFree: () => void;
};

/** The model picker: what each model is good for, whether it is loaded and how long a switch takes. */
export function ModelBar({ status, selected, onPick, onFree }: Props) {
  const [open, setOpen] = useState(false);
  const moreButton = useRef<HTMLButtonElement>(null);
  const moreId = useId();
  const inBar = mostUseful(status.models, selected);
  const rest = status.models.filter((model) => !inBar.includes(model));

  const card = (model: Model, pick = onPick) => (
    <ModelCard key={model.id} model={model} status={status} pressed={model.id === selected} onPick={pick} />
  );

  function pickFromMore(id: string) {
    setOpen(false);
    moreButton.current?.focus(); // the pressed card moves into the bar, which would drop the keyboard's place
    onPick(id);
  }

  return (
    <div className="model-bar">
      {inBar.map((model) => card(model))}
      {status.models.length === 0 && <p className="model-bar-empty">No models are installed.</p>}
      {(rest.length > 0 || status.missing.length > 0) && (
        <button type="button" className="button model-bar-more" ref={moreButton} aria-expanded={open}
          aria-controls={open ? moreId : undefined} onClick={() => setOpen(!open)}>
          More models
        </button>
      )}
      {open && (
        <div id={moreId} className="more-models">
          {rest.map((model) => card(model, pickFromMore))}
          {status.missing.map((model) => <MissingCard key={model.id} model={model} />)}
        </div>
      )}
      <Memory status={status} onFree={onFree} />
    </div>
  );
}

/** The loaded model, the selected one, then the most recently used, kept in the order the app lists them. */
function mostUseful(models: Model[], selected: string | null): Model[] {
  const rank = (model: Model) => (model.state !== "off" ? 2 : model.id === selected ? 1 : 0);
  const recent = (a: Model, b: Model) => (b.last_used ?? "").localeCompare(a.last_used ?? "");
  const chosen = [...models].sort((a, b) => rank(b) - rank(a) || recent(a, b)).slice(0, IN_BAR);
  return models.filter((model) => chosen.includes(model));
}

type CardProps = { model: Model; status: Status; pressed: boolean; onPick: (id: string) => void };

function ModelCard({ model, status, pressed, onPick }: CardProps) {
  const noteId = useId();
  const off = whyOff(model, status, pressed);
  const loading = model.state === "loading";
  const filled = loading && model.estimate_s
    ? Math.min(95, Math.round((100 * (status.loading_for_s ?? 0)) / model.estimate_s)) : null;
  const tone = off ? "muted" : model.state === "off" ? "sky" : "amber";
  return (
    <div className="model-card">
      <button type="button" className={filled === null ? "model-card-button" : "model-card-button is-filling"}
        aria-pressed={pressed} aria-describedby={model.note ? noteId : undefined} title={model.note || undefined}
        disabled={off !== null} onClick={() => onPick(model.id)}>
        <strong className="model-card-name">{model.label}</strong>{" "}
        <span className="muted">{role(model)}</span>{" "}
        <span className={tone}>{off ?? stateText(model, status)}</span>
      </button>
      {model.note && <span id={noteId} hidden>{model.note}</span>}
      {filled !== null && (
        <div className="meter model-card-meter" role="progressbar" aria-label={`Loading ${model.label}`}
          aria-valuemin={0} aria-valuemax={100} aria-valuenow={filled}>
          <div className="meter-fill" style={{ width: `${filled}%` }} />
        </div>
      )}
    </div>
  );
}

function role(model: Model): string {
  const untested = model.basis === "untested" ? " (untested)" : "";
  const jobs = model.leans.map((job) => job.charAt(0).toLowerCase() + job.slice(1)).join(", ");
  return (jobs ? `Leans ${jobs}` : "No role yet") + untested;
}

function stateText(model: Model, status: Status): string {
  const seconds = model.estimate_s === null ? null : count(model.estimate_s, "second");
  if (model.state === "ready") return "Loaded and ready";
  if (model.state === "loading") return seconds ? `Loading, usually about ${seconds}` : "Loading, not timed yet";
  if (!isLoaded(status)) return "Loads when you send";
  return seconds ? `About ${seconds} to switch` : "Switch not timed yet";
}

/** The app does one load or reply at a time, so a pick that would be refused is off and says why. */
function whyOff(model: Model, status: Status, pressed: boolean): string | null {
  if (status.running) return pressed ? null : "Off until this answer ends";
  if (!status.loading || status.loading === model.id) return null;
  const loading = status.models.find((other) => other.id === status.loading);
  return `Off until ${loading?.label ?? "the other model"} has loaded`;
}

function MissingCard({ model }: { model: MissingModel }) {
  return (
    <div className="missing-card">
      <strong className="model-card-name">{model.label}</strong>
      <span className="muted">Not available: {model.reason}</span>
    </div>
  );
}

function Memory({ status, onFree }: { status: Status; onFree: () => void }) {
  const { gpu } = status;
  const percent = gpu ? Math.round((100 * gpu.used_mb) / gpu.total_mb) : 0;
  const canFree = !status.running && !status.loading && isLoaded(status);
  return (
    <div className="memory">
      <span>Graphics memory: {gpu ? `${gigabytes(gpu.used_mb)} of ${gigabytes(gpu.total_mb)} GB` : "not available"}</span>
      {gpu && (
        <div className="meter" role="img" aria-label={`${percent} percent used`}>
          <div className="meter-fill" style={{ width: `${percent}%` }} />
        </div>
      )}
      <span className="muted">Unloads after {count(status.idle_s / 60, "idle minute")}</span>
      <button type="button" className="button" disabled={!canFree} onClick={onFree}>Free the graphics card</button>
    </div>
  );
}

const isLoaded = (status: Status) => status.models.some((model) => model.state !== "off");
const gigabytes = (mb: number) => String(Number((mb / 1024).toFixed(1)));

/** "1 second", "17 seconds": rounded, and never 0. */
function count(amount: number, unit: string): string {
  const whole = Math.max(1, Math.round(amount));
  return `${whole} ${unit}${whole === 1 ? "" : "s"}`;
}
