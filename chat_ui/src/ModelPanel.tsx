import { count, gigabytes } from "./format";
import { type Answerer, isGoogle } from "./google";
import { ROLE_ID } from "./ModelState";
import { isIdle } from "./states";
import type { Model, Status } from "./types";

type Props = {
  model: Answerer | undefined; // the chosen one
  status: Status | null; // null while the app cannot be reached: an old number would be wrong
  onFree: () => void;
};

/** At the side: what is known about the chosen model, and the graphics memory. */
export function ModelPanel({ model, status, onFree }: Props) {
  return (
    <>
      {model && (
        <section className="model-about" aria-labelledby="model-about">
          <h2 id="model-about" className="app-side-heading">Model</h2>
          <p><strong>{model.label}</strong></p>
          <p id={ROLE_ID}>{isGoogle(model) ? "Runs on Google's servers" : role(model)}</p>
          {model.note && <p className="muted">{model.note}</p>}
        </section>
      )}
      {status && !(model && isGoogle(model)) && <Memory status={status} onFree={onFree} />}
    </>
  );
}

function role(model: Model): string {
  const untested = model.basis === "untested" ? " (untested)" : "";
  const jobs = model.leans.map((job) => job.charAt(0).toLowerCase() + job.slice(1)).join(", ");
  return (jobs ? `Leans ${jobs}` : "No role yet") + untested;
}

function Memory({ status, onFree }: { status: Status; onFree: () => void }) {
  const { gpu } = status;
  const percent = gpu ? Math.round((100 * gpu.used_mb) / gpu.total_mb) : 0;
  const canFree = isIdle(status) && status.models.some(({ state }) => state !== "off");
  return (
    <div className="memory">
      <span>Graphics memory: {gpu ? `${gigabytes(gpu.used_mb * MB)} of ${gigabytes(gpu.total_mb * MB)} GB` : "not available"}</span>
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

const MB = 1024 ** 2;
