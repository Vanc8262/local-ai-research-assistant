import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { adding, chat, choose, device, fakeDialogs, gemma, openChat, qwen, remote, status } from "./fixtures";
import type { Chat, Status } from "./types";

vi.mock("./api", async (original) => {
  const real = await original<typeof api>();
  return { ApiError: real.ApiError, isConnection: real.isConnection, getStatus: vi.fn(), listChats: vi.fn(), createChat: vi.fn(), getChat: vi.fn(),
    updateChat: vi.fn(), deleteChat: vi.fn(), loadModel: vi.fn(), freeModel: vi.fn(), sendMessage: vi.fn(),
    findModels: vi.fn(), lookForModels: vi.fn(), addModel: vi.fn(), cancelAdding: vi.fn(), dismissAdding: vi.fn(),
    getRemote: vi.fn(), listDevices: vi.fn(), listProjects: vi.fn() };
});

let now: Status;

beforeEach(() => {
  vi.useFakeTimers();
  history.replaceState(null, "", "/");
  now = status();
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now })); // a new object each time, as from the API
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First"), chat("2", "Second")]);
  vi.mocked(api.listProjects).mockResolvedValue([]);
  vi.mocked(api.createChat).mockResolvedValue({ ...openChat([]), id: "3" });
  vi.mocked(api.dismissAdding).mockResolvedValue(null);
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
const select = () => screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" });
const pick = async (id: string) => { choose(id); await wait(); };
const idle = { models: [gemma, { ...qwen, state: "off" as const }] };

const gemmaAtWork = (state: "loading" | "ready") => ({ models: [{ ...gemma, state }, { ...qwen, state: "off" as const }],
  loading: state === "loading" ? "gemma" : null });

async function open() {
  render(<App />);
  await wait();
}

test("nothing is chosen or loaded when the page opens, not even the default", async () => {
  now = status(idle);
  await open();
  expect(select().value).toBe("");
  expect(select().selectedOptions[0].text).toBe("Choose a model");
  expect(screen.getByRole("textbox", { name: "Choose a model first." })).toBeTruthy();
  await wait(10_000);
  expect(select().value).toBe("");
  expect(api.loadModel).not.toHaveBeenCalled();
});

test.each(["ready", "loading"] as const)("a model that is %s already is the chosen one", async (state) => {
  now = status({ models: [gemma, { ...qwen, state }], loading: state === "loading" ? "qwen" : null });
  await open();
  expect(select().value).toBe("qwen");
  cleanup();
  now = status(idle);
  await open();
  now = status({ models: [gemma, { ...qwen, state }] }); // another window loads it
  await wait(10_000);
  expect(select().value).toBe("qwen");
  expect(api.loadModel).not.toHaveBeenCalled();
});

test("the choice stays when the model is unloaded", async () => {
  await open();
  now = status(idle);
  await wait(10_000);
  screen.getByText("Loads when you send");
  expect(select().value).toBe("qwen");
});

test("the choice follows a model that another window loads, also one that is ready by the time it is seen", async () => {
  await open();
  now = status(gemmaAtWork("loading"));
  await wait(10_000);
  expect(select().value).toBe("gemma");
  now = status(gemmaAtWork("ready"));
  await wait(1_000);
  expect(select().value).toBe("gemma");
  now = status();
  await wait(10_000);
  expect(select().value).toBe("qwen");
  expect(api.loadModel).not.toHaveBeenCalled();
});

test("a model that starts loading is the choice, also while the one before is still loaded", async () => {
  await open();
  now = status({ models: [qwen, { ...gemma, state: "loading" }], loading: "gemma" });
  await wait(10_000);
  expect(select().value).toBe("gemma");
});

