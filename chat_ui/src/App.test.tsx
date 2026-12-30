import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { chat, gemma, openChat, qwen, status } from "./fixtures";
import type { Chat, Status } from "./types";

vi.mock("./api", async (original) => {
  const real = await original<typeof api>();
  return { ApiError: real.ApiError, isConnection: real.isConnection, getStatus: vi.fn(), listChats: vi.fn(), createChat: vi.fn(), getChat: vi.fn(),
    updateChat: vi.fn(), deleteChat: vi.fn(), loadModel: vi.fn(), freeModel: vi.fn() };
});

let now: Status;

beforeEach(() => {
  vi.useFakeTimers();
  history.replaceState(null, "", "/");
  now = status();
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now })); // a new object each time, as from the API
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First"), chat("2", "Second")]);
  vi.mocked(api.createChat).mockResolvedValue({ ...openChat([]), id: "3" });
  vi.mocked(api.getChat).mockImplementation(async (id) => ({ ...openChat([]), id }));
});

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const press = async (name: string | RegExp, inside: HTMLElement = document.body) => {
  fireEvent.click(within(inside).getByRole("button", { name }));
  await wait();
};
const pressed = () => screen.getByRole("button", { pressed: true }).textContent;

async function open() {
  render(<App />);
  await wait();
}

test("starts on the loaded model, else the default one", async () => {
  await open();
  expect(pressed()).toContain("Qwen3.5 9B");
  cleanup();
  now = status({ models: [gemma, { ...qwen, state: "off" }] });
  await open();
  expect(pressed()).toContain("Gemma 4 E4B");
});

test("the selection stays when the model is unloaded", async () => {
  await open();
  now = status({ models: [gemma, { ...qwen, state: "off" }] });
  await wait(10_000);
  screen.getAllByText("Loads when you send");
  expect(pressed()).toContain("Qwen3.5 9B");
});

test("picking a model selects it and starts loading it once", async () => {
  await open();
  await press(/^Gemma/);
  expect(vi.mocked(api.loadModel).mock.calls).toEqual([["gemma"]]);
  expect(pressed()).toContain("Gemma 4 E4B");
});

test("picking the loaded model loads nothing", async () => {
  await open();
  await press(/^Qwen/);
  expect(api.loadModel).not.toHaveBeenCalled();
});

test("asks every 10 seconds when idle and every second while loading", async () => {
  await open();
  const asked = () => vi.mocked(api.getStatus).mock.calls.length;
  let before = asked();
  await wait(9_000);
  expect(asked()).toBe(before);
  now = status({ models: [gemma, { ...qwen, state: "loading" }], loading: "qwen", loading_for_s: 1 });
  await wait(1_000);
  before = asked();
  await wait(3_000);
  expect(asked()).toBe(before + 3);
});

test("shows a refusal, and why a load failed", async () => {
  await open();
  vi.mocked(api.loadModel).mockRejectedValueOnce(new api.ApiError("unknown_model", "That model is not installed.", 409));
  await press(/^Gemma/);
  expect(screen.getByRole("alert").textContent).toBe("That model is not installed.");
  cleanup();
  now = status({ last_error: { code: "load", message: "Gemma did not start." } });
  await open();
  expect(screen.getByRole("alert").textContent).toBe("Gemma did not start.");
});

test("a stopped app is one message, not a model shown as ready", async () => {
  await open();
  const offline = new api.ApiError("offline", "The app is not running.", 0);
  vi.mocked(api.getStatus).mockRejectedValue(offline);
  vi.mocked(api.listChats).mockRejectedValue(offline);
  await wait(10_000);
  expect(screen.getAllByText("The app is not running.")).toHaveLength(1);
  expect(screen.queryByText("Loaded and ready")).toBeNull();
});

test("the open chat is in the address and comes back after a refresh", async () => {
  await open();
  screen.getByText("Pick a chat, or start a new one.");
  await press("Second");
  expect(location.hash).toBe("#/chat/2");
  cleanup();
  await open();
  screen.getByRole("heading", { name: "Second" });
});

