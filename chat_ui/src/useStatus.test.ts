import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { adding, status } from "./fixtures";
import { isOutside } from "./outside";
import type { Status } from "./types";
import { useStatus } from "./useStatus";

vi.mock("./outside", () => ({ isOutside: vi.fn(() => false) }));
beforeEach(() => vi.useFakeTimers());
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.restoreAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));

test("each request may take 10 seconds", async () => {
  const limit = new AbortController().signal;
  const timeout = vi.spyOn(AbortSignal, "timeout").mockReturnValue(limit);
  const getStatus = vi.spyOn(api, "getStatus").mockResolvedValue(status());
  renderHook(useStatus);
  await wait();
  expect(timeout.mock.calls).toEqual([[10_000]]);
  expect(getStatus.mock.calls).toEqual([[limit]]);
});

test("polling stops when the page closes", async () => {
  const getStatus = vi.spyOn(api, "getStatus").mockResolvedValue(status());
  const { unmount } = renderHook(useStatus);
  await wait(10_000);
  expect(getStatus).toHaveBeenCalledTimes(2);
  unmount();
  await wait(60_000);
  expect(getStatus).toHaveBeenCalledTimes(2);
});

test("a late answer is dropped, and starts no second round", async () => {
  const answers: ((found: Status) => void)[] = [];
  const getStatus = vi.spyOn(api, "getStatus").mockImplementation(() => new Promise((resolve) => { answers.push(resolve); }));
  const { result } = renderHook(useStatus);
  act(() => result.current.refresh());
  await act(async () => answers[1](status({ idle_s: 2 })));
  await act(async () => answers[0](status({ idle_s: 1 })));
  expect(result.current.status?.idle_s).toBe(2);
  await wait(10_000);
  expect(getStatus).toHaveBeenCalledTimes(3);
});

test.each([["downloading", 4], ["starting", 4], ["done", 1], ["failed", 1]] as const)(
  "while a model is added it asks every second: %s", async (state, times) => {
    const getStatus = vi.spyOn(api, "getStatus").mockResolvedValue(status({ adding: adding({ state }) }));
    renderHook(useStatus);
    await wait(3_000);
    expect(getStatus).toHaveBeenCalledTimes(times);
  });

test("a page that comes back into view, or online, asks at once", async () => {
  const getStatus = vi.spyOn(api, "getStatus").mockResolvedValue(status());
  const { unmount } = renderHook(useStatus);
  await wait();
  act(() => { document.dispatchEvent(new Event("visibilitychange")); });
  await wait();
  expect(getStatus).toHaveBeenCalledTimes(2);
  act(() => { window.dispatchEvent(new Event("online")); });
  await wait();
  expect(getStatus).toHaveBeenCalledTimes(3);
  vi.spyOn(document, "visibilityState", "get").mockReturnValue("hidden");
  act(() => { document.dispatchEvent(new Event("visibilitychange")); });
  await wait();
  expect(getStatus).toHaveBeenCalledTimes(3);
  unmount();
  window.dispatchEvent(new Event("online"));
  expect(getStatus).toHaveBeenCalledTimes(3);
});

test("a phone or laptop looks for a lost desktop every 3 seconds", async () => {
  vi.mocked(isOutside).mockReturnValue(true);
  const getStatus = vi.spyOn(api, "getStatus").mockRejectedValue(new api.ApiError("offline", "Can't reach it.", 0));
  renderHook(useStatus);
  await wait(9_000);
  expect(getStatus).toHaveBeenCalledTimes(4);
  vi.mocked(isOutside).mockReturnValue(false);
});
