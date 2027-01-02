/* The conversation inside the whole page, against a stand-in for the API. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { adding, chat, choose, FakeStream, gemma, message, openChat, question, qwen, status } from "./fixtures";
import type { Message, OpenChat, Status } from "./types";

vi.mock("./api", async (original) => {
  const real = await original<typeof api>();
  return { ApiError: real.ApiError, isConnection: real.isConnection, followMessage: real.followMessage, getStatus: vi.fn(), listChats: vi.fn(),
    createChat: vi.fn(), deleteChat: vi.fn(), deleteEmptyChat: vi.fn(), getChat: vi.fn(), updateChat: vi.fn(), sendMessage: vi.fn(), retryMessage: vi.fn(), stopMessage: vi.fn(),
    loadModel: vi.fn(), listProjects: vi.fn() };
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
  vi.mocked(api.listProjects).mockResolvedValue([]);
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
  expect(sent()).toEqual([{ text: "Why?", parent_id: "a2", model: "qwen", think: false, follow: true }]);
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
  now = status({ loading: "gemma" });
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
  now = status({ running: { message_id: "a3", chat_id: "1", model: "qwen" }, revision: 2 }); // which makes the page ask for the chat again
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
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("offline", "The app is not running.", 0)); // so it may have arrived
  await open();
  await ask("Hello");
  expect(box().value).toBe("Hello");
  expect(api.deleteEmptyChat).not.toHaveBeenCalled();
  expect(location.hash).toBe("#/chat/1");
  stored = openChat([question("q3", null, "Hello"), waiting("a3", "q3")]);
  await press("Send");
  expect(api.createChat).toHaveBeenCalledTimes(1);
  expect(vi.mocked(api.sendMessage).mock.calls.map(([id, { parent_id }]) => [id, parent_id])).toEqual([["1", null], ["1", null]]);
  expect(location.hash).toBe("#/chat/1");
  screen.getByText("Hello");
});

test("a refused first question leaves no empty chat, and stays at the box with why", async () => {
  history.replaceState(null, "", "/");
  stored = openChat([]);
  vi.mocked(api.createChat).mockImplementation(async () => stored);
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("too_long", "This is too long for Qwen3.5 9B."));
  await open();
  box().focus();
  await ask("Hello");
  expect(vi.mocked(api.deleteEmptyChat).mock.calls).toEqual([["1"]]);
  expect(location.hash).toBe("");
  screen.getByText("Ask something, or pick a chat.");
  expect(within(screen.getByRole("main")).getByRole("alert").textContent).toBe("This is too long for Qwen3.5 9B.");
  expect(box().value).toBe("Hello");
  expect(document.activeElement).toBe(box());
  stored = openChat([question("q3", null, "Hello"), waiting("a3", "q3")]);
  await press("Send");
  expect(api.createChat).toHaveBeenCalledTimes(2);
  expect(location.hash).toBe("#/chat/1");
  expect(box().value).toBe("");
});

test.each([
  ["got a question elsewhere", refusal("not_empty", "This chat has a question in it.")],
  ["cannot be deleted", refusal("failed", "Something went wrong.", 500)],
])("a new chat that %s is kept when its first question is refused", async (_name, why) => {
  history.replaceState(null, "", "/");
  vi.mocked(api.createChat).mockResolvedValue(openChat([]));
  vi.mocked(api.deleteEmptyChat).mockRejectedValue(why);
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("busy", "Busy."));
  await open();
  await ask("Hello");
  expect(api.deleteChat).not.toHaveBeenCalled(); // that one would take the other question along
  expect(location.hash).toBe("#/chat/1");
  expect(box().value).toBe("Hello");
});

test("while the model server starts again nothing can be sent, and the page says why", async () => {
  await open();
  await press("New chat");
  fireEvent.change(box(), { target: { value: "Hello" } });
  now = status({ adding: adding({ state: "starting", can_cancel: false }) });
  await wait(10_000);
  const blocked = screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Wait until Gemma 3 12B is in the list." });
  fireEvent.keyDown(blocked, { key: "Enter" });
  await wait();
  expect(button("Send").disabled).toBe(true);
  expect(api.createChat).not.toHaveBeenCalled();
  now = status({ adding: adding({ state: "done", model_id: "new", can_cancel: false, stored: true }) });
  await wait(1_000);
  expect(box().value).toBe("Hello");
  expect(button("Send").disabled).toBe(false);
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
  expect(sent()).toEqual([{ text: "Better", parent_id: "a1", model: "qwen", think: false, follow: false }]);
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
  stored = openChat([...talk, message("r1", "q2", { model: "gemma", content: "Gemma says" })]);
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
  screen.getByText("This chat was deleted in another window.");
  screen.getByText("Ask something, or pick a chat.");
});

test("an answer that another tab asked for shows up here", async () => {
  await open();
  stored = openChat([...talk, question("q3", "a2", "From the other tab"), waiting("a3", "q3")]);
  now = status({ running: { message_id: "a3", chat_id: "1", model: "qwen" }, revision: 2 });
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

// -- the same chat in another window

test("a follow-up from a chat that moved on shows what was missed and keeps the text", async () => {
  await open();
  const moved = "This chat has moved on in another window. It is up to date now, and your text is still in the box.";
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("moved_on", moved));
  stored = openChat([...talk, question("x", "a2", "From the other tab"), message("y", "x")]);
  await ask("Why?");
  expect(inMain().getByRole("alert").textContent).toBe(moved);
  screen.getByText("From the other tab");
  expect(box().value).toBe("Why?");
  await press("Send");
  expect(sent().map(({ parent_id }) => parent_id)).toEqual(["a2", "y"]);
  expect(new Set(requestIds()).size).toBe(2);
});

test("a new revision brings the chat again, once, and leaves a live answer alone", async () => {
  await open();
  await ask("Why?");
  await send(1, "text", { text: "One" });
  const streams = FakeStream.all.length;
  stored = { ...openChat([...talk, question("q3", "a2", "Why?"), waiting("a3", "q3", { state: "writing", content: "On" }),
    message("z", "q1", { content: "Elsewhere" })], "a3") };
  now = status({ running: { message_id: "a3", chat_id: "1", model: "qwen" }, revision: 2 });
  await wait(10_000);
  screen.getByText("Answer 1 of 2"); // the chat was read again
  const asked = vi.mocked(api.getChat).mock.calls.length;
  await send(2, "text", { text: " two" });
  screen.getByText("One two");
  await wait(20_000);
  expect(api.getChat).toHaveBeenCalledTimes(asked);
  expect(FakeStream.all).toHaveLength(streams);
});

test("a branch arrow in a window that is out of date shows what came after, and the next send works", async () => {
  const other = message("b1", "q1");
  stored = openChat([talk[0], talk[1], other]);
  await open();
  stored = openChat([talk[0], talk[1], other, talk[2], talk[3]]); // asked after a1 in the other window
  vi.mocked(api.updateChat).mockImplementation(async () => stored); // the app goes on from a1 to a2
  await press("Previous answer");
  expect(vi.mocked(api.updateChat).mock.calls).toEqual([["1", { active_leaf: "a1" }]]);
  screen.getByText("Text of a2");
  await ask("Why?");
  expect(sent().map(({ parent_id }) => parent_id)).toEqual(["a2"]);
});

test("a branch step that is answered after a newer change here does not undo that change", async () => {
  stored = openChat([talk[0], talk[1], waiting("b1", "q1")]);
  await open();
  let arrive = (_: OpenChat) => {};
  vi.mocked(api.updateChat).mockImplementation(() => new Promise((resolve) => { arrive = resolve; }));
  await press("Previous answer");
  const old = { ...stored, active_leaf: "a1" };
  stored = openChat([talk[0], talk[1], message("b1", "q1")], "a1");
  await send(1, "end", message("b1", "q1"));
  arrive(old);
  await wait();
  screen.getByText("Answer 1 of 2");
  button("Send"); // not Stop: b1 is still over
});

test("a chat read that failed after a new revision is tried again at the next status, not faster", async () => {
  await open();
  const reads = () => vi.mocked(api.getChat).mock.calls.length;
  const before = reads();
  vi.mocked(api.getChat).mockRejectedValue(offline());
  stored = openChat([...talk, question("x", "a2", "From the other tab"), message("y", "x")]);
  now = status({ revision: 2 });
  await wait(10_000);
  expect(reads() - before).toBeLessThanOrEqual(2); // only the first failure asks for the status at once
  const seen: number[] = [];
  for (let i = 0; i < 3; i += 1) { await wait(10_000); seen.push(reads() - before); }
  expect(seen).toEqual([3, 4, 5]); // one for each status
  vi.mocked(api.getChat).mockImplementation(async () => stored);
  await wait(10_000);
  screen.getByText("From the other tab");
  const done = reads();
  await wait(30_000);
  expect(reads()).toBe(done);
});

test("an answer whose end is first seen in the chat itself is announced too", async () => {
  await open();
  await ask("Why?");
  stored = openChat([...talk, question("q3", "a2", "Why?"), message("a3", "q3")]);
  now = status({ revision: 2 });
  await wait(10_000);
  expect(screen.getByRole("status").textContent).toBe("The answer is ready");
});

const deletedElsewhere = () => {
  vi.mocked(api.getChat).mockRejectedValue(refusal("not_found", "That is not here any more.", 404));
  vi.mocked(api.listChats).mockResolvedValue([]);
  now = status({ revision: 2 });
};

test("a chat deleted in another window gives way to the start screen, which keeps what was typed", async () => {
  await open();
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[0]); // unchanged, so nothing typed
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[0]);
  fireEvent.change(screen.getAllByRole("textbox", { name: "Your question" })[1], { target: { value: "Half an edit" } });
  fireEvent.change(box(), { target: { value: "Half a thought" } });
  box().focus();
  deletedElsewhere();
  await wait(10_000);
  expect(screen.getByRole("alert").textContent).toBe("This chat was deleted in another window.");
  screen.getByText("Ask something, or pick a chat.");
  screen.getByText("No chats yet.");
  expect(location.hash).toBe("");
  expect(box().value).toBe("Half a thought\n\nHalf an edit");
  expect(document.activeElement).toBe(box());
});

test("a question sent into a chat that was deleted in another window stays on the start screen", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValue(refusal("not_found", "That is not here any more.", 404));
  deletedElsewhere();
  now = status();
  await ask("Why?");
  expect(screen.getByRole("alert").textContent).toBe("This chat was deleted in another window.");
  expect(box().value).toBe("Why?");
});

test("a refusal because of another answer goes away once that has ended, at the box and beside an edit", async () => {
  await open();
  const busy = 'Qwen3.5 9B is still answering in "Second". Wait for it, or stop it.';
  vi.mocked(api.sendMessage).mockRejectedValue(refusal("busy", busy));
  now = status({ running: { message_id: "m", chat_id: "2", model: "qwen" } });
  await ask("Why?");
  await edit(0, "Better");
  await wait(5_000);
  expect(screen.getAllByText(busy)).toHaveLength(2);
  now = status();
  await wait(1_000);
  expect(screen.queryByText(busy)).toBeNull();
  expect(box().value).toBe("Why?");
});

// -- while two answers are compared

const pair = () => [talk[0], message("a1", "q1"), message("g1", "q1", { model: "gemma" }), question("q2", "a1"), message("a2", "q2"),
  message("g2", "q2", { model: "gemma", content: "Gemma says" })];
const comparing = () => screen.queryByRole("region", { name: "Gemma 4 E4B" }) !== null;
async function openPair() {
  stored = openChat(pair(), "a2");
  await open();
  fireEvent.click(screen.getAllByRole("button", { name: "Compare both answers" })[1]);
  await wait();
  expect(comparing()).toBe(true);
}
async function edit(at: number, text: string) {
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[at]);
  const field = screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Your question" });
  fireEvent.change(field, { target: { value: text } });
  fireEvent.keyDown(field, { key: "Enter" });
  await wait();
  return field;
}

test("an edit during a comparison closes it and shows the new question", async () => {
  await openPair();
  await edit(1, "Better");
  expect(comparing()).toBe(false);
  screen.getByText("Better");
});

test("a refused edit during a comparison leaves it open", async () => {
  await openPair();
  vi.mocked(api.sendMessage).mockRejectedValue(refusal("busy", "Busy."));
  await edit(1, "Better");
  expect(comparing()).toBe(true);
});

test("a retry above a comparison closes it and shows the new answer", async () => {
  await openPair();
  fireEvent.click(screen.getAllByRole("button", { name: "Retry" })[0]);
  await wait();
  expect(comparing()).toBe(false);
  screen.getByText("Answer 3 of 3");
});

test("a branch arrow above a comparison closes it and shows that branch", async () => {
  await openPair();
  await press("Next answer");
  expect(comparing()).toBe(false);
  screen.getByText("Text of g1");
});

test("a side that failed is tried again inside the comparison", async () => {
  stored = openChat([talk[0], message("a1", "q1", { finish_reason: "length" }), message("g1", "q1", { model: "gemma" })], "a1");
  await open();
  await press("Compare both answers");
  await press("Retry");
  expect(comparing()).toBe(true);
  expect(document.activeElement).toBe(screen.getByRole("region", { name: "Qwen3.5 9B" }));
});

// -- where the keyboard and the view are after something is done

test("after Retry and after a sent edit the keyboard is at the new answer", async () => {
  await open();
  screen.getAllByRole("button", { name: "Retry" })[1].focus();
  fireEvent.click(screen.getAllByRole("button", { name: "Retry" })[1]);
  await wait();
  expect(document.activeElement?.id).toBe("answer-r1");
  await send(1, "end", message("r1", "q2"));
  await edit(1, "Better");
  await wait(100);
  expect(document.activeElement?.id).toBe("answer-a3");
});

test("a refused retry on a picked model leaves the keyboard at its button", async () => {
  now = status({ models: [gemma, qwen, { ...gemma, id: "phi", label: "Phi 5" }] });
  await open();
  vi.mocked(api.retryMessage).mockRejectedValue(refusal("busy", "Busy."));
  fireEvent.click(screen.getAllByRole("button", { name: "Retry on another model" })[1]);
  const choice = button("Phi 5");
  choice.focus();
  fireEvent.click(choice);
  await wait();
  expect(document.activeElement).toBe(screen.getAllByRole("button", { name: "Retry on another model" })[1]);
});

test("the first branch arrow keeps the keyboard when there is nothing before it", async () => {
  stored = openChat([talk[0], message("a1", "q1"), message("b1", "q1")]);
  await open();
  button("Previous answer").focus();
  await press("Previous answer");
  expect(button("Previous answer").disabled).toBe(false); // a disabled button loses the focus in a browser
  await press("Previous answer");
  expect(api.updateChat).toHaveBeenCalledTimes(1);
});

test("after the first question the keyboard is still at the box", async () => {
  history.replaceState(null, "", "/");
  stored = openChat([question("q3", null, "Hello"), waiting("a3", "q3")]); // as the app has it once it was asked
  vi.mocked(api.createChat).mockResolvedValue(openChat([]));
  await open();
  box().focus();
  await ask("Hello");
  screen.getByText("Hello");
  expect(document.activeElement).toBe(box());
});

test("the view goes to the end only once an edit or a retry has worked", async () => {
  let resized = () => {};
  vi.stubGlobal("ResizeObserver", class {
    constructor(callback: () => void) { resized = callback; }
    observe() {}
    disconnect() {}
  });
  await open();
  const log = document.querySelector<HTMLElement>(".log")!;
  log.style.overflowY = "auto";
  Object.defineProperties(log, { scrollHeight: { value: 5_000 }, clientHeight: { value: 500 }, scrollTop: { value: 1_000, writable: true } });
  fireEvent.scroll(log);
  log.scrollTop = 100; // up to an earlier question
  fireEvent.scroll(log);
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("too_long", "Too long."));
  vi.mocked(api.retryMessage).mockRejectedValueOnce(refusal("busy", "Busy."));
  const field = await edit(0, "Better");
  resized();
  expect(log.scrollTop).toBe(100);
  fireEvent.click(screen.getAllByRole("button", { name: "Retry" })[0]);
  await wait();
  resized();
  expect(log.scrollTop).toBe(100);
  fireEvent.keyDown(field, { key: "Enter" });
  await wait();
  resized();
  expect(log.scrollTop).toBe(5_000);
});

test("text that arrives in a comparison does not scroll its question away", async () => {
  let resized = () => {};
  vi.stubGlobal("ResizeObserver", class {
    constructor(callback: () => void) { resized = callback; }
    observe() {}
    disconnect() {}
  });
  await openPair();
  const log = document.querySelector<HTMLElement>(".log")!;
  log.style.overflowY = "auto";
  Object.defineProperties(log, { scrollHeight: { value: 510, writable: true }, clientHeight: { value: 500 }, scrollTop: { value: 10, writable: true } });
  fireEvent.scroll(log); // so little text that this is the end
  Object.assign(log, { scrollHeight: 5_000 });
  resized();
  expect(log.scrollTop).toBe(10);
});

test("why an edit was refused stands beside it, not at the box", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValue(refusal("too_long", "This chat is too long."));
  const field = await edit(0, "Better");
  const group = screen.getByRole("group", { name: "Edit your question" });
  expect(within(group).getByRole("alert").textContent).toBe("This chat is too long.");
  expect(screen.getAllByRole("alert")).toHaveLength(1);
  expect(field.value).toBe("Better");
});

// -- text that is not sent yet

test("text stays with its chat while another one is open, and only in memory", async () => {
  vi.mocked(api.listChats).mockImplementation(async () => [chat("1", "First"), chat("2", "Second")]);
  await open();
  fireEvent.change(box(), { target: { value: "Half a thought" } });
  await press("Second");
  expect(box().value).toBe("");
  await press("First");
  expect(box().value).toBe("Half a thought");
  expect(JSON.stringify({ ...localStorage, ...sessionStorage })).not.toContain("Half");
});

test("a question sent just before + goes into its own chat, which + then shows", async () => {
  history.replaceState(null, "", "/");
  let made = (_chat: OpenChat) => {};
  vi.mocked(api.createChat).mockImplementation(() => new Promise((resolve) => { made = resolve; }));
  await open();
  await ask("Hello");
  await press("New chat");
  expect(document.activeElement).toBe(box());
  stored = openChat([]);
  await act(async () => made(stored));
  await wait();
  expect(api.createChat).toHaveBeenCalledTimes(1);
  expect(vi.mocked(api.sendMessage).mock.calls.map(([id, { text }]) => [id, text])).toEqual([["1", "Hello"]]);
  expect(location.hash).toBe("#/chat/1");
  expect(box().value).toBe("");
});

test("a chat that could not be made says so at the box, keeps the question, and works the next time", async () => {
  history.replaceState(null, "", "/");
  vi.mocked(api.createChat).mockRejectedValueOnce(refusal("failed", "No room.", 500)).mockResolvedValue(openChat([]));
  await open();
  await ask("Hello");
  expect(within(screen.getByRole("main")).getByRole("alert").textContent).toBe("No room.");
  expect(box().value).toBe("Hello");
  stored = openChat([question("q3", null, "Hello"), waiting("a3", "q3")]);
  await press("Send");
  expect(location.hash).toBe("#/chat/1");
  expect(api.sendMessage).toHaveBeenCalledTimes(1);
});

test("a chat made late leaves the one opened meanwhile, with what is typed there", async () => {
  history.replaceState(null, "", "/");
  vi.mocked(api.listChats).mockImplementation(async () => [chat("1", "First"), chat("2", "Second")]);
  let made = (_chat: OpenChat) => {};
  vi.mocked(api.createChat).mockImplementation(() => new Promise((resolve) => { made = resolve; }));
  await open();
  await ask("Hello");
  await press("Second");
  fireEvent.change(box(), { target: { value: "For the second" } });
  await act(async () => made(openChat([])));
  await wait();
  expect(location.hash).toBe("#/chat/2");
  expect(box().value).toBe("For the second");
});

// -- lost connections and old ends

const offline = () => refusal("offline", "The app is not running.", 0);
const inMain = () => within(screen.getByRole("main"));

test("a lost connection is said once, also after another try, and not any more when the app is back", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValue(offline());
  vi.mocked(api.getStatus).mockRejectedValueOnce(offline()).mockRejectedValueOnce(offline());
  for (let time = 0; time < 2; time += 1) {
    await ask("Why?");
    within(screen.getByRole("banner")).getByText("The app is not running.");
    expect(inMain().queryByRole("alert")).toBeNull();
  }
  await wait(10_000);
  expect(screen.queryByText("The app is not running.")).toBeNull();
  expect(box().value).toBe("Why?");
});

test.each([
  ["a send", () => { fireEvent.change(box(), { target: { value: "Why?" } }); fireEvent.click(button("Send")); }],
  ["Retry", () => fireEvent.click(screen.getAllByRole("button", { name: "Retry" })[0])],
  ["an arrow", () => fireEvent.click(button("Next answer"))],
])("%s that failed says so when the app is reachable again at once, until something is typed", async (_name, act) => {
  stored = openChat([talk[0], message("a1", "q1"), message("b1", "q1")], "a1");
  for (const call of [api.sendMessage, api.retryMessage, api.updateChat]) vi.mocked(call).mockRejectedValue(offline());
  await open();
  act();
  await wait();
  await wait(20_000); // the status works all the time
  expect(inMain().getByRole("alert").textContent).toBe("The app is not running.");
  fireEvent.change(box(), { target: { value: "Why not?" } });
  expect(screen.queryByRole("alert")).toBeNull();
});

test("Stop that failed says so", async () => {
  stored = openChat([talk[0], waiting("a1", "q1")]);
  vi.mocked(api.stopMessage).mockRejectedValue(offline());
  await open();
  await press("Stop");
  expect(inMain().getByRole("alert").textContent).toBe("The app is not running.");
});

test("an edit that found no app says so beside it, until the app is back after an outage", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValue(offline());
  const field = await edit(0, "Better");
  const group = within(screen.getByRole("group", { name: "Edit your question" }));
  await wait(10_000);
  expect(group.getByRole("alert").textContent).toBe("The app is not running.");
  vi.mocked(api.getStatus).mockRejectedValueOnce(offline());
  await wait(10_000);
  expect(screen.getAllByText("The app is not running.")).toHaveLength(1); // the header says it now
  await wait(10_000);
  expect(group.queryByRole("alert")).toBeNull();
  expect(field.value).toBe("Better");
});

// -- a send whose answer got lost

const twoChats = () => {
  vi.mocked(api.listChats).mockImplementation(async () => [chat("1", "First"), chat("2", "Second")]);
  vi.mocked(api.getChat).mockImplementation(async (id) => (id === "1" ? stored : { ...openChat([]), id }));
};

test("a lost send keeps its request id while another chat is open", async () => {
  twoChats();
  await open();
  vi.mocked(api.sendMessage).mockRejectedValueOnce(offline());
  await ask("Why?");
  await press("Second");
  await press("First");
  expect(box().value).toBe("Why?");
  await press("Send");
  const [first, second] = requestIds();
  expect(second).toBe(first);
});

test("text that had arrived after all is gone when its chat is opened again", async () => {
  twoChats();
  await open();
  vi.mocked(api.sendMessage).mockRejectedValueOnce(offline());
  await ask("Why?");
  await press("Second");
  stored = openChat([...talk, question("q3", "a2", "Why?"), message("a3", "q3", { request_id: requestIds()[0] })]);
  await press("First");
  screen.getByText("Text of a3");
  expect(box().value).toBe("");
});

test("a lost send that had arrived, sent again on another setting, is shown and not asked twice", async () => {
  now = status({ models: [gemma, { ...qwen, can_think: true }] });
  await open();
  vi.mocked(api.sendMessage).mockRejectedValueOnce(offline());
  await ask("Why?");
  const [request_id] = requestIds();
  stored = openChat([...talk, question("q3", "a2", "Why?"), message("a3", "q3", { request_id })]);
  vi.mocked(api.sendMessage).mockRejectedValueOnce(refusal("moved_on", "This chat has moved on."));
  await press("Think");
  await press("Send");
  expect(sent().map(({ think }) => think)).toEqual([false, true]);
  expect(new Set(requestIds()).size).toBe(2);
  screen.getByText("Text of a3");
  expect(box().value).toBe("");
  expect(screen.queryByRole("alert")).toBeNull();
  await press("Send");
  expect(api.sendMessage).toHaveBeenCalledTimes(2);
});

test("text changed after a lost send stays when that send had arrived", async () => {
  twoChats();
  await open();
  vi.mocked(api.sendMessage).mockRejectedValueOnce(offline());
  await ask("Why?");
  fireEvent.change(box(), { target: { value: "Why not?" } });
  await press("Second");
  stored = openChat([...talk, question("q3", "a2", "Why?"), message("a3", "q3", { request_id: requestIds()[0] })]);
  await press("First");
  screen.getByText("Text of a3");
  expect(box().value).toBe("Why not?");
});

test("an arrived send takes its failure away, and the text only from where it was sent", async () => {
  await open();
  vi.mocked(api.sendMessage).mockRejectedValueOnce(offline());
  fireEvent.change(box(), { target: { value: "Better" } });
  await edit(1, "Better");
  screen.getByRole("alert");
  stored = openChat([...talk, question("q3", "a1", "Better"), waiting("a3", "q3", { request_id: requestIds()[0] })]);
  now = status({ running: { message_id: "a3", chat_id: "1", model: "qwen" }, revision: 2 });
  await wait(10_000);
  expect(screen.queryByRole("group", { name: "Edit your question" })).toBeNull();
  expect(screen.queryByRole("alert")).toBeNull();
  expect(box().value).toBe("Better");
});

test("an open edit stays with its question while another chat is open", async () => {
  twoChats();
  await open();
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[0]);
  const field = () => screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Your question" });
  expect(document.activeElement).toBe(field());
  fireEvent.change(field(), { target: { value: "Half an edit" } });
  await press("Second");
  expect(screen.queryByRole("textbox", { name: "Your question" })).toBeNull();
  await press("First");
  expect(field().value).toBe("Half an edit");
  expect(document.activeElement).toBe(screen.getByRole("main")); // not taken by the edit box
  await press("Cancel");
  await press("Second");
  await press("First");
  expect(screen.queryByRole("textbox", { name: "Your question" })).toBeNull();
});

test("Retry works again after one whose answer got lost had arrived", async () => {
  await open();
  vi.mocked(api.retryMessage).mockRejectedValueOnce(refusal("offline", "The app is not running.", 0));
  const retry = async () => { fireEvent.click(screen.getAllByRole("button", { name: "Retry" })[1]); await wait(); };
  await retry();
  const { request_id } = vi.mocked(api.retryMessage).mock.calls[0][1];
  stored = openChat([...talk, waiting("r0", "q2", { request_id })]);
  now = status({ running: { message_id: "r0", chat_id: "1", model: "qwen" }, revision: 2 });
  await wait(10_000);
  await send(1, "end", message("r0", "q2", { request_id }));
  stored = openChat([...talk, message("r0", "q2", { request_id })]);
  now = status({ revision: 2 });
  await press("Previous answer");
  await retry();
  expect(vi.mocked(api.retryMessage).mock.calls[1][0]).toBe("a2");
  expect(vi.mocked(api.retryMessage).mock.calls[1][1].request_id).not.toBe(request_id);
  screen.getByText("Answer 3 of 3");
});

test("an old answer without a saved end gets it, also while a newer one runs", async () => {
  stored = openChat([talk[0], waiting("a1", "q1", { state: "writing", content: "Half" }), question("q2", "a1"), waiting("a2", "q2")]);
  await open();
  const [old, live] = ["a1", "a2"].map((id) => FakeStream.all.filter(({ url, closed }) => url.includes(`/${id}/`) && !closed));
  expect([old.length, live.length]).toEqual([1, 1]);
  live[0].send(1, "text", { text: "New text" });
  old[0].send(1_000, "end", message("a1", "q1", { state: "interrupted", content: "Half" }));
  await wait();
  await wait(200);
  screen.getByText("Interrupted when the app closed");
  screen.getByText("New text");
  button("Stop");
});

const nothingChosen = () => { now = status({ models: [gemma, { ...qwen, state: "off" }] }); };

test("with nothing chosen a chat can be read, copied and stepped through, and an edit says what is missing", async () => {
  nothingChosen();
  stored = openChat([talk[0], message("a1", "q1"), message("b1", "q1")], "a1");
  await open();
  screen.getByText("Text of a1");
  button("Copy");
  await press("Next answer");
  expect(api.updateChat).toHaveBeenCalledTimes(1);
  await press("Edit");
  const group = within(screen.getByRole("group", { name: "Edit your question" }));
  group.getByText("Choose a model first.");
  expect(group.getByRole<HTMLButtonElement>("button", { name: "Send" }).disabled).toBe(true);
  choose("qwen");
  await wait();
  expect(group.getByRole<HTMLButtonElement>("button", { name: "Send" }).disabled).toBe(false);
});

test("with nothing chosen Retry uses the answer's model, which is then the chosen one", async () => {
  nothingChosen();
  await open();
  fireEvent.click(screen.getAllByRole("button", { name: "Retry" })[1]);
  now = status({ models: [gemma, { ...qwen, state: "loading" }], loading: "qwen" });
  await wait();
  expect(vi.mocked(api.retryMessage).mock.calls[0]).toMatchObject(["a2", { model: "qwen" }]);
  await wait(1_000);
  expect(screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" }).value).toBe("qwen");
});

test("with nothing chosen a comparison runs on the model its button names", async () => {
  nothingChosen();
  await open();
  fireEvent.click(screen.getAllByRole("button", { name: "Compare both answers" })[1]);
  await press("Run it");
  expect(vi.mocked(api.retryMessage).mock.calls[0]).toMatchObject(["a2", { model: "gemma" }]);
  screen.getByRole("region", { name: "Gemma 4 E4B" });
});

test("with no model installed the box says to add one", async () => {
  now = status({ models: [] });
  await open();
  screen.getByRole("textbox", { name: "Add a model first." });
});

// -- the dropdown follows the model at work

const dropdown = () => screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" });
const running = { message_id: "r1", chat_id: "1", model: "qwen" };

test("Retry on another model puts that model in the dropdown, from its load to after its answer", async () => {
  stored = openChat([talk[0], message("a1", "q1")]);
  now = status({ models: [{ ...gemma, can_think: false }, qwen] });
  await open();
  button("Think");
  now = { ...now, running }; // the first status after it can still show the model before
  await press("Retry on Gemma 4 E4B");
  expect(dropdown().value).toBe("gemma");
  expect(screen.queryByRole("button", { name: "Think" })).toBeNull();
  now = { ...now, models: [{ ...gemma, state: "loading" }, { ...qwen, state: "off" }], loading: "gemma" };
  await wait(1_000);
  expect(dropdown().value).toBe("gemma");
  screen.getByText("Loading, usually about 14 seconds");
  now = status({ models: [{ ...gemma, state: "ready" }, { ...qwen, state: "off" }] });
  await send(1, "end", message("r1", "q1", { model: "gemma" }));
  expect(dropdown().value).toBe("gemma");
  screen.getByText("Loaded and ready");
  expect(api.loadModel).not.toHaveBeenCalled();
});

test("a refused Retry leaves the dropdown as it was", async () => {
  stored = openChat([talk[0], message("a1", "q1")]);
  await open();
  now = status({ running: { message_id: "m", chat_id: "2", model: "qwen" } });
  vi.mocked(api.retryMessage).mockRejectedValueOnce(refusal("busy", "Qwen3.5 9B is still answering."));
  await press("Retry on Gemma 4 E4B");
  await wait(2_000);
  screen.getByText("Qwen3.5 9B is still answering.");
  expect(dropdown().value).toBe("qwen");
});

test("an answer on the loaded model puts it back in the dropdown after a refused pick", async () => {
  stored = openChat([talk[0], message("a1", "q1")]);
  await open();
  vi.mocked(api.loadModel).mockRejectedValueOnce(refusal("bench_busy", "The benchmark is using the card."));
  choose("gemma");
  await wait();
  expect(dropdown().value).toBe("gemma");
  await press("Retry");
  expect(dropdown().value).toBe("qwen");
});

test("a comparison, and Retry in it, put their model in the dropdown", async () => {
  stored = openChat([talk[0], message("a1", "q1", { finish_reason: "length" })]);
  await open();
  await press("Compare both answers");
  expect(dropdown().value).toBe("qwen");
  await press("Run it");
  expect(dropdown().value).toBe("gemma");
  await send(1, "end", message("r1", "q1", { model: "gemma" }));
  vi.mocked(api.retryMessage).mockResolvedValueOnce(waiting("r2", "q1"));
  fireEvent.click(within(screen.getByRole("region", { name: "Qwen3.5 9B" })).getByRole("button", { name: /^Retry/ }));
  await wait();
  expect(dropdown().value).toBe("qwen");
});
