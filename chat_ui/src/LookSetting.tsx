import { type LookChoice, useLook } from "./look";

/** Light or dark, for this browser. */
export function LookSetting() {
  const look = useLook();
  if (look === null) return null;
  return (
    <div className="look-setting">
      <label htmlFor="look-select">Look</label>
      <select id="look-select" className="field dropdown" value={look}
        onChange={(event) => window.localLook!.choose(event.target.value as LookChoice)}>
        <option value="light">Light</option>
        <option value="dark">Dark</option>
        <option value="device">Same as this device</option>
      </select>
    </div>
  );
}
