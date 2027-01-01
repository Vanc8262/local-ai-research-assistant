import { type KeyboardEvent, type RefObject, useLayoutEffect, useRef } from "react";
import { thePC, usable } from "./google";
import { ROLE_ID, STATE_ID, whyOff } from "./ModelState";
import type { Status } from "./types";

type Props = {
  status: Status | null; // the last one known
  offline: boolean; // it may not be true any more
  selected: string | null;
  inPublicProject?: boolean; // only there are Google's models offered
  isPublic?: boolean; // the chat for the next question: in a private one they are off
  answering?: string | null; // the model of the answer that runs in the open chat
  addButton: RefObject<HTMLButtonElement | null>;
  onPick: (id: string) => void;
  onAdd: (() => void) | null; // null on a phone or laptop
};

/** In the message box: which model answers, and the way to add one. */
export function ModelPicker({ status, offline, selected, inPublicProject = false, isPublic = false, answering = null, addButton,
  onPick, onAdd }: Props) {
  const { models, missing, cloud } = status ?? { models: [], missing: [], cloud: [] };
  const model = usable(status, selected, isPublic);
  const off = status === null || offline || whyOff(status, model, answering) !== null;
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
    <>
      {/* A new one when it goes off: a list that is open would stay open, and nothing else closes it. */}
      <select key={off ? "off" : "on"} id="model-select" className="field dropdown model-select" ref={select} value={model?.id ?? ""}
        disabled={off} aria-label="Model" aria-describedby={`${ROLE_ID} ${STATE_ID}`} title={model?.label} onKeyDown={openList}
        onChange={(event) => pick(event.target.value)}>
        <option value="" disabled>Choose a model</option>
        <optgroup label={`On ${thePC()}`}>
          {models.map(({ id, label }) => <option key={id} value={id}>{label}</option>)}
          {missing.map(({ id, label, reason }) => (
            <option key={id} value={id} disabled>{label} (not available: {reason})</option>
          ))}
        </optgroup>
        {inPublicProject && cloud.length > 0 && (
          <optgroup label="Google, free">
            {cloud.map(({ id, label, ready }) => (
              <option key={id} value={id} disabled={!isPublic || !ready}>
                {label}{!isPublic ? " (not in a private chat)"
                  : !ready && " (not ready: set GEMINI_API_KEY on the desktop, then start the chat again)"}
              </option>
            ))}
          </optgroup>
        )}
      </select>
      {onAdd && (
        <button type="button" className="button is-inside" ref={addButton} aria-haspopup="dialog" onClick={onAdd}>Add model</button>
      )}
    </>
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