test("a pick is not undone by a status that still shows the model before, nor when it is refused or fails", async () => {
  await open();
  let accept = () => {};
  vi.mocked(api.loadModel).mockReturnValueOnce(new Promise((resolve) => { accept = () => resolve(null); }));
  await pick("gemma");
  await wait(20_000); // each status still says that Qwen is ready
  expect(select().value).toBe("gemma");
  now = status({ models: [{ ...gemma, state: "loading" }, qwen], loading: "gemma" });
  await act(async () => accept());
  await wait();
  now = status({ last_error: { code: "load", message: "Gemma did not start." } });
  await wait(1_000);
  expect(select().value).toBe("gemma");
  await pick("qwen");
  vi.mocked(api.loadModel).mockRejectedValueOnce(refused());
  await pick("gemma");
  await wait(20_000);
  expect(select().value).toBe("gemma");
});

test("a model that loads again after it was unloaded is the choice again", async () => {
  await open();
  now = status(idle);
  await wait(10_000);
  vi.mocked(api.loadModel).mockRejectedValueOnce(refused());
  await pick("gemma");
  now = status();
  await wait(10_000);
  expect(select().value).toBe("qwen");
});

test("a chosen model that is not installed any more leaves the choice empty", async () => {
  now = status(idle);
  await open();
  await pick("gemma");
  now = status({ models: [{ ...qwen, state: "off" }] });
  await wait(10_000);
  expect(select().value).toBe("");
});

test("choosing a model starts loading it once, and choosing the loaded one loads nothing", async () => {
  await open();
  await pick("gemma");
  expect(vi.mocked(api.loadModel).mock.calls).toEqual([["gemma"]]);
  expect(select().value).toBe("gemma");
  await pick("qwen");
  expect(api.loadModel).toHaveBeenCalledTimes(1);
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
  await pick("gemma");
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
  screen.getByText("Ask something, or pick a chat.");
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
  screen.getByText("Ask something, or pick a chat.");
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
  screen.getByText("Ask something, or pick a chat.");
});

const refused = () => new api.ApiError("bench_busy", "The benchmark is using the card.", 409);

