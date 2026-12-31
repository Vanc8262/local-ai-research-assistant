import { useEffect } from "react";

/** Keeps --keyboard in theme.css at the height that an on-screen keyboard covers. An iPhone lays its keyboard over the page;
 * where the page gets smaller instead (interactive-widget in index.html) this stays 0. */
export function useKeyboardRoom() {
  useEffect(() => {
    const view = window.visualViewport;
    if (!view) return;
    const { style } = document.documentElement;
    function measure() {
      const covered = view!.scale > 1.01 ? 0 : window.innerHeight - view!.height - view!.offsetTop; // zoomed in: no keyboard
      style.setProperty("--keyboard", `${Math.max(0, Math.round(covered))}px`);
    }
    measure();
    view.addEventListener("resize", measure);
    view.addEventListener("scroll", measure);
    return () => {
      view.removeEventListener("resize", measure);
      view.removeEventListener("scroll", measure);
      style.removeProperty("--keyboard");
    };
  }, []);
}
