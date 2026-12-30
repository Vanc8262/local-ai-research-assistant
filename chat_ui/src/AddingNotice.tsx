import { Meter } from "./Meter";
import { isAdding } from "./states";
import type { Adding } from "./types";

type Props = { adding: Adding; onCancel: () => void; onDismiss: () => void };

/** The model that is being added, or how that ended. It comes from the app's status, so a refresh keeps it. */
export function AddingNotice({ adding, onCancel, onDismiss }: Props) {
  const { state, done_bytes, total_bytes } = adding;
  const running = isAdding(adding);
  const text = says(adding);
  const measured = running && state !== "starting" && total_bytes > 0;
  return (
    <div className="adding">
      <div className="adding-about">
        <p>
          {/* Without the numbers, which a screen reader would read out each second. */}
          <span role="status" className={running ? "amber" : undefined}>{text}</span>
          {measured && <>{" "}<span className="adding-size muted">{oneDecimal(done_bytes)} of {oneDecimal(total_bytes)} GB</span></>}
        </p>
        {measured && <Meter label={text} percent={Math.min(100, Math.floor((100 * done_bytes) / total_bytes))} />}
      </div>
      {/* One button, so the keyboard keeps its place. The last step is short and cannot be undone. */}
      {state !== "starting" && (
        <button type="button" className="button" onClick={running ? onCancel : onDismiss}>{running ? "Cancel" : "Dismiss"}</button>
      )}
    </div>
  );
}

function says({ label, state, message }: Adding): string {
  if (state === "copying") return `Copying ${label}`;
  if (state === "downloading") return `Downloading ${label}`;
  if (state === "checking") return `Checking ${label}`;
  if (state === "starting") return `Putting ${label} in the list`;
  if (state === "done") return `${label} is ready to choose.`;
  return `${label} was not added. ${state === "cancelled" ? "You cancelled it." : message}`.trim();
}

const oneDecimal = (bytes: number) => (bytes / 1024 ** 3).toFixed(1); // always one, so the text does not jump