test("a refusal goes away with Dismiss or the next thing that works, and never hides a failed load", async () => {
  now = status({ last_error: { code: "load", message: "Gemma did not start." } });
  await open();
  vi.mocked(api.loadModel).mockRejectedValueOnce(refused());
  await pick("gemma");
  expect(screen.getAllByRole("alert").map((alert) => alert.textContent)).toEqual(
    ["Gemma did not start.", "The benchmark is using the card."]);
  await press("Dismiss");
  expect(screen.queryByText("The benchmark is using the card.")).toBeNull();
  screen.getByText("Gemma did not start.");
  await pick("qwen");
  vi.mocked(api.loadModel).mockRejectedValueOnce(refused());
  await pick("gemma");
  screen.getByText("The benchmark is using the card.");
  await pick("qwen");
  await pick("gemma");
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
  now = status({ running: { message_id: "m", chat_id: "1", model: "qwen" }, revision: 2 });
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
  now = status({ running: { message_id: "m", chat_id: "1", model: "qwen" } }); // asked in another window, not known here yet
  const busy = 'Qwen3.5 9B is still answering in "First". Wait for it, or stop it.';
  vi.mocked(api.loadModel).mockRejectedValueOnce(new api.ApiError("busy", busy, 409));
  await pick("gemma");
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
  screen.getByText("Ask something, or pick a chat.");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("deleting a chat asks for the status at once", async () => {
  await open();
  await press("Options for Second");
  await press("Delete");
  const before = vi.mocked(api.getStatus).mock.calls.length;
  await press("Delete");
  expect(vi.mocked(api.getStatus).mock.calls.length).toBe(before + 1);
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

/** The parts of the page in the order of the document, which is also the keyboard's. */
function order() {
  const parts = { title: screen.getByRole("heading", { level: 1 }), conversation: document.querySelector(".log")!,
    text: screen.getByRole("textbox"), model: select(), add: screen.getByRole("button", { name: "Add model" }),
    think: screen.getByRole("button", { name: "Think" }), send: screen.getByRole("button", { name: "Send" }),
    memory: screen.getByRole("button", { name: "Free the graphics card" }),
    made: screen.getByRole("complementary", { name: "How this answer was made" }),
    chats: screen.getByRole("navigation", { name: "Chats" }), look: screen.getByRole("combobox", { name: "Look" }) };
  return Object.entries(parts).sort(([, one], [, other]) =>
    (one.compareDocumentPosition(other) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1)).map(([name]) => name).join(" ");
}

test("the order of the parts, in a wide and in a narrow window", async () => {
  window.localLook = { choice: () => "light", choose() {}, follow: () => () => {} };
  await open();
  expect(order()).toBe("chats look title conversation text model add think send memory made");
  cleanup();
  vi.stubGlobal("matchMedia", () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  await open();
  expect(order()).toBe("title conversation text model add think send memory made chats look");
  vi.unstubAllGlobals();
  delete window.localLook;
});

test("the dropdown is in the message box, and the private line beside the title", async () => {
  await open();
  const box = screen.getByRole("textbox").closest(".ask-box")!;
  for (const part of [select(), ...["Add model", "Think", "Send"].map((name) => screen.getByRole("button", { name }))]) {
    expect(box.contains(part)).toBe(true);
  }
  expect(screen.getByText("Private, stays on this PC").previousElementSibling).toBe(screen.getByRole("heading", { level: 1 }));
});

test("a click on an empty part of the message box goes to the text", async () => {
  await open();
  const text = screen.getByRole("textbox");
  const parts = [".ask-box", ".ask-words", ".ask-controls", ".ask-actions"].map((name) => document.querySelector(name)!);
  for (const part of parts) {
    text.blur();
    fireEvent.click(part);
    expect(document.activeElement).toBe(text);
  }
  text.blur();
  for (const other of [select(), screen.getByRole("button", { name: "Think" }), document.querySelector(".ask-words label")!]) {
    fireEvent.click(other);
    expect(document.activeElement).not.toBe(text);
  }
  window.getSelection()!.selectAllChildren(document.querySelector(".ask-words label")!);
  fireEvent.click(parts[0]);
  expect(document.activeElement).not.toBe(text);
  window.getSelection()!.removeAllRanges();
});

test("the dropdown, its line and the keyboard's place in it stay when another chat opens", async () => {
  now = status({ models: [gemma, { ...qwen, state: "loading" }], loading: "qwen", loading_for_s: 5 });
  location.hash = "#/chat/1";
  await open();
  const line = screen.getByRole("progressbar", { name: "Loading Qwen3.5 9B" });
  await press("Second");
  expect(line.isConnected).toBe(true);
  now = status(idle);
  await wait(1_000);
  const before = select();
  before.focus();
  vi.mocked(api.getChat).mockRejectedValue(new api.ApiError("not_found", "That is not here any more.", 404));
  now = status({ ...idle, revision: 2 }); // deleted in another window, so the start screen takes its place
  await wait(10_000);
  screen.getByText("Ask something, or pick a chat.");
  expect(select()).toBe(before);
  expect(document.activeElement).toBe(before);
});

test("the dropdown is there for a chat that could not be opened, and while the app cannot be reached", async () => {
  location.hash = "#/chat/2";
  vi.mocked(api.getChat).mockRejectedValue(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  await open();
  expect(screen.queryByRole("textbox")).toBeNull();
  expect([select().value, select().disabled]).toEqual(["qwen", false]);
  vi.mocked(api.getStatus).mockRejectedValue(new api.ApiError("offline", "The app is not running.", 0));
  await wait(10_000);
  expect([select().value, select().disabled]).toEqual(["qwen", true]);
});

test("before the first status the page says what it waits for", async () => {
  vi.mocked(api.getStatus).mockReturnValue(new Promise(() => {}));
  await open();
  screen.getByText("Checking which models are ready.");
  expect(select().disabled).toBe(true);
});

test("opening a chat from the list moves the keyboard to it", async () => {
  await open();
  vi.mocked(api.getChat).mockReturnValue(new Promise(() => {}));
  await press("Second");
  expect(document.activeElement).toBe(screen.getByRole("main"));
});

test("an action in the header or the list that found no app says so until an outage is over", async () => {
  await open();
  const offline = new api.ApiError("offline", "The app is not running.", 0);
  vi.mocked(api.loadModel).mockRejectedValueOnce(offline);
  await pick("gemma");
  await wait(10_000); // the status works all the time
  expect(screen.getByRole("alert").textContent).toBe("The app is not running.");
  vi.mocked(api.getStatus).mockRejectedValueOnce(offline);
  await wait(10_000);
  expect(screen.getAllByText("The app is not running.")).toHaveLength(1);
  await wait(10_000);
  expect(screen.queryByText("The app is not running.")).toBeNull();
});

// -- the "+" button

test("+ opens the start screen with the keyboard in its box, and makes no chat", async () => {
  location.hash = "#/chat/2";
  await open();
  expect(within(screen.getByRole("main")).queryByRole("button", { name: "New chat" })).toBeNull();
  await press("New chat");
  screen.getByRole("heading", { name: "Ask something, or pick a chat." });
  expect(location.hash).toBe("");
  expect(document.activeElement).toBe(screen.getByRole("textbox"));
  expect(api.createChat).not.toHaveBeenCalled();
});

test("+ on the start screen keeps what is typed there, also with nothing chosen", async () => {
  now = status(idle);
  await open();
  const box = screen.getByRole<HTMLTextAreaElement>("textbox");
  fireEvent.change(box, { target: { value: "Half a thought" } });
  await press("Second");
  await press("New chat");
  expect(screen.getByRole<HTMLTextAreaElement>("textbox").value).toBe("Half a thought");
  screen.getByRole<HTMLTextAreaElement>("textbox").blur();
  await press("New chat");
  expect(document.activeElement).toBe(screen.getByRole("textbox"));
  expect(api.createChat).not.toHaveBeenCalled();
});

test("Back after + returns to the chat", async () => {
  location.hash = "#/chat/2";
  await open();
  const before = history.length;
  await press("New chat");
  expect(history.length).toBe(before + 1);
});

// -- phone and laptop

test("the desktop's button for phone and laptop is between the chats and the look, and gets the keyboard back", async () => {
  fakeDialogs();
  window.localLook = { choice: () => "light", choose() {}, follow: () => () => {} };
  vi.mocked(api.getRemote).mockResolvedValue(remote());
  vi.mocked(api.listDevices).mockResolvedValue([device("p", "iPhone")]);
  await open();
  const button = screen.getByRole("button", { name: "Phone and laptop" });
  const after = (one: Element, other: Element) => !!(one.compareDocumentPosition(other) & Node.DOCUMENT_POSITION_FOLLOWING);
  expect(after(screen.getByRole("navigation", { name: "Chats" }), button) && after(button, screen.getByLabelText("Look"))).toBe(true);
  expect(api.getRemote).not.toHaveBeenCalled(); // only while the dialog is open
  await press("Phone and laptop");
  within(screen.getByRole("dialog", { name: "Phone and laptop" })).getByText("iPhone");
  await press("Close");
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(document.activeElement).toBe(button);
  delete window.localLook;
});

// -- adding a model

const file = { id: "f1", file: "gemma-3-12b-Q4_K_M.gguf", folder: "gemma", bytes: 7.3 * 1024 ** 3, label: "Gemma 3 12B",
  license: "gemma", fits: true, problem: "" };

async function openDialog() {
  fakeDialogs();
  vi.mocked(api.findModels).mockResolvedValue({ models_dir: "D:\\models", files: [file] });
  await open();
  screen.getByRole("button", { name: "Add model" }).focus();
  await press("Add model");
}

test("a model is added from the dialog, which closes and gives the keyboard back", async () => {
  await openDialog();
  await press(/^Gemma 3 12B/);
  now = status({ adding: adding({ state: "copying" }) });
  await press("Add to vault");
  expect(vi.mocked(api.addModel).mock.calls).toEqual([
    [{ source: "pc", id: "f1", label: "Gemma 3 12B", why: "Added from the chat", license: "gemma" }]]);
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Add model" }));
  screen.getByText("Copying Gemma 3 12B");
  now = status({ models: [gemma, qwen, { ...gemma, id: "new", label: "Gemma 3 12B" }], adding: adding({ state: "done", model_id: "new" }) });
  await wait(1_000);
  screen.getByText("Gemma 3 12B is ready to choose.");
  expect(select().value).toBe("qwen");
  expect(api.loadModel).not.toHaveBeenCalled();
  await pick("new"); // which makes the notice old
  expect(api.dismissAdding).toHaveBeenCalledTimes(1);
});

test("a refused add is said in the dialog, or in the header once the dialog is closed", async () => {
  await openDialog();
  await press(/^Gemma 3 12B/);
  const full = new api.ApiError("no_space", "There is not enough free space.", 409);
  vi.mocked(api.addModel).mockRejectedValueOnce(full);
  await press("Add to vault");
  expect(within(screen.getByRole("dialog")).getByRole("alert").textContent).toBe("There is not enough free space.");
  let fail = (_error: Error) => {};
  vi.mocked(api.addModel).mockReturnValueOnce(new Promise((_, reject) => { fail = reject; }));
  await press("Add to vault");
  await press("Close");
  await press("Add model"); // another dialog, which did not ask this
  await act(async () => fail(full));
  expect(within(screen.getByRole("banner")).getByRole("alert").textContent).toBe("There is not enough free space.");
});

test("an add refused because of one in another window asks for the status at once", async () => {
  await openDialog();
  await press(/^Gemma 3 12B/);
  vi.mocked(api.addModel).mockRejectedValueOnce(new api.ApiError("adding", "Phi 5 is still being added.", 409));
  now = status({ adding: adding({ label: "Phi 5" }) });
  await press("Add to vault");
  screen.getByText("Phi 5 is being added. You can add another one after that.");
  now = status({ adding: adding({ label: "Phi 5", state: "cancelled", message: "Phi 5 was cancelled." }) });
  await wait(1_000);
  expect(screen.queryByText("Phi 5 is still being added.")).toBeNull();
});

test("the dialog stays with what is typed while the app cannot be reached", async () => {
  await openDialog();
  await press(/^Gemma 3 12B/);
  fireEvent.change(screen.getByLabelText("Name"), { target: { value: "Mine" } });
  vi.mocked(api.getStatus).mockRejectedValue(new api.ApiError("offline", "The app is not running.", 0));
  await wait(10_000);
  expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("Mine");
});

test("Cancel and Dismiss are asked for, and the keyboard goes to Add model when the notice is gone", async () => {
  now = status({ adding: adding() });
  await open();
  now = status({ adding: adding({ state: "cancelled" }) });
  await press("Cancel");
  expect(api.cancelAdding).toHaveBeenCalledTimes(1);
  now = status();
  await press("Dismiss");
  expect(api.dismissAdding).toHaveBeenCalledTimes(1);
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Add model" }));
});

test.each(["adding", "restarting"])("a refusal because a model is being added goes away once that has ended: %s", async (code) => {
  now = status({ adding: adding({ state: "starting" }) });
  await open();
  const refusal = "Wait until Gemma 3 12B has been added.";
  vi.mocked(api.freeModel).mockRejectedValueOnce(new api.ApiError(code, refusal, 409));
  await press("Free the graphics card");
  await wait(3_000);
  screen.getByText(refusal);
  now = status({ adding: adding({ state: "done", model_id: "new" }) });
  await wait(1_000);
  expect(screen.queryByText(refusal)).toBeNull();
});
