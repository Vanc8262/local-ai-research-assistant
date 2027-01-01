/* A project's files in the whole page, against a stand-in for the API. */
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { catchUp, chat, fakeDialogs, FakeStream, file, message, notePage, openChat, openProject, project, question, searched, source, status } from "./fixtures";
import type { Message, OpenChat, Scope, Status } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError, isConnection, followMessage } = await original<typeof api>();
  return { ApiError, isConnection, followMessage, getStatus: vi.fn(), listChats: vi.fn(), createChat: vi.fn(), getChat: vi.fn(), updateChat: vi.fn(),
    sendMessage: vi.fn(), retryMessage: vi.fn(), stopMessage: vi.fn(), listProjects: vi.fn(), getProject: vi.fn(), listFiles: vi.fn(), deleteEmptyChat: vi.fn(), getNotes: vi.fn(), getCatchUp: vi.fn(), getDraft: vi.fn() };
});

let now: Status;
let stored: OpenChat;
const waiting = (id: string, parent: string, changes: Partial<Message> = {}) => message(id, parent, { state: "waiting", content: "", ...changes });
const notFound = message("a1", "q1", { content: "Not found in this project.", source_label: "not_found", searched: searched(),
  settings: { scope: { use: "all" } }, thinking: true });

beforeEach(() => {
  vi.useFakeTimers();
  fakeDialogs();
  vi.stubGlobal("fetch", FakeStream.fetch);
  FakeStream.reset();
  history.replaceState(null, "", "/#/chat/1");
  now = status();
  stored = { ...openChat([question("q1", null), notFound]), project_id: "p" };
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now }));
  vi.mocked(api.listChats).mockImplementation(async () => [chat("1", "First", { project_id: stored.project_id })]);
  vi.mocked(api.listProjects).mockResolvedValue([project("p", "Garden"), project("q", "House")]);
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden"));
  vi.mocked(api.getNotes).mockResolvedValue(notePage());
  vi.mocked(api.getCatchUp).mockResolvedValue(catchUp({ since: null, chat: null }));
  vi.mocked(api.listFiles).mockResolvedValue([file("f", "soil.md", "notes"), file("r", "main.py", "app 2")]);
  vi.mocked(api.getChat).mockImplementation(async () => stored);
  let turn = 2;
  vi.mocked(api.sendMessage).mockImplementation(async (_id, ask) => {
    turn++;
    return { user: question(`q${turn}`, ask.parent_id, ask.text), reply: waiting(`a${turn}`, `q${turn}`, { request_id: ask.request_id }) };
  });
  vi.mocked(api.retryMessage).mockResolvedValue(waiting("r1", "q1"));
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const open = async () => { render(<App />); await wait(); };
const button = (name: string | RegExp) => screen.getByRole<HTMLButtonElement>("button", { name });
const press = async (name: string | RegExp) => { fireEvent.click(button(name)); await wait(); };
async function ask(text: string) {
  const box = screen.getByRole("textbox", { name: /^Ask / });
  fireEvent.change(box, { target: { value: text } });
  fireEvent.keyDown(box, { key: "Enter" });
  await wait();
}
const send = async (seq: number, kind: string, data: unknown) => { FakeStream.last.send(seq, kind, data); await wait(); await wait(200); };
const scopes = () => vi.mocked(api.sendMessage).mock.calls.map(([, { scope }]) => scope);
const retried = () => vi.mocked(api.retryMessage).mock.calls.map(([id, { request_id, ...rest }]) => [id, rest]);
async function pickNotes() {
  await press(/^Files to use/);
  await press("No files or notes");
  fireEvent.click(screen.getByRole("checkbox", { name: "notes Folder" }));
  await press("Close");
}

const NOTES: Scope = { use: "picked", places: ["f"], files: [] };
const GONE = "The chosen files are no longer in this project.";

test("a question goes with the picked files, and the pick stays while the chat is open", async () => {
  await open();
  await ask("One?");
  await pickNotes();
  await send(1, "end", message("a3", "q3"));
  await ask("Two?");
  expect(scopes()).toEqual([{ use: "all" }, { use: "picked", places: ["f"], files: [] }]);
  button("Files to use: notes");
});

