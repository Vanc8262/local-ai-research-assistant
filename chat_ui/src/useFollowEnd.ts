import { type RefObject, useCallback, useEffect, useLayoutEffect, useRef } from "react";

const NEAR = 40;

/** Keeps the newest text in view, but only while the view is already at the bottom.
 *
 * `area` holds one element with the messages. In a wide window the area scrolls; in a narrow one the page
 * does, and `box` sticks to the bottom of the window. While `held`, the view stays where it is. `follow` turns
 * following on or off. `rest` ends it and shows an element from its start, unless the view was not following.
 *
 * An element marked `data-end` stands below the end: it is read by scrolling on into it, so the view follows only up
 * to its top, and a view that has gone past is left where it is.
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
    const mark = () => inner.querySelector("[data-end]");
    /** How far the end is below the view. */
    const below = (end = mark()) => {
      const edge = () => (scrolls() ? outer.getBoundingClientRect().bottom : box.current?.getBoundingClientRect().top ?? 0);
      if (end) return end.getBoundingClientRect().top - edge();
      return scrolls() ? outer.scrollHeight - outer.scrollTop - outer.clientHeight : inner.getBoundingClientRect().bottom - edge();
    };
    let last = top();

    function notice() {
      const now = top();
      const end = mark();
      const gap = below(end);
      if (end && gap <= -NEAR) following.current = false; // past the end, reading what stands below it
      else if (gap < NEAR) following.current = true;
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
      const end = mark();
      const gap = below(end);
      // With a mark also up, as after a question sent from down there.
      if (scrolls()) outer!.scrollTop = end ? outer!.scrollTop + gap : outer!.scrollHeight;
      else if (end || gap > 0) window.scrollBy(0, gap);
      last = top(); // its own move is not one of the person's, also when it is up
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

  const rest = useCallback((element: HTMLElement) => {
    if (!following.current) return;
    following.current = false;
    element.scrollIntoView?.({ block: "start" });
  }, []);

  return { follow, rest };
}
