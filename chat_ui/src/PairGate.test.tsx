/* The page on a phone or laptop, against a stand-in for the desktop. Everything but the network is real. */
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";
import { chat, FakeStream, message, openChat, question, status } from "./fixtures";
import { isInstalled } from "./outside";

vi.mock("./outside", async (original) => ({ ...await original<typeof import("./outside")>(), isOutside: () => true,
  isInstalled: vi.fn(() => false), deviceName: () => "iPhone" }));

const NAME = "local-chat-page-key";
const CANT_REACH = "Can't reach your desktop. It may be off or asleep, or Tailscale may be off on this device.";
const REMOVED = "This device is not paired any more. Pair it again with a new code from your desktop.";
const running = [question("q", null), message("a", "q", { state: "writing", content: "" })];

/** The desktop as a phone finds it. */
let desk: { key: string | null; cookie: boolean; up: boolean; open: boolean; code: string | null; tries: number;
  asked: string[]; paired: { code: string; name: string }[] };

const reply = (code: number, body: unknown) => new Response(JSON.stringify(body), { status: code, headers: { "Content-Type": "application/json" } });

async function answer(path: string, options: RequestInit = {}): Promise<Response> {
  desk.asked.push(`${options.method ?? "GET"} ${path}`);
  if (!desk.up) throw new TypeError("Failed to fetch");
  if (!desk.open) return reply(403, { code: "refused", message: "The app only answers its own page." });
  if (path === "/api/pair") {
    const asked = JSON.parse(options.body as string);
    desk.paired.push(asked);
    if (!desk.code) return reply(403, { code: "no_code", message: "There is no code to use. Make a new one on your desktop." });
    if (asked.code !== desk.code) {
      desk.tries -= 1;
      return reply(403, { code: "wrong_code", message: `That code is not right. ${desk.tries} tries left.` });
    }
    desk.code = null;
    desk.key = "new-key";
    return reply(201, { page_key: "new-key" });
  }
  const key = new Headers(options.headers).get("X-Local-Chat-Page");
  if (!desk.cookie || !desk.key || key !== desk.key) return reply(401, { code: "not_paired", message: "Pair this device." });
  if (path === "/api/me") return reply(200, { kind: "remote", name: "iPhone" });
  if (path === "/api/status") return reply(200, status());
  if (path === "/api/chats") return reply(200, [chat("1", "First")]);
  if (path === "/api/projects") return reply(200, []);
  if (path === "/api/chats/1") return reply(200, openChat(running));
  if (path.endsWith("/events")) return FakeStream.fetch(path, options);
  return reply(404, { code: "not_found", message: "That is not here any more." });
}

