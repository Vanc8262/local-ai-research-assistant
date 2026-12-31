import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { FakeStream } from "./fixtures";
import { eventParser, followStream, type StreamEvent } from "./stream";

const bytes = (text: string) => new TextEncoder().encode(text);

const STREAM = ": still here\n\nid: 1\nevent: text\ndata: {\"text\":\"Gr\u00fc\u00dfe \ud83d\ude42\"}\n\n"
  + ": still here\n\nid: 2\nevent: end\ndata: a: b\ndata:c\n\n";
const EVENTS = [{ id: 1, kind: "text", data: '{"text":"Gr\u00fc\u00dfe \ud83d\ude42"}' }, { id: 2, kind: "end", data: "a: b\nc" }];

test.each([["LF", STREAM], ["CRLF", STREAM.replaceAll("\n", "\r\n")]])("reads events cut at any byte, with %s", (_, text) => {
  const all = bytes(text);
  expect(eventParser()(all)).toEqual(EVENTS);
  for (let cut = 0; cut <= all.length; cut += 1) {
    const parse = eventParser();
    expect([...parse(all.slice(0, cut)), ...parse(all.slice(cut))]).toEqual(EVENTS);
  }
  const parse = eventParser();
  expect([...all].flatMap((byte) => parse(Uint8Array.of(byte)))).toEqual(EVENTS);
});

test("half an event is no event", () => {
  expect(eventParser()(bytes("id: 1\nevent: text\ndata: {}\n"))).toEqual([]);
  expect(eventParser()(bytes("id: 1\nevent: text\n\n"))).toEqual([]);
});

beforeEach(() => {
  vi.useFakeTimers();
  FakeStream.reset();
});
afterEach(() => {
  vi.useRealTimers();
  vi.restoreAllMocks();
});

const wait = (ms = 0) => vi.advanceTimersByTimeAsync(ms);

async function follow(connect?: (last: number | null, signal?: AbortSignal) => Promise<Response>) {
  const leaving = new AbortController();
  connect ??= (last, signal = leaving.signal) => FakeStream.fetch(`after ${last}`, { signal });
  const taken: StreamEvent[] = [];
  const state = { ending: null as string | null };
  followStream(connect, (event) => taken.push(event), leaving.signal).then((ending) => { state.ending = ending; });
  await wait();
  return { taken, state, leave: () => leaving.abort(), data: () => taken.map((event) => event.data).join(" ") };
}
const send = async (id: number, kind = "text", data: unknown = id) => { FakeStream.last.send(id, kind, data); await wait(); };
const asked = () => FakeStream.all.map((stream) => stream.url);

test("asks for what is missing, also when an event was cut off, and skips what came before", async () => {
  const { data, state } = await follow();
  await send(1);
  FakeStream.last.write("id: 2\nevent: text\ndata: 2"); // lost before it was whole
  await wait();
  FakeStream.last.drop();
  await wait(500);
  expect(asked()).toEqual(["after null", "after 1"]);
  await send(1);
  await send(2);
  await send(3, "end");
  expect(data()).toBe("1 2 3");
  expect(state.ending).toBe("end");
});

test("the pause grows up to 10 seconds, and starts again once something arrives", async () => {
  let up = false;
  const { state } = await follow((last) => (up ? FakeStream.fetch(`after ${last}`) : (FakeStream.fetch("down"), Promise.reject(new TypeError()))));
  for (const pause of [500, 1_000, 2_000, 4_000, 8_000, 10_000, 10_000]) {
    const before = FakeStream.all.length;
    await wait(pause - 1);
    expect(FakeStream.all).toHaveLength(before);
    up = FakeStream.all.length === 7;
    await wait(1);
    expect(FakeStream.all).toHaveLength(before + 1);
  }
  await send(1);
  FakeStream.last.drop();
  await wait(500);
  expect(FakeStream.last.url).toBe("after 1");
  expect(state.ending).toBeNull();
});

test("a stream that closes without its end is asked again, and so is a failing app", async () => {
  const { data, state } = await follow();
  await send(1);
  FakeStream.status = 500;
  FakeStream.last.finish();
  await wait(500);
  FakeStream.status = 200;
  await wait(1_000);
  expect(asked()).toEqual(["after null", "after 1", "after 1"]);
  FakeStream.last.finish(); // still not saved, and nothing new: the pause goes on growing
  await wait(1_999);
  expect(FakeStream.all).toHaveLength(3);
  await wait(1);
  await send(1_000_000_001, "end", "saved");
  expect(data()).toBe('1 "saved"');
  expect(state.ending).toBe("end");
});

test.each([[401, "signed_out"], [404, "gone"]])("stops for good on %i", async (status, ending) => {
  FakeStream.status = status;
  const { state } = await follow();
  expect(state.ending).toBe(ending);
  await wait(60_000);
  expect(FakeStream.all).toHaveLength(1);
});

test("stops for good after the end, and closes the connection", async () => {
  const { taken } = await follow();
  FakeStream.last.write("id: 1\nevent: end\ndata: 1\n\nid: 2\nevent: text\ndata: 2\n\n");
  await wait(60_000);
  expect(taken).toHaveLength(1);
  expect(FakeStream.last.closed).toBe(true);
  expect(FakeStream.all).toHaveLength(1);
});

test.each(["while it reads", "during the pause"])("stops for good when the caller leaves %s", async (when) => {
  const { leave, state } = await follow();
  if (when === "during the pause") {
    FakeStream.last.drop();
    await wait(100);
  }
  leave();
  await wait();
  expect(state.ending).toBe("left");
  await wait(60_000);
  expect(FakeStream.all).toHaveLength(1);
});

// -- a connection that died without a word, as after a phone has slept

const show = async (state: "visible" | "hidden") => {
  vi.spyOn(document, "visibilityState", "get").mockReturnValue(state);
  document.dispatchEvent(new Event("visibilitychange"));
  await wait();
};

test("a stream that has been silent for longer than the app ever is, is opened again", async () => {
  const { data } = await follow();
  await send(1);
  for (let beat = 0; beat < 4; beat += 1) {
    await wait(15_000);
    FakeStream.last.write(": still here\n\n");
  }
  expect(FakeStream.all).toHaveLength(1);
  await wait(50_000);
  expect(asked().slice(0, 2)).toEqual(["after null", "after 1"]);
  expect(FakeStream.all[0].closed).toBe(true);
  await send(2, "end");
  expect(data()).toBe("1 2");
});

test("a page that comes back into view after an hour connects again at once", async () => {
  await follow();
  await send(1);
  vi.setSystemTime(Date.now() + 3_600_000); // no timer ran meanwhile
  await show("visible");
  await wait(500);
  expect(asked()).toEqual(["after null", "after 1"]);
});

test("a short look away leaves a working stream alone, and ends a pause", async () => {
  await follow();
  await send(1);
  await wait(5_000);
  await show("visible");
  await wait(1_000);
  expect(FakeStream.all).toHaveLength(1);
  FakeStream.last.drop();
  await wait();
  await show("visible");
  expect(FakeStream.all).toHaveLength(2);
});

test("an attempt that gets no answer at all is given up too", async () => {
  const signals: AbortSignal[] = [];
  await follow((_, signal) => { signals.push(signal!); return new Promise((_, reject) => signal!.addEventListener("abort", reject)); });
  await wait(50_000);
  expect(signals.map(({ aborted }) => aborted)).toEqual([true, false]);
});