test("a chat that is gone says so on the empty page", async () => {
  location.hash = "#/chat/gone";
  vi.mocked(api.getChat).mockRejectedValue(new api.ApiError("not_found", "That is not here any more.", 404));
  await open();
  screen.getByText("That is not here any more.");
  screen.getByText("Pick a chat, or start a new one.");
});

test("a new chat opens", async () => {
  await open();
  vi.mocked(api.listChats).mockResolvedValue([chat("3", "New chat")]);
  await press("New chat", screen.getByRole("main"));
  expect(api.createChat).toHaveBeenCalledTimes(1);
  expect(location.hash).toBe("#/chat/3");
});

test("deleting the open chat closes it", async () => {
  location.hash = "#/chat/2";
  await open();
  await press("Options for Second");
  await press("Delete");
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First")]);
  await press("Delete");
  expect(vi.mocked(api.deleteChat).mock.calls).toEqual([["2"]]);
  expect(location.hash).toBe("");
  screen.getByText("Pick a chat, or start a new one.");
});

const refused = () => new api.ApiError("bench_busy", "The benchmark is using the card.", 409);

test("a refusal goes away with Dismiss or the next thing that works, and never hides a failed load", async () => {
  now = status({ last_error: { code: "load", message: "Gemma did not start." } });
  await open();
  vi.mocked(api.loadModel).mockRejectedValueOnce(refused());
  await press(/^Gemma/);
  expect(screen.getAllByRole("alert").map((alert) => alert.textContent)).toEqual(
    ["Gemma did not start.", "The benchmark is using the card."]);
  await press("Dismiss");
  expect(screen.queryByText("The benchmark is using the card.")).toBeNull();
  screen.getByText("Gemma did not start.");
  vi.mocked(api.loadModel).mockRejectedValueOnce(refused());
  await press(/^Gemma/);
  screen.getByText("The benchmark is using the card.");
  await press(/^Gemma/);
  expect(screen.queryByText("The benchmark is using the card.")).toBeNull();
});

test("a chat list that failed is asked for again, and its message goes away", async () => {
  vi.mocked(api.listChats).mockRejectedValueOnce(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  await open();
  screen.getByText("Something went wrong in the app. Try again.");
  await wait(10_000);
  screen.getByRole("button", { name: "Second" });
  expect(screen.queryByText("Something went wrong in the app. Try again.")).toBeNull();
  const asked = vi.mocked(api.listChats).mock.calls.length;
  await wait(30_000);
  expect(api.listChats).toHaveBeenCalledTimes(asked);
});

test("an older list does not replace a newer one", async () => {
  await open();
  let late = (_chats: Chat[]) => {};
  vi.mocked(api.listChats).mockReturnValueOnce(new Promise((resolve) => { late = resolve; }));
  now = status({ running: { message_id: "m", chat_id: "1" }, revision: 2 });
  await wait(10_000);
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "Newer")]);
  now = status({ revision: 3 });
  await wait(1_000);
  screen.getByRole("button", { name: "Newer" });
  await act(async () => late([chat("1", "Older")]));
  screen.getByRole("button", { name: "Newer" });
});

test("a change in another window brings the list again, once", async () => {
  await open();
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "Renamed")]);
  await wait(30_000);
  const before = vi.mocked(api.listChats).mock.calls.length;
  now = status({ revision: 2 });
  await wait(10_000);
  screen.getByRole("button", { name: "Renamed" });
  await wait(30_000);
  expect(api.listChats).toHaveBeenCalledTimes(before + 1);
});