beforeEach(() => {
  vi.useFakeTimers();
  localStorage.clear();
  FakeStream.reset();
  history.replaceState(null, "", "/");
  desk = { key: "k", cookie: true, up: true, open: true, code: "ABCD2345", tries: 5, asked: [], paired: [] };
  vi.stubGlobal("fetch", answer);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.mocked(isInstalled).mockReturnValue(false);
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
async function open(key: string | null = null) {
  if (key) localStorage.setItem(NAME, key);
  render(<App />);
  await wait();
}
const field = (name: string) => screen.getByLabelText<HTMLInputElement>(name);
const type = (name: string, value: string) => fireEvent.change(field(name), { target: { value } });
const pair = async () => { fireEvent.click(screen.getByRole("button", { name: "Pair" })); await wait(); };
const pairing = () => screen.queryByRole("heading", { name: "Pair this device" });

test("a device that is not paired sees only the pairing page, and asks the desktop nothing", async () => {
  await open();
  expect(pairing()).toBeTruthy();
  screen.getByText(/Add to Home Screen/);
  expect(field("Name of this device").value).toBe("iPhone");
  expect(screen.queryByRole("navigation")).toBeNull();
  await wait(60_000);
  expect(desk.asked).toEqual([]);
});

test("opened from the home screen, it does not say to put it there", async () => {
  vi.mocked(isInstalled).mockReturnValue(true);
  await open();
  expect(screen.queryByText(/home screen/i)).toBeNull();
});

test("the code is taken in any case, with spaces and dashes, and the chat opens in place", async () => {
  await open();
  expect(field("Code").autocomplete).toBe("off");
  type("Code", " ab-cd 23 45 ");
  type("Name of this device", "  My phone ");
  await pair();
  expect(desk.paired).toEqual([{ code: "ABCD2345", name: "My phone" }]);
  expect(localStorage.getItem(NAME)).toBe("new-key");
  screen.getByRole("button", { name: "First" });
  expect(pairing()).toBeNull();
});

test("half a code or no name uses up no try", async () => {
  await open();
  type("Code", "ABCD");
  await pair();
  expect(screen.getByRole("alert").textContent).toBe("A code has 8 letters and numbers.");
  expect(document.activeElement).toBe(field("Code"));
  type("Code", "ABCD2345");
  expect(screen.queryByRole("alert")).toBeNull();
  type("Name of this device", "  ");
  await pair();
  expect(screen.getByRole("alert").textContent).toBe("Give this device a name.");
  expect(document.activeElement).toBe(field("Name of this device"));
  expect(desk.paired).toEqual([]);
});

test("a wrong code says how many tries are left, a code that ended says to make a new one, and both can be typed over", async () => {
  await open();
  type("Code", "WXYZ-9999");
  await pair();
  expect(screen.getByRole("alert").textContent).toBe("That code is not right. 4 tries left.");
  expect(document.activeElement).toBe(field("Code"));
  expect([field("Code").selectionStart, field("Code").selectionEnd]).toEqual([0, 9]);
  desk.code = null; // it expired while Van typed
  type("Code", "ABCD-2345");
  await pair();
  expect(screen.getByRole("alert").textContent).toBe("There is no code to use. Make a new one on your desktop.");
  expect(pairing()).toBeTruthy();
});

test("two presses use one try", async () => {
  await open();
  type("Code", "WXYZ-9999");
  const button = screen.getByRole("button", { name: "Pair" });
  fireEvent.click(button);
  fireEvent.click(button);
  await wait();
  expect(desk.paired).toHaveLength(1);
});

test("pairing while the desktop cannot be reached says so, and can be tried again", async () => {
  desk.up = false;
  await open();
  type("Code", "ABCD-2345");
  await pair();
  expect(screen.getByRole("alert").textContent).toBe(CANT_REACH);
  desk.up = true;
  await pair();
  screen.getByRole("button", { name: "First" });
});

test.each(["the page key", "the cookie"])("with only %s left, it is the pairing page and no loop", async (left) => {
  if (left === "the cookie") await open(); // Safari forgot the storage
  else {
    desk.cookie = false;
    await open("k");
    screen.getByText(REMOVED);
    expect(desk.asked).toEqual(["GET /api/me"]);
  }
  expect(pairing()).toBeTruthy();
  const asked = desk.asked.length;
  await wait(60_000);
  expect(desk.asked).toHaveLength(asked);
  expect(localStorage.getItem(NAME)).toBeNull();
});

test("a browser that does not keep the cookie says so, and does not go round", async () => {
  desk.cookie = false;
  await open();
  type("Code", "ABCD-2345");
  await pair();
  screen.getByText("This browser did not keep the pairing. Leave private browsing or allow cookies, then use a new code.");
  const asked = desk.asked.length;
  await wait(60_000);
  expect(desk.asked).toHaveLength(asked);
});

test("a planted key in the address does not sign a paired device out", async () => {
  localStorage.setItem(NAME, "planted");
  localStorage.setItem(`${NAME}-before`, "k");
  await open();
  screen.getByRole("button", { name: "First" });
  expect(localStorage.getItem(NAME)).toBe("k");
});

test("a paired device has the chat, without what is for the desktop", async () => {
  await open("k");
  screen.getByText("Private, stays on your PC");
  expect(screen.queryByRole("button", { name: "Add model" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Phone and laptop" })).toBeNull();
  screen.getByRole("button", { name: "Free the graphics card" });
});

test("a device removed while an answer streams goes to the pairing page and keeps nothing", async () => {
  location.hash = "#/chat/1";
  await open("k");
  await act(async () => { FakeStream.last.send(1, "state", { state: "writing" }); FakeStream.last.send(2, "text", { text: "Half an ans" }); });
  await wait(100); // the text is shown in steps
  screen.getByText("Half an ans");
  desk.key = null;
  FakeStream.last.drop();
  await wait(500);
  screen.getByText(REMOVED);
  expect(screen.queryByText(/home screen/i)).toBeNull();
  expect(document.activeElement).toBe(pairing());
  expect(screen.queryByRole("navigation")).toBeNull();
  for (const text of ["Half an ans", "Text of q"]) expect(document.body.textContent).not.toContain(text);
  expect([localStorage.length, location.hash]).toEqual([0, ""]);
  const asked = desk.asked.length;
  await wait(60_000);
  expect(desk.asked).toHaveLength(asked);
});

test("a device that was idle notices its removal with the next status", async () => {
  await open("k");
  desk.key = null;
  await wait(10_000);
  screen.getByText(REMOVED);
});

test("access turned off while an answer streams, then on again: the answer goes on by itself", async () => {
  location.hash = "#/chat/1";
  await open("k");
  await act(async () => { FakeStream.last.send(1, "state", { state: "writing" }); FakeStream.last.send(2, "text", { text: "Half" }); });
  desk.open = false;
  FakeStream.last.drop();
  await wait(10_000);
  screen.getByText("Your desktop does not let this device in. Phone and laptop access may be off there, or this device may use another Tailscale account.");
  screen.getByText("Half");
  expect(localStorage.getItem(NAME)).toBe("k");
  desk.open = true;
  await wait(10_000);
  expect(FakeStream.last.headers.get("Last-Event-ID")).toBe("2");
  await act(async () => FakeStream.last.send(3, "text", { text: " an answer" }));
  await wait(100); // the text is shown in steps
  screen.getByText("Half an answer");
  expect(screen.queryByText(/does not let this device in/)).toBeNull();
});

test("a lost desktop is said once, also when Tailscale answers for it, and the page picks up again", async () => {
  await open("k");
  desk.up = false;
  await wait(10_000);
  expect(screen.getAllByText(CANT_REACH)).toHaveLength(1);
  vi.stubGlobal("fetch", async () => new Response("bad gateway", { status: 502 }));
  await wait(3_000);
  expect(screen.getAllByText(CANT_REACH)).toHaveLength(1);
  desk.up = true;
  vi.stubGlobal("fetch", answer);
  await wait(3_000);
  expect(screen.queryByText(CANT_REACH)).toBeNull();
});

// -- the connection to Tailscale stays open when access ends, and Tailscale then answers by itself

const strangers: [string, number, string, string | null][] = [
  ["404 as text", 404, "404 page not found", "text/plain"], ["502 with nothing", 502, "", null], ["401 as text", 401, "no", "text/plain"],
  ["404 as other JSON", 404, '{"error":"not found"}', "application/json"], ["200 as a page", 200, "<!doctype html><p>Hello", "text/html"],
  ["200 with nothing", 200, "", null],
];
const stranger = ([, code, body, type]: typeof strangers[number]) => async () =>
  new Response(type ? body : null, { status: code, headers: type ? { "Content-Type": type } : {} });

test.each(strangers)("an answer that is not the app's is a lost desktop, and the chat stays and goes on: %s", async (...what) => {
  location.hash = "#/chat/1";
  await open("k");
  await act(async () => { FakeStream.last.send(1, "state", { state: "writing" }); FakeStream.last.send(2, "text", { text: "Half" }); });
  await wait(100);
  const streams = FakeStream.all.length;
  vi.stubGlobal("fetch", stranger(what));
  FakeStream.last.drop();
  await wait(30_000);
  fireEvent.change(screen.getByRole("textbox"), { target: { value: "A thought" } });
  fireEvent.click(screen.getByRole("button", { name: "Stop" })); // which fails too
  await wait(1_000);
  expect(screen.getAllByRole("alert").map((alert) => alert.textContent)).toEqual([CANT_REACH]);
  screen.getByText("Half");
  screen.getByText("Text of q");
  expect([location.hash, localStorage.getItem(NAME)]).toEqual(["#/chat/1", "k"]);
  vi.stubGlobal("fetch", answer);
  await wait(10_000);
  expect(FakeStream.all.length).toBe(streams + 1);
  expect(FakeStream.last.headers.get("Last-Event-ID")).toBe("2");
  await act(async () => FakeStream.last.send(3, "text", { text: " an answer" }));
  await wait(100);
  screen.getByText("Half an answer");
  expect(screen.queryByRole("alert")).toBeNull();
  expect(screen.getByRole<HTMLTextAreaElement>("textbox").value).toBe("A thought");
});

test.each(strangers)("an answer that is not the app's neither pairs nor opens anything: %s", async (...what) => {
  vi.stubGlobal("fetch", stranger(what));
  await open();
  type("Code", "ABCD-2345");
  await pair();
  expect(screen.getByRole("alert").textContent).toBe(CANT_REACH);
  expect(localStorage.getItem(NAME)).toBeNull();
  cleanup();
  await open("k");
  expect(screen.getByRole("alert").textContent).toBe(CANT_REACH);
  vi.stubGlobal("fetch", answer);
  await wait(3_000);
  screen.getByRole("button", { name: "First" });
});

test("a chat that the app itself says is gone is still said to be deleted", async () => {
  location.hash = "#/chat/1";
  await open("k");
  vi.stubGlobal("fetch", async (path: string, options?: RequestInit) => (path === "/api/chats/1"
    ? reply(404, { code: "not_found", message: "That is not here any more." })
    : path === "/api/status" ? reply(200, status({ revision: 2 })) : answer(path, options)));
  await wait(10_000);
  screen.getByText("This chat was deleted in another window.");
});

test("opened while the desktop sleeps, it says so and opens the chat once it can", async () => {
  desk.up = false;
  await open("k");
  expect(screen.getByRole("alert").textContent).toBe(CANT_REACH);
  expect(pairing()).toBeNull();
  desk.up = true;
  await wait(3_000);
  screen.getByRole("button", { name: "First" });
  expect(localStorage.getItem(NAME)).toBe("k");
});

test("a pairing or a removal in another tab of the same browser counts here too", async () => {
  await open();
  localStorage.setItem(NAME, "k");
  act(() => { window.dispatchEvent(new StorageEvent("storage", { key: NAME })); });
  await wait();
  screen.getByRole("button", { name: "First" });
  localStorage.removeItem(NAME);
  act(() => { window.dispatchEvent(new StorageEvent("storage", { key: NAME })); });
  await wait();
  expect(pairing()).toBeTruthy();
});
