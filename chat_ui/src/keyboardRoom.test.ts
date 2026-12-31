import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { useKeyboardRoom } from "./keyboardRoom";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("the on-screen keyboard's height is known to the styles, but zooming in is no keyboard", () => {
  const view = Object.assign(new EventTarget(), { height: window.innerHeight, offsetTop: 0, scale: 1 });
  vi.stubGlobal("visualViewport", view);
  const room = () => document.documentElement.style.getPropertyValue("--keyboard");
  const change = (what: Partial<typeof view>) => act(() => { Object.assign(view, what); view.dispatchEvent(new Event("resize")); });
  const { unmount } = renderHook(useKeyboardRoom);
  expect(room()).toBe("0px");
  change({ height: window.innerHeight - 300 });
  expect(room()).toBe("300px");
  change({ offsetTop: 100 }); // the browser moved the page up by itself
  expect(room()).toBe("200px");
  change({ scale: 2 });
  expect(room()).toBe("0px");
  unmount();
  expect(room()).toBe("");
});
