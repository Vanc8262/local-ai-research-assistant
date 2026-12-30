import { useSyncExternalStore } from "react";

const QUERY = "(max-width: 899px)"; // the same width as in theme.css

const query = () => window.matchMedia?.(QUERY); // jsdom has none

function watch(changed: () => void) {
  const list = query();
  list?.addEventListener("change", changed);
  return () => list?.removeEventListener("change", changed);
}

/** Whether the page is one column. The order of its parts then differs, for the keyboard too. */
export const useNarrow = () => useSyncExternalStore(watch, () => query()?.matches ?? false);