test("a refusal because of an answer goes away once that has ended", async () => {
  await open();
  now = status({ running: { message_id: "m", chat_id: "1" } }); // asked in another window, not known here yet
  const busy = 'Qwen3.5 9B is still answering in "First". Wait for it, or stop it.';
  vi.mocked(api.loadModel).mockRejectedValueOnce(new api.ApiError("busy", busy, 409));
  await press(/^Gemma/);
  await wait(5_000);
  screen.getByText(busy);
  now = status();
  await wait(1_000);
  expect(screen.queryByText(busy)).toBeNull();
});

test("a chat deleted here is not called deleted in another window, also when that news is first", async () => {
  location.hash = "#/chat/2";
  await open();
  let deleted = (_answer: null) => {};
  vi.mocked(api.deleteChat).mockReturnValueOnce(new Promise((resolve) => { deleted = resolve; }));
  await press("Options for Second");
  await press("Delete");
  await press("Delete");
  vi.mocked(api.getChat).mockRejectedValue(new api.ApiError("not_found", "That is not here any more.", 404));
  now = status({ revision: 2 });
  await wait(10_000);
  await act(async () => deleted(null));
  await wait();
  screen.getByText("Pick a chat, or start a new one.");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("New chat works again after it failed", async () => {
  await open();
  vi.mocked(api.createChat).mockRejectedValueOnce(refused());
  await press("New chat", screen.getByRole("main"));
  await press("New chat", screen.getByRole("main"));
  expect(api.createChat).toHaveBeenCalledTimes(2);
  expect(location.hash).toBe("#/chat/3");
});

test("a delete that could not clear the disk says so until it is dismissed", async () => {
  await open();
  vi.mocked(api.deleteChat).mockResolvedValue({ message: "The old text will be cleared later." });
  await press("Options for Second");
  await press("Delete");
  await press("Delete");
  expect(screen.getAllByText("The old text will be cleared later.")).toHaveLength(1);
  await press("Dismiss");
  expect(screen.queryByText("The old text will be cleared later.")).toBeNull();
});

test("in a narrow window the chat list comes after the conversation, for the keyboard too", async () => {
  const order = () => {
    const list = screen.getByRole("navigation", { name: "Chats" });
    return list.compareDocumentPosition(screen.getByRole("main")) & Node.DOCUMENT_POSITION_PRECEDING ? "after" : "before";
  };
  await open();
  expect(order()).toBe("before");
  cleanup();
  vi.stubGlobal("matchMedia", () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  await open();
  expect(order()).toBe("after");
  vi.unstubAllGlobals();
});

test("opening a chat from the list moves the keyboard to it", async () => {
  await open();
  vi.mocked(api.getChat).mockReturnValue(new Promise(() => {}));
  await press("Second");
  expect(document.activeElement).toBe(screen.getByRole("main"));
});

test("a new chat that fails late leaves the chat opened meanwhile, with what is typed there", async () => {
  await open();
  let fail = (_error: Error) => {};
  vi.mocked(api.createChat).mockReturnValueOnce(new Promise((_, reject) => { fail = reject; }));
  await press("New chat", screen.getByRole("main"));
  await press("Second");
  const box = screen.getByRole<HTMLTextAreaElement>("textbox", { name: /^Ask / });
  fireEvent.change(box, { target: { value: "For the second" } });
  await act(async () => fail(refused()));
  await wait();
  screen.getByRole("heading", { name: "Second" });
  expect(location.hash).toBe("#/chat/2");
  expect(box.value).toBe("For the second");
});

test("an action in the header or the list that found no app says so until an outage is over", async () => {
  await open();
  const offline = new api.ApiError("offline", "The app is not running.", 0);
  vi.mocked(api.loadModel).mockRejectedValueOnce(offline);
  await press(/^Gemma/);
  await wait(10_000); // the status works all the time
  expect(screen.getByRole("alert").textContent).toBe("The app is not running.");
  vi.mocked(api.getStatus).mockRejectedValueOnce(offline);
  await wait(10_000);
  expect(screen.getAllByText("The app is not running.")).toHaveLength(1);
  await wait(10_000);
  expect(screen.queryByText("The app is not running.")).toBeNull();
});
