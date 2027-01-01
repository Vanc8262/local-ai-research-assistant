import { type RefObject, useCallback, useEffect, useLayoutEffect, useRef } from "react";

const NEAR = 40;

/** Keeps the newest text in view, but only while the view is already at the bottom.
 *
 * `area` holds one element with the messages. In a wide window the area scrolls; in a narrow one the page
 * does, and `box` sticks to the bottom of the window. While `held`, the view stays where it is. `follow` turns
 * following on or off. `rest` ends it for what is to be read from its start, and does nothing while the view is not
 * following: it shows the element at the top, or keeps it just below the view.
 */
export function useFollowEnd(area: RefObject<HTMLElement | null>, box: RefObject<HTMLElement | null>, held: boolean) {
  const following = useRef(true);
  const holding = useRef(held);
  useLayoutEffect(() => { holding.current = held; }); // before the new sizes are noticed
  const goToEnd = useRef(() => {});

  useEffect(() => {
    const outer = area.current;
    const inner = outer?.firstElementChild;
    if (!outer || !inner || typeof ResizeObserver === "undefined") return;
    const scrolls = () => getComputedStyle(outer).overflowY === "auto";
    const top = () => (scrolls() ? outer.scrollTop : window.scrollY);
    const below = () => (scrolls() ? outer.scrollHeight - outer.scrollTop - outer.clientHeight
      : inner.getBoundingClientRect().bottom - (box.current?.getBoundingClientRect().top ?? 0));
    let last = top();

    function notice() {
      const now = top();
      if (below() < NEAR) following.current = true;
      else if (now < last) following.current = false; // only a move up: new text also makes the end further away
      last = now;
    }
    let watched: HTMLElement | null = null;
    function follow() {
      if (box.current && box.current !== watched) { // it comes later than the messages, and grows with a refusal
        watched = box.current;
        sizes.observe(watched);
      }
      if (!following.current || holding.current) return;
      if (scrolls()) outer!.scrollTop = outer!.scrollHeight;
      else if (below() > 0) window.scrollBy(0, below());
    }
    function letGo(event: Event) { // what opens is read from its start
      if ((event.target as Element).closest("summary, .source, .source-number")) following.current = false;
    }

    goToEnd.current = follow;
    const sizes = new ResizeObserver(follow);
    sizes.observe(outer);
    sizes.observe(inner);
    const covered = () => requestAnimationFrame(follow); // an on-screen keyboard moves the box: see keyboardRoom.ts
    window.visualViewport?.addEventListener("resize", covered);
    window.addEventListener("scroll", notice, true);
    inner.addEventListener("click", letGo);
    return () => {
      sizes.disconnect();
      window.visualViewport?.removeEventListener("resize", covered);
      window.removeEventListener("scroll", notice, true);
      inner.removeEventListener("click", letGo);
    };
  }, [area, box]);

  const follow = useCallback((on: boolean) => {
    following.current = on;
    if (on) goToEnd.current();
  }, []);

  const rest = useCallback((element: HTMLElement, where: "top" | "below") => {
    if (!following.current) return;
    following.current = false;
    if (where === "top") return element.scrollIntoView?.({ block: "start" });
    const outer = area.current!;
    const { top } = element.getBoundingClientRect();
    if (getComputedStyle(outer).overflowY === "auto") outer.scrollTop += top - outer.getBoundingClientRect().bottom;
    else window.scrollBy(0, top - (box.current?.getBoundingClientRect().top ?? window.innerHeight));
  }, [area, box]);

  return { follow, rest };
}
