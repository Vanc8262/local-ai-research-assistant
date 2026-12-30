/* The conversation inside the whole page, against a stand-in for the API. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { chat, FakeStream, gemma, message, openChat, question, qwen, status } from "./fixtures";
import type { Message, OpenChat, Status } from "./types";

vi.mock("./api", async (original) => {
  const real = await original<typeof api>();
  return { ApiError: real.ApiError, followMessage: real.followMessage, getStatus: vi.fn(), listChats: vi.fn(),
    createChat: vi.fn(), getChat: vi.fn(), updateChat: vi.fn(), sendMessage: vi.fn(), retryMessage: vi.fn(), stopMessage: vi.fn() };
});

let now: Status;
let stored: OpenChat;
const talk = [question("q1", null), message("a1", "q1"), question("q2", "a1"), message("a2", "q2")];
const refusal = (code: string, text: string, at = 409) => new api.ApiError(code, text, at);
const waiting = (id: string, parent: string, changes: Partial<Message> = {}) =>
  message(id, parent, { state: "waiting", content: "", ...changes });

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubGlobal("fetch", FakeStream.fetch);
  FakeStream.reset();
  history.replaceState(null, "", "/#/chat/1");
  now = status();
  stored = openChat(talk);
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now })); // a new object each time, as from the API
  vi.mocked(api.listChats).mockImplementation(async () => [chat("1", stored.title)]);
  vi.mocked(api.getChat).mockImplementation(async () => stored);
  vi.mocked(api.updateChat).mockImplementation(async (_id, changes) => ({ ...stored, ...changes }));
  vi.mocked(api.sendMessage).mockImplementation(async (_id, ask) =>
    ({ user: question("q3", ask.parent_id, ask.text), reply: waiting("a3", "q3", { request_id: ask.request_id }) }));
  vi.mocked(api.retryMessage).mockImplementation(async (id, ask) =>
    waiting("r1", talk.find((old) => old.id === id)!.parent_id!, { model: ask.model }));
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
const press = async (name: string) => { fireEvent.click(button(name)); await wait(); };
const box = () => screen.getByRole<HTMLTextAreaElement>("textbox", { name: /^Ask / });
async function ask(text: string) {
  fireEvent.change(box(), { target: { value: text } });
  fireEvent.keyDown(box(), { key: "Enter" });
  await wait();
}
const send = async (seq: number, kind: string, data: unknown) => { FakeStream.last.send(seq, kind, data); await wait(); await wait(200); };
const answer = (name: RegExp | string, at = 0) => within(screen.getAllByRole("article", { name })[at]);
const sent = () => vi.mocked(api.sendMessage).mock.calls.map(([, { request_id, ...rest }]) => rest);
const requestIds = () => vi.mocked(api.sendMessage).mock.calls.map(([, { request_id }]) => request_id);

test("a question is sent after the shown branch, followed to its end, and the list is asked for again", async () => {
  await open();
  expect(FakeStream.all).toHaveLength(0);
  await ask("Why?");
  expect(sent()).toEqual([{ text: "Why?", parent_id: "a2", model: "qwen", think: false }]);
  expect(box().value).toBe("");
  button("Stop");
  await send(1, "state", { state: "reading", model: "qwen" });
  expect(screen.getByRole("status").textContent).toBe("Reading the conversation");
  await send(2, "text", { text: "Because" });
  screen.getByText("Because");
  const lists = vi.mocked(api.listChats).mock.calls.length;
  await send(3, "end", message("a3", "q3", { content: "Because so.", total_s: 5 }));
  screen.getByText("Because so.");
  screen.getByText("5.0 seconds");
  button("Send");
  expect(screen.getByRole("status").textContent).toBe("The answer is ready");
  expect(vi.mocked(api.listChats).mock.calls.length).toBeGreaterThan(lists);
});

test("opening a chat mid-reply follows it from the start, not from the saved part", async () => {
  stored = openChat([talk[0], waiting("a1", "q1", { state: "writing", content: "Half an" })]);
  await open();
  expect(screen.queryByText("Half an")).toBeNull();
  await send(1, "text", { text: "Half an answer" });
  screen.getByText("Half an answer");
});

test("a refusal shows at the box, and the same send again keeps its request id", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValue(refusal("busy", "Gemma 4 E4B is still loading."));
  await ask("Why?");
  expect(within(screen.getByRole("main")).getByRole("alert").textContent).toBe("Gemma 4 E4B is still loading.");
  expect(box().value).toBe("Why?");
  await press("Send");
  await ask("Why not?");
  const [first, second, third] = requestIds();
  expect(second).toBe(first);
  expect(third).not.toBe(first);
});

test("two questions that both arrive have different request ids", async () => {
  await open();
  await ask("Why?");
  await send(1, "end", message("a3", "q3"));
  vi.mocked(api.sendMessage).mockResolvedValue({ user: question("q4", "a3"), reply: waiting("a4", "q4") });
  await ask("Why?");
  expect(new Set(requestIds()).size).toBe(2);
});

test("a send whose answer got lost is not asked twice", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("offline", "The app is not running.", 0));
  await ask("Why?");
  const [request_id] = requestIds();
  stored = openChat([...talk, question("q3", "a2", "Why?"), waiting("a3", "q3", { request_id })]);
  now = status({ running: { message_id: "a3", chat_id: "1" } }); // which makes the page ask for the chat again
  await wait(10_000);
  await send(1, "end", message("a3", "q3", { request_id }));
  await press("Send");
  expect(api.sendMessage).toHaveBeenCalledTimes(1);
  expect(box().value).toBe("");
});

test("over 400,000 characters nothing is sent, and the text stays", async () => {
  await open();
  await ask("a".repeat(400_001));
  screen.getByText("This message is too long. Shorten it, or split it into parts.");
  expect(api.sendMessage).not.toHaveBeenCalled();
  expect(box().value).toHaveLength(400_001);
  await ask("a".repeat(400_000));
  expect(api.sendMessage).toHaveBeenCalledTimes(1);
});

test("with no chat open, sending makes one first, and only one when it is tried again", async () => {
  history.replaceState(null, "", "/");
  stored = openChat([]);
  vi.mocked(api.createChat).mockImplementation(async () => stored);
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("busy", "Busy."));
  await open();
  await ask("Hello");
  expect(box().value).toBe("Hello");
  expect(location.hash).toBe("");
  stored = openChat([question("q3", null, "Hello"), waiting("a3", "q3")]);
  await press("Send");
  expect(api.createChat).toHaveBeenCalledTimes(1);
  expect(vi.mocked(api.sendMessage).mock.calls.map(([id, { parent_id }]) => [id, parent_id])).toEqual([["1", null], ["1", null]]);
  expect(location.hash).toBe("#/chat/1");
  screen.getByText("Hello");
});

test("Think goes with the question, and a model without it hides the switch", async () => {
  await open();
  await press("Think");
  await ask("Why?");
  expect(sent()[0].think).toBe(true);
  now = status({ models: [gemma, { ...qwen, can_think: false }] });
  await wait(1_000);
  await wait(10_000);
  expect(screen.queryByRole("button", { name: "Think" })).toBeNull();
});

test("an edit is sent beside the old question", async () => {
  await open();
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[1]);
  const edit = screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Your question" });
  expect(edit.value).toBe("Text of q2");
  fireEvent.change(edit, { target: { value: "Better" } });
  fireEvent.click(within(screen.getByRole("group", { name: "Edit your question" })).getByRole("button", { name: "Send" }));
  await wait();
  expect(sent()).toEqual([{ text: "Better", parent_id: "a1", model: "qwen", think: false }]);
  screen.getByText("Better");
  screen.getByText("Question 2 of 2");
  expect(screen.queryByText("Text of q2")).toBeNull();
});

test("a refused edit keeps its text", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValue(refusal("too_long", "This chat is too long."));
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[0]);
  const edit = screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Your question" });
  fireEvent.change(edit, { target: { value: "Better" } });
  fireEvent.keyDown(edit, { key: "Enter" });
  await wait();
  screen.getByText("This chat is too long.");
  expect(edit.value).toBe("Better");
});

test("Retry uses the answer's own model and thinking", async () => {
  stored = openChat([talk[0], message("a1", "q1", { model: "gemma", thinking: true })]);
  await open();
  await press("Retry");
  expect(vi.mocked(api.retryMessage).mock.calls[0]).toMatchObject(["a1", { model: "gemma", think: true }]);
  screen.getByText("Answer 2 of 2");
});

test("previous shows the other branch where it was last continued", async () => {
  stored = openChat([...talk, message("a1b", "q1", { content: "Other" })]);
  await open();
  screen.getByText("Answer 2 of 2");
  expect(screen.queryByText("Text of q2")).toBeNull();
  await press("Previous answer");
  expect(vi.mocked(api.updateChat).mock.calls).toEqual([["1", { active_leaf: "a2" }]]);
  screen.getByText("Text of a2");
  screen.getByText("Answer 1 of 2");
});

test("a comparison runs, shows both, and goes on from the chosen one", async () => {
  await open();
  fireEvent.click(screen.getAllByRole("button", { name: "Compare both answers" })[1]);
  expect(api.retryMessage).not.toHaveBeenCalled();
  await press("Run it");
  expect(vi.mocked(api.retryMessage).mock.calls[0]).toMatchObject(["a2", { model: "gemma", think: false }]);
  await send(1, "state", { state: "loading", model: "gemma", estimate_s: 13.6 });
  within(screen.getByRole("region", { name: "Gemma 4 E4B" })).getByText("Loading Gemma 4 E4B, usually about 14 seconds");
  within(screen.getByRole("region", { name: "Qwen3.5 9B" })).getByText("Text of a2");
  await send(2, "end", message("r1", "q2", { model: "gemma", content: "Gemma says" }));
  screen.getByText("Gemma says");
  screen.getByText("Pick which answer to continue from.");
  const side = within(screen.getByRole("region", { name: "Qwen3.5 9B" }));
  fireEvent.click(side.getByRole("button", { name: "Continue from this one" }));
  await wait();
  expect(vi.mocked(api.updateChat).mock.calls).toEqual([["1", { active_leaf: "a2" }]]);
  expect(screen.queryByText("Gemma says")).toBeNull();
  screen.getByText("Answer 1 of 2");
});

test("a comparison that is already there opens without a second run", async () => {
  stored = openChat([talk[0], message("a1", "q1"), message("g", "q1", { model: "gemma", content: "Gemma says" })], "a1");
  await open();
  await press("Compare both answers");
  screen.getByText("Gemma says");
  screen.getByText("Text of a1");
  expect(api.retryMessage).not.toHaveBeenCalled();
});

test("Stop ends the answer and keeps its text", async () => {
  await open();
  await ask("Why?");
  vi.mocked(api.stopMessage).mockResolvedValue(message("a3", "q3", { state: "stopped", content: "Bec" }));
  await wait(1_000);
  vi.spyOn(performance, "now").mockReturnValue(1e9);
  await press("Stop");
  expect(vi.mocked(api.stopMessage).mock.calls).toEqual([["a3"]]);
  answer(/Qwen/, 2).getByText("Stopped");
  answer(/Qwen/, 2).getByText("Bec");
  expect(FakeStream.last.closed).toBe(true);
});

test("a stream that is refused says why, from the chat itself", async () => {
  await open();
  await ask("Why?");
  vi.mocked(api.getChat).mockRejectedValue(refusal("not_found", "That is not here any more.", 404));
  FakeStream.status = 404;
  FakeStream.last.drop();
  await wait(500);
  screen.getByText("That is not here any more.");
  screen.getByText("Pick a chat, or start a new one.");
});

test("an answer that another tab asked for shows up here", async () => {
  await open();
  stored = openChat([...talk, question("q3", "a2", "From the other tab"), waiting("a3", "q3")]);
  now = status({ running: { message_id: "a3", chat_id: "1" } });
  await wait(10_000);
  screen.getByText("From the other tab");
  button("Stop");
});

test("copies the text and says so for a moment", async () => {
  const writeText = vi.fn(async () => {});
  vi.stubGlobal("navigator", { clipboard: { writeText } });
  stored = openChat([talk[0], message("a1", "q1", { content: "**Bold**" })]);
  await open();
  await press("Copy");
  expect(writeText.mock.calls).toEqual([["**Bold**"]]);
  button("Copied");
  await wait(2_000);
  button("Copy");
});

test("new text does not parse the earlier answers again", async () => {
  await open();
  const before = screen.getByText("Text of a1");
  await ask("Why?");
  await send(1, "text", { text: "One" });
  await send(2, "text", { text: " two" });
  screen.getByText("One two");
  expect(screen.getByText("Text of a1")).toBe(before);
});