test("a pick made on a project's start screen goes with its first question and stays", async () => {
  history.replaceState(null, "", "/#/project/p");
  stored = { ...openChat([]), project_id: "p" };
  vi.mocked(api.createChat).mockImplementation(async () => stored);
  await open();
  await pickNotes();
  await ask("One?");
  expect(scopes()).toEqual([{ use: "picked", places: ["f"], files: [] }]);
  expect(location.hash).toBe("#/chat/1");
  button("Files to use: notes");
});

test("a chat outside projects has no picker, and sends no scope", async () => {
  stored = openChat([question("q1", null), message("a1", "q1")]);
  await open();
  expect(screen.queryByRole("button", { name: /^Files to use/ })).toBeNull();
  await ask("Why?");
  expect(vi.mocked(api.sendMessage).mock.calls[0][1]).not.toHaveProperty("scope");
});

test("a chat that is moved to another project starts there with all files", async () => {
  await open();
  await pickNotes();
  stored = { ...stored, project_id: "q" };
  now = status({ revision: 2 });
  await wait(10_000);
  button("Files to use: All files");
});

test("Answer without the files is another version on the same model, and Retry sends no scope", async () => {
  await open();
  await press("Answer without the files");
  expect(retried()).toEqual([["a1", { model: "qwen", think: true, scope: { use: "none" } }]]);
  screen.getByText("Answer 2 of 2");
  await send(1, "end", message("r1", "q1"));
  await press("Retry");
  expect(retried()[1]).toEqual(["r1", { model: "qwen", think: false }]);
});

test("while it searches there is Stop, also when the chat is read again", async () => {
  stored = { ...stored, messages: [question("q1", null), waiting("a1", "q1", { state: "searching" })] };
  await open();
  button("Stop");
  await send(1, "state", { state: "searching", model: "qwen" });
  expect(screen.getByRole("status").textContent).toBe("Searching the files");
  await send(2, "state", { state: "searching", model: "qwen", done: 120, of: 400 });
  screen.getByText("120 of 400 read");
  expect(screen.getByRole("status").textContent).toBe("Searching the files"); // not each number
  now = status({ revision: 2 });
  await wait(10_000);
  button("Stop");
  screen.getByText("120 of 400 read");
  await send(3, "state", { state: "loading", model: "qwen", estimate_s: 16 });
  expect(screen.queryByText("120 of 400 read")).toBeNull();
});

test("when the chosen files are gone the next question uses all files again", async () => {
  await open();
  await pickNotes();
  await ask("One?");
  await send(1, "end", message("a3", "q3", { state: "error", content: "", error: GONE, settings: { scope: NOTES } }));
  button("Files to use: All files");
  await ask("Two?");
  expect(scopes()[1]).toEqual({ use: "all" });
});

test("when the files of an older answer are gone, another pick stays", async () => {
  await open();
  await pickNotes();
  await press("Retry");
  await send(1, "end", message("r1", "q1", { state: "error", content: "", error: GONE, settings: { scope: { use: "picked", places: ["r"], files: [] } } }));
  button("Files to use: notes");
});

test("Retry on an answer whose files are gone uses all files", async () => {
  stored = { ...stored, messages: [question("q1", null), message("a1", "q1", { state: "error", content: "", error: GONE, settings: { scope: NOTES } })] };
  await open();
  await press("Retry");
  expect(retried()).toEqual([["a1", { model: "qwen", think: false, scope: { use: "all" } }]]);
});

test("another failure leaves the pick", async () => {
  await open();
  await pickNotes();
  await ask("One?");
  await send(1, "end", message("a3", "q3", { state: "error", content: "", error: "The model stopped answering." }));
  button("Files to use: notes");
});

test("the numbers become buttons once the answer has ended", async () => {
  await open();
  await ask("One?");
  await send(1, "text", { text: "Wet [2]." });
  expect(screen.queryByRole("button", { name: /^Source 2/ })).toBeNull();
  await send(2, "end", message("a3", "q3", { content: "Wet [2].", source_label: "files", sources: [source(2)], searched: searched() }));
  await press(/^Source 2/);
  screen.getByText("Passage 2");
});
