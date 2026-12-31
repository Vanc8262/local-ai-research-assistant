/** Calls `woke` when the page comes back into view or online: a phone that slept ran no timers. Returns what ends it. */
export function onWake(woke: () => void): () => void {
  const seen = () => { if (document.visibilityState === "visible") woke(); };
  document.addEventListener("visibilitychange", seen);
  window.addEventListener("online", woke);
  return () => {
    document.removeEventListener("visibilitychange", seen);
    window.removeEventListener("online", woke);
  };
}
