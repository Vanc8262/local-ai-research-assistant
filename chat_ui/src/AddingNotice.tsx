import { progress } from "./format";
import { Meter } from "./Meter";
import { isAdding, isRestarting } from "./states";
import type { Adding } from "./types";

type Props = { adding: Adding; onCancel: () => void; onDismiss: () => void };

/** The model that is being added, or how that ended. It comes from the app's status, so a refresh keeps it. */
export function AddingNotice({ adding, onCancel, onDismiss }: Props) {
  const { state, done_bytes, total_bytes } = adding;
  const running = isAdding(adding);
  const text = says(adding);
  const measured = running && state !== "starting" && total_bytes > 0;
  return (
    <div className={measured ? "adding" : "adding is-wide"}>
      <div className="adding-about">
        <p>
          {/* Without the numbers, which a screen reader would read out each second. */}
          <span role="status" className={running ? "amber" : undefined}>{text}</span>
          {measured && <>{" "}<span className="adding-size muted">{progress(done_bytes, total_bytes)}</span></>}
        </p>
        {measured && <Meter label={text} percent={Math.min(100, Math.floor((100 * done_bytes) / total_bytes))} />}
      </div>
      {/* One button, so the keyboard keeps its place. */}
      {(!running || adding.can_cancel) && (
        <button type="button" className="button" onClick={running ? onCancel : onDismiss}>{running ? "Cancel" : "Dismiss"}</button>
      )}
    </div>
  );
}

const DOING = { copying: "Copying", downloading: "Downloading", checking: "Checking" };

function says(adding: Adding): string {
  const { label, state, message, stored } = adding;
  if (state === "done") return `${label} is ready to choose.`;
  if (state === "failed" || state === "cancelled") { // the app's own words say what became of it
    return message || (stored ? `${label} is in your vault, but cannot be used yet.` : `${label} was not added.`);
  }
  const doing = state === "starting" ? `Putting ${label} in the list` : `${DOING[state]} ${label}`;
  if (isRestarting(adding)) return [`${doing}.`, message, "This step cannot be cancelled."].filter(Boolean).join(" ");
  return message ? `${doing}. ${message}` : doing;
}
