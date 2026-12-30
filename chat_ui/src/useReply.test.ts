import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { FakeSource, message } from "./fixtures";
import { useReply } from "./useReply";

beforeEach(() => {
  FakeSource.all = [];
  vi.stubGlobal("EventSource", FakeSource);
  vi.useFakeTimers();
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

function follow(first: string | null = "m1") {
  const onEnd = vi.fn();
  const onLost = vi.fn(async () => {});
  const hook = renderHook(({ id }) => useReply(id, { onEnd, onLost }), { initialProps: { id: first } });
  return { ...hook, onEnd, onLost };
}
const send = (seq: number, kind: string, data: unknown) => act(() => FakeSource.last.send(seq, kind, data));

test("joins the text and the thinking, and keeps the state", () => {
  const { result } = follow();
  expect(FakeSource.last.url).toBe("/api/messages/m1/events");
  expect(result.current).toMatchObject({ state: "waiting", content: "", reasoning: "" });
  send(1, "state", { state: "loading", model: "qwen", estimate_s: 16.6 });
  expect(result.current).toMatchObject({ state: "loading", estimate: 16.6 });
  send(2, "state", { state: "writing", model: "qwen" });
  send(3, "reasoning", { text: "Let me " });
  send(4, "reasoning", { text: "think." });
  send(5, "text", { text: "Hello " });
  send(6, "text", { text: "you" });
  expect(result.current).toMatchObject({ state: "writing", content: "Hello you", reasoning: "Let me think." });
});

test("a repeated number is ignored", () => {
  const { result } = follow();
  send(1, "text", { text: "one " });
  send(2, "text", { text: "two " });
  send(1, "text", { text: "one " });
  send(2, "text", { text: "two " });
  send(3, "text", { text: "three" });
  expect(result.current?.content).toBe("one two three");
});

test("after a drop it continues without a gap", () => {
  const { result, onLost } = follow();
  send(1, "text", { text: "one " });
  act(() => FakeSource.last.fail(false));
  expect(onLost).not.toHaveBeenCalled();
  send(2, "text", { text: "two" });
  expect(result.current?.content).toBe("one two");
  expect(FakeSource.all).toHaveLength(1); // the same one: the browser names the last number it saw
});

test("the end hands over the finished message and closes", () => {
  const { onEnd } = follow();
  send(1_000_000_001, "end", message("m1", "q1"));
  expect(onEnd.mock.calls).toEqual([[message("m1", "q1")]]);
  expect(FakeSource.last.readyState).toBe(2);
});

test("a refused stream asks why, and is followed again from the start", async () => {
  const { result, onLost } = follow();
  send(1, "text", { text: "one " });
  await act(async () => FakeSource.last.fail(true));
  expect(onLost).toHaveBeenCalledTimes(1);
  expect(FakeSource.all).toHaveLength(1);
  await act(() => vi.advanceTimersByTimeAsync(3_000));
  expect(FakeSource.all).toHaveLength(2);
  send(1, "text", { text: "one " });
  expect(result.current?.content).toBe("one ");
});

test("another reply starts empty, and leaving closes the stream", async () => {
  const { result, rerender, unmount, onEnd } = follow();
  send(1, "text", { text: "old" });
  const old = FakeSource.last;
  rerender({ id: "m2" });
  expect(old.readyState).toBe(2);
  expect(result.current).toMatchObject({ id: "m2", content: "" });
  act(() => old.send(2, "end", message("m1", "q1")));
  expect(onEnd).not.toHaveBeenCalled();
  unmount();
  expect(FakeSource.last.readyState).toBe(2);
  await act(() => vi.advanceTimersByTimeAsync(10_000));
  expect(FakeSource.all).toHaveLength(2);
});

test("no running reply opens no stream", () => {
  expect(follow(null).result.current).toBeNull();
  expect(FakeSource.all).toHaveLength(0);
});
