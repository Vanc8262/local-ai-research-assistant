import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { FakeStream, message } from "./fixtures";
import { useReply } from "./useReply";

beforeEach(() => {
  FakeStream.reset();
  localStorage.setItem("local-chat-page-key", "first");
  vi.stubGlobal("fetch", FakeStream.fetch);
  vi.useFakeTimers();
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  localStorage.clear();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const send = (id: number, kind: string, data: unknown) => { FakeStream.last.send(id, kind, data); return wait(); };

async function follow(first: string | null = "m1") {
  const onEnd = vi.fn();
  const onLost = vi.fn(async () => {});
  const hook = renderHook(({ id }) => useReply(id, { onEnd, onLost }), { initialProps: { id: first } });
  await wait();
  return { ...hook, onEnd, onLost };
}

test("joins the text and the thinking, and keeps the state", async () => {
  const { result } = await follow();
  expect(FakeStream.last.url).toBe("/api/messages/m1/events");
  expect(FakeStream.last.headers.get("X-Local-Chat-Page")).toBe("first");
  expect(result.current).toMatchObject({ state: "waiting", content: "", reasoning: "" });
  await send(1, "state", { state: "loading", model: "qwen", estimate_s: 16.6 });
  expect(result.current).toMatchObject({ state: "loading", estimate: 16.6 });
  await send(2, "state", { state: "writing", model: "qwen" });
  await send(3, "reasoning", { text: "Let me " });
  await send(4, "reasoning", { text: "think." });
  await send(5, "text", { text: "Hello " });
  await send(6, "text", { text: "you" });
  expect(result.current).toMatchObject({ state: "writing", content: "Hello you", reasoning: "Let me think." });
});

test("after a lost connection it continues, with nothing missing or twice", async () => {
  const { result, onLost } = await follow();
  await send(1, "text", { text: "one " });
  await send(2, "text", { text: "two " });
  FakeStream.last.drop();
  await wait(500);
  expect(FakeStream.all).toHaveLength(2);
  expect(FakeStream.last.headers.get("Last-Event-ID")).toBe("2");
  await send(2, "text", { text: "two " });
  await send(3, "text", { text: "three" });
  expect(result.current?.content).toBe("one two three");
  expect(onLost).not.toHaveBeenCalled();
});

test("the end hands over the finished message and closes", async () => {
  const { onEnd } = await follow();
  await send(1_000_000_001, "end", message("m1", "q1"));
  expect(onEnd.mock.calls).toEqual([[message("m1", "q1")]]);
  expect(FakeStream.last.closed).toBe(true);
  await wait(60_000);
  expect(FakeStream.all).toHaveLength(1);
});

test("a message that is gone is reported once and not asked for again", async () => {
  FakeStream.status = 404;
  const { onLost } = await follow();
  await wait(60_000);
  expect(onLost).toHaveBeenCalledTimes(1);
  expect(FakeStream.all).toHaveLength(1);
});

test("a signed-out page asks again only when another tab has signed in", async () => {
  FakeStream.status = 401;
  const { result, onLost } = await follow();
  await wait(60_000);
  window.dispatchEvent(new Event("storage")); // something else was stored
  await wait(60_000);
  expect(onLost).toHaveBeenCalledTimes(1);
  expect(FakeStream.all).toHaveLength(1);
  FakeStream.status = 200;
  localStorage.setItem("local-chat-page-key", "second");
  window.dispatchEvent(new Event("storage"));
  await wait();
  expect(FakeStream.last.headers.get("X-Local-Chat-Page")).toBe("second");
  await send(1, "text", { text: "one" });
  expect(result.current?.content).toBe("one");
});

test("another reply starts empty, and leaving closes the stream", async () => {
  const { result, rerender, unmount, onEnd } = await follow();
  await send(1, "text", { text: "old" });
  const old = FakeStream.last;
  rerender({ id: "m2" });
  await wait();
  expect(old.closed).toBe(true);
  expect(result.current).toMatchObject({ id: "m2", content: "" });
  unmount();
  expect(FakeStream.last.closed).toBe(true);
  await wait(60_000);
  expect(FakeStream.all).toHaveLength(2);
  expect(onEnd).not.toHaveBeenCalled();
});

test("no running reply opens no stream", async () => {
  expect((await follow(null)).result.current).toBeNull();
  expect(FakeStream.all).toHaveLength(0);
});
