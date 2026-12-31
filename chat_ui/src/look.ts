import { useSyncExternalStore } from "react";

export type LookChoice = "light" | "dark" | "device";

declare global {
  interface Window {
    /** What public/look.js made before the page was drawn. All rules about the look are in there. */
    localLook?: { choice: () => LookChoice; choose: (value: LookChoice) => void; follow: (changed: () => void) => () => void };
  }
}

const follow = (changed: () => void) => window.localLook?.follow(changed) ?? (() => {});

/** The chosen look, also when another window changes it. Null when look.js did not load: the page is then light. */
export const useLook = () => useSyncExternalStore(follow, () => window.localLook?.choice() ?? null);
