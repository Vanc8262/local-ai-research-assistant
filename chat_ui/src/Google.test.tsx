/* Public chats and Google's models inside the whole page, against a stand-in for the API. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { catchUp, chat, choose, fakeDialogs, gemma, held, helium, leaving, lite, message, noteLine, notePage, openChat, openProject, project, question, qwen, searched,
  status } from "./fixtures";
import * as where from "./outside";
import type { Chat, Message, OpenChat, Project, Status } from "./types";

vi.mock("./outside", async (original) => ({ ...await original<typeof where>(), isOutside: vi.fn(() => false) }));
vi.mock("./PairGate", () => ({ PairGate: ({ children }: { children: unknown }) => children }));
vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, getStatus: vi.fn(), listChats: vi.fn(), createChat: vi.fn(), getChat: vi.fn(), updateChat: vi.fn(),
    sendMessage: vi.fn(), retryMessage: vi.fn(), followMessage: vi.fn(), listProjects: vi.fn(), getProject: vi.fn(), loadModel: vi.fn(),
    deleteEmptyChat: vi.fn(), getNotes: vi.fn(), getCatchUp: vi.fn(), getChanges: vi.fn(), getDraft: vi.fn(), makeChatPrivate: vi.fn(),
    makeChatPublic: vi.fn(), makeProjectPrivate: vi.fn(), makeProjectPublic: vi.fn(), getLeaving: vi.fn(), markNote: vi.fn() };
});

const LITE = lite.id;
let now: Status;
let chats: Chat[];
let projects: Project[];
let stored: Record<string, OpenChat>;
let take: (event: { id: number; kind: string; data: string }) => void;

const asked = (id: string, parent: string | null, changes: Partial<Message> = {}) => ({ ...question(id, parent), mark: "cloud" as const, ...changes });
const byGemini = (id: string, parent: string, changes: Partial<Message> = {}) =>
  message(id, parent, { model: LITE, mark: "cloud", sent_out: 1, load_s: null, ...changes });
function keep(id: string, messages: Message[], changes: Partial<Chat> = {}) {
  const row = chat(id, `Chat ${id}`, { project_id: "p", privacy: "public", ...changes });
  chats = [...chats.filter((one) => one.id !== id), row];
  stored[id] = { ...openChat(messages), ...row, messages };
}

beforeEach(() => {
  vi.useFakeTimers();
  fakeDialogs();
  history.replaceState(null, "", "/#/project/p");
  now = status({ cloud: [lite, helium] });
  projects = [project("p", "Garden", { privacy: "public" }), project("q", "House")];
  chats = [];
  stored = {};
  keep("out", [], { project_id: null, privacy: "private" });
  keep("open", [asked("q1", null), byGemini("a1", "q1")]);
  keep("shut", [question("q1", null), message("a1", "q1")], { privacy: "private" });
  vi.mocked(where.isOutside).mockReturnValue(false);
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now }));
  vi.mocked(api.listChats).mockImplementation(async () => chats);
  vi.mocked(api.listProjects).mockImplementation(async () => projects);
  vi.mocked(api.getProject).mockImplementation(async (id) => openProject(id, id === "p" ? "Garden" : "House",
    { privacy: projects.find((one) => one.id === id)!.privacy }));
  vi.mocked(api.getChat).mockImplementation(async (id) => stored[id]);
  vi.mocked(api.createChat).mockImplementation(async (project_id = null, isPublic = false) => {
    keep("new", [], { project_id, privacy: isPublic ? "public" : "private" });
    return stored.new;
  });
  vi.mocked(api.sendMessage).mockImplementation(async (id, ask) => {
    const user = asked("q9", ask.parent_id, { content: ask.text });
    const reply = message("a9", "q9", { state: "waiting", content: "", model: ask.model });
    stored[id] = { ...stored[id], messages: [...stored[id].messages, user, reply], active_leaf: reply.id };
    return { user, reply };
  });
  vi.mocked(api.followMessage).mockImplementation((_id, listener) => { take = listener; return new Promise(() => {}); });
  vi.mocked(api.getNotes).mockImplementation(async () => notePage());
  vi.mocked(api.getLeaving).mockResolvedValue(leaving([held("a.md")]));
  vi.mocked(api.getDraft).mockResolvedValue(null);
  vi.mocked(api.getChanges).mockResolvedValue({ since: null, places: [] });
  vi.mocked(api.getCatchUp).mockResolvedValue(catchUp({ since: null, chat: null }));
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const open = async (at = "") => { if (at) location.hash = at; render(<App />); await wait(); };
const go = async (at: string) => { await act(async () => { location.hash = at; window.dispatchEvent(new Event("hashchange")); }); await wait(); };
const button = (name: string | RegExp) => screen.getByRole<HTMLButtonElement>("button", { name });
const press = async (name: string | RegExp) => { fireEvent.click(button(name)); await wait(); };
const pick = async (id: string) => { choose(id); await wait(); };
const select = () => screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" });
const box = () => document.getElementById("question-box") as HTMLTextAreaElement;
const label = () => document.querySelector('label[for="question-box"]')!.textContent;
const said = () => document.getElementById("where-it-goes")!.textContent; // to a screen reader
const title = () => document.querySelector(".app-title")!.textContent;
const ask = async (text: string) => { fireEvent.change(box(), { target: { value: text } }); await press("Send"); };
const google = () => screen.queryByRole("group", { name: "Google, free" });
const PUBLIC = "Public chat: Gemini can be used, and only what may leave the PC is read";
const PRIVATE = "Private chat: reads everything, on this PC only";
const radio = (name: string) => screen.getByRole<HTMLInputElement>("radio", { name });
const send = async (kind: string, data: object) => { take({ id: 1, kind, data: JSON.stringify(data) }); await wait(); await wait(200); };
const made = () => Object.fromEntries([...document.querySelectorAll(".how-made > div")].map((row) =>
  [row.querySelector("dt")!.textContent, row.querySelector("dd")!.textContent]));

// -- which projects and chats are public

test("a public project says so wherever its name stands", async () => {
  await open();
  button("Garden Public");
  button("House");
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Garden Public");
  await go("#/chat/open");
  expect(screen.getByText(/^In Garden/).textContent).toBe("In Garden Public");
  await press("Options for Chat out");
  await press("Move to project");
  within(screen.getByRole("group", { name: "Move Chat out to" })).getByRole("button", { name: "Garden Public" });
});

test("a private chat that is not there yet says only that it is private, as parts of it may have gone to Google", async () => {
  let give = (_chat: OpenChat) => {};
  vi.mocked(api.getChat).mockRejectedValue(new api.ApiError("broken", "That did not work.", 500));
  await open("#/project/q");
  await pick("qwen");
  await go("#/chat/shut");
  screen.getByText("That did not work.");
  expect([title(), said()]).toEqual(["Chat shut Private", ""]);
  vi.mocked(api.getChat).mockImplementation(() => new Promise((resolve) => { give = resolve; }));
  await press("Try again");
  expect([title(), said()]).toEqual(["Chat shut Private", ""]);
  await act(async () => give(stored.shut));
  expect(title()).toMatch(/Private, stays on this PC$/);
  expect(said()).toBe("Ask Qwen3.5 9B. This chat stays on this PC.");
});

test("an open chat says which it is, and a private one never claims that nothing was sent when something was", async () => {
  await open("#/chat/open");
  expect(title()).toContain("Public chat");
  expect(title()).not.toContain("stays on");
  await go("#/chat/shut");
  expect(title()).toContain("Private, stays on this PC");
  keep("was", [asked("q1", null), byGemini("a1", "q1")], { privacy: "private" });
  now = { ...now, revision: 2 };
  await wait(10_000);
  await go("#/chat/was");
  expect(title()).toContain("Private now. Earlier parts went to Google");
  expect(title()).not.toContain("stays on");
});

// -- the choice for a new chat

test("a new chat in a public project is public, unless it is made private before the first question", async () => {
  await open();
  expect(radio(PUBLIC).checked).toBe(true);
  await ask("Why?");
  expect(vi.mocked(api.createChat).mock.calls).toEqual([["p", true]]);
  expect(screen.queryByRole("radio")).toBeNull();
  await go("#/project/p");
  fireEvent.click(radio(PRIVATE));
  await go("#/chat/open");
  await go("#/project/p");
  expect(radio(PRIVATE).checked).toBe(true); // as what was typed there is kept, this is too
  await ask("And this?");
  expect(vi.mocked(api.createChat).mock.lastCall).toEqual(["p"]);
  await go("#/project/p");
  expect(radio(PUBLIC).checked).toBe(true);
});

test("there is no choice in a private project or outside projects, and their chats are private", async () => {
  await open("#/project/q");
  expect(screen.queryByRole("radio")).toBeNull();
  await ask("Why?");
  expect(api.createChat).toHaveBeenCalledWith("q");
  await go("");
  expect([screen.queryByRole("radio"), google()]).toEqual([null, null]);
});

test("a chat that is still empty can be changed, and on a phone only to private", async () => {
  keep("empty", []);
  vi.mocked(api.makeChatPrivate).mockImplementation(async () => { keep("empty", [], { privacy: "private" }); return stored.empty; });
  vi.mocked(api.makeChatPublic).mockImplementation(async () => { keep("empty", []); return stored.empty; });
  await open("#/chat/empty");
  fireEvent.click(radio(PRIVATE));
  await wait();
  expect(api.makeChatPrivate).toHaveBeenCalledWith("empty");
  expect(radio(PRIVATE).checked).toBe(true);
  fireEvent.click(radio(PUBLIC));
  await wait();
  expect(api.makeChatPublic).toHaveBeenCalledWith("empty", 0);
  cleanup();
  vi.mocked(where.isOutside).mockReturnValue(true);
  await open("#/chat/empty");
  fireEvent.click(radio("Private chat: reads everything, on your PC only"));
  await wait();
  expect(screen.queryByRole("radio")).toBeNull();
});

test("the choice cannot be changed from Send until the question has arrived or failed, also from another screen", async () => {
  let fail = (_: Error) => {};
  vi.mocked(api.sendMessage).mockReturnValueOnce(new Promise((_, reject) => { fail = reject; }));
  vi.mocked(api.deleteEmptyChat).mockResolvedValue(null);
  await open();
  await pick(LITE);
  await ask("Why?");
  const locked = () => radio(PRIVATE).getAttribute("aria-disabled");
  for (const at of ["#/chat/open", "#/project/p"]) {
    fireEvent.click(radio(PRIVATE));
    expect([radio(PUBLIC).checked, locked()]).toEqual([true, "true"]);
    await go(at);
    if (at === "#/chat/open") await go("#/project/p");
  }
  await act(async () => fail(new api.ApiError("cloud_key_found", "There is a key in it.", 409)));
  await wait();
  expect(locked()).toBeNull();
  fireEvent.click(radio(PRIVATE));
  expect(radio(PRIVATE).checked).toBe(true);
});

test("nothing is sent while an empty chat is being changed, and the choice waits too", async () => {
  keep("empty", []);
  let done = () => {};
  vi.mocked(api.makeChatPrivate).mockImplementation(() => new Promise((resolve) => { done = () => {
    keep("empty", [], { privacy: "private" });
    resolve(stored.empty);
  }; }));
  await open("#/chat/empty");
  await pick(LITE);
  fireEvent.change(box(), { target: { value: "Secret" } });
  fireEvent.click(radio(PRIVATE));
  await wait();
  expect(label()).toBe("Making this chat private.");
  expect(radio(PUBLIC).getAttribute("aria-disabled")).toBe("true");
  fireEvent.click(radio(PUBLIC));
  fireEvent.click(radio(PRIVATE));
  await press("Send");
  fireEvent.keyDown(box(), { key: "Enter" });
  await wait();
  expect([vi.mocked(api.makeChatPrivate).mock.calls.length, vi.mocked(api.makeChatPublic).mock.calls.length,
    vi.mocked(api.sendMessage).mock.calls.length]).toEqual([1, 0, 0]);
  await act(async () => done());
  await wait();
  expect(label()).toBe("Pick a model on your PC for this chat.");
});

// -- the dropdown

test("Google's models have a group of their own, in a public project only, and are never chosen by themselves", async () => {
  now = status({ cloud: [lite, helium], models: [gemma, { ...qwen, state: "off" }] });
  await open();
  expect(select().value).toBe("");
  const names = (group: HTMLElement | null) => within(group!).getAllByRole("option").map(({ textContent }) => textContent);
  expect(names(screen.getByRole("group", { name: "On this PC" }))).toEqual(["Gemma 4 E4B", "Qwen3.5 9B"]);
  expect(names(google())).toEqual(["Gemini 3.5 Flash-Lite", "Gemini Helium"]);
  await go("#/chat/open");
  expect(google()).not.toBeNull();
  await go("#/project/q");
  expect(google()).toBeNull();
  await go("#/chat/out");
  expect(google()).toBeNull();
});

test("picking one loads nothing, shows nothing of the graphics card, and says where the question goes", async () => {
  await open();
  expect(label()).toBe("Ask Qwen3.5 9B. It answers on this PC.");
  await pick(LITE);
  expect(api.loadModel).not.toHaveBeenCalled();
  expect(select().value).toBe(LITE);
  expect(screen.queryByText(/Graphics memory/)).toBeNull();
  expect(document.getElementById("model-state")!.textContent).toBe("Runs on Google's servers. It loads nothing on this PC.");
  expect(label()).toBe("Ask Gemini 3.5 Flash-Lite. Your question goes to Google.");
  expect(document.querySelector('label[for="question-box"]')!.className).toBe("next"); // it stands out
  await go("#/chat/open");
  expect(label()).toBe("Ask Gemini 3.5 Flash-Lite. Your question and this chat go to Google.");
  await ask("And then?");
  expect(vi.mocked(api.sendMessage).mock.lastCall![1]).toMatchObject({ model: LITE, text: "And then?" });
});

test("in a private chat they are off with the reason, and one that was picked has to be replaced by hand", async () => {
  await open();
  await pick(LITE);
  await go("#/chat/shut");
  const option = within(google()!).getByRole<HTMLOptionElement>("option", { name: "Gemini 3.5 Flash-Lite (not in a private chat)" });
  expect(option.disabled).toBe(true);
  expect(select().value).toBe("");
  expect(label()).toBe("Pick a model on your PC for this chat.");
  screen.getByText("Gemini 3.5 Flash-Lite can only be used in a public chat of a public project.");
  fireEvent.change(box(), { target: { value: "Secret" } });
  expect(button("Send").disabled).toBe(true);
  fireEvent.keyDown(box(), { key: "Enter" });
  await wait(10_000); // Qwen is loaded all the while, and is not taken by itself
  expect(select().value).toBe("");
  expect(api.sendMessage).not.toHaveBeenCalled();
  await pick("qwen");
  expect(label()).toBe("Ask Qwen3.5 9B. This chat stays on this PC.");
  await press("Send");
  expect(vi.mocked(api.sendMessage).mock.lastCall![1]).toMatchObject({ model: "qwen" });
});

test("choosing a private chat on the start screen takes Gemini away too, as does a project that turns private", async () => {
  await open();
  await pick(LITE);
  fireEvent.click(radio(PRIVATE));
  expect([select().value, label()]).toEqual(["", "Pick a model on your PC for this chat."]);
  fireEvent.click(radio(PUBLIC));
  expect(select().value).toBe(LITE);
  projects = [project("p", "Garden")];
  now = { ...now, revision: 2 };
  await wait(10_000);
  expect([select().value, label(), google()]).toEqual(["", "Pick a model on your PC for this chat.", null]);
});

test("without a key they are off, with what to do", async () => {
  now = status({ cloud: [{ ...lite, ready: false }] });
  await open();
  const option = within(google()!).getByRole<HTMLOptionElement>("option");
  expect(option.textContent).toBe("Gemini 3.5 Flash-Lite (not ready: set GEMINI_API_KEY on the desktop, then start the chat again)");
  expect(option.disabled).toBe(true);
});

test("a model that another window loads does not take the place of Gemini", async () => {
  await open();
  await pick(LITE);
  now = { ...now, models: [{ ...gemma, state: "ready" }, { ...qwen, state: "off" }] };
  await wait(10_000);
  expect(select().value).toBe(LITE);
});

test("a chat with messages that stay cannot be asked about by Gemini, which is said before anything is sent", async () => {
  keep("mixed", [asked("q1", null), message("a1", "q1", { state: "interrupted" })]);
  await open("#/chat/mixed");
  await pick(LITE);
  const why = "This chat holds messages that stay on this PC. Start a new public chat to ask Gemini 3.5 Flash-Lite.";
  expect(screen.getByText(why, { selector: ".next" })).not.toBeNull();
  expect(said()).toBe(why);
  fireEvent.change(box(), { target: { value: "And?" } });
  expect(button("Send").disabled).toBe(true);
  expect(screen.queryByRole("button", { name: /Flash-Lite/ })).toBeNull();
  await pick("qwen");
  expect(button("Send").disabled).toBe(false);
});

test("drafts and recaps need a model on the PC", async () => {
  vi.mocked(api.getCatchUp).mockResolvedValue(catchUp());
  await open();
  await pick(LITE);
  expect(button("Put it into words").disabled).toBe(true);
  screen.getByText("Pick a model on your PC for this.");
  await go("#/chat/open");
  expect(button("Draft notes").disabled).toBe(true);
  screen.getByText("Pick a model on your PC for this.");
});

// -- its answers

test("a private chat that partly went to Google is not said to stay, also while the answer runs", async () => {
  keep("was", [asked("q1", null), byGemini("a1", "q1")], { privacy: "private" });
  keep("runs", [asked("q1", null), byGemini("a1", "q1", { state: "writing", content: "", mark: "local", sent_out: 0 })], { privacy: "private" });
  await open("#/chat/was");
  expect(label()).toBe("Ask Qwen3.5 9B. It answers on this PC.");
  await go("#/chat/runs");
  expect(title()).toContain("Private now. Earlier parts went to Google");
  expect(label()).toBe("Ask Qwen3.5 9B. It answers on this PC.");
  await go("#/chat/shut");
  expect(label()).toBe("Ask Qwen3.5 9B. This chat stays on this PC.");
});

test("before the page knows the models it does not say where a running answer is written", async () => {
  vi.mocked(api.getStatus).mockReturnValue(new Promise(() => {}));
  keep("runs", [asked("q1", null), byGemini("a1", "q1", { state: "writing", content: "", mark: "local", sent_out: 0 })], { privacy: "private" });
  await open("#/chat/runs");
  expect(title()).toMatch(/Private$/);
  expect(made()).toMatchObject({ "Ran on": "Not known yet" });
});

test("while Gemini answers the page says that Google's servers do, and never that it stays", async () => {
  await open("#/chat/open");
  await pick(LITE);
  now = { ...now, running: { message_id: "a9", chat_id: "open", model: LITE } };
  await ask("Why?");
  await send("state", { state: "searching" });
  expect(screen.getAllByText("Searching the files").length).toBeGreaterThan(0);
  await send("state", { state: "reading" });
  await wait(1_000);
  const answer = () => screen.getAllByRole("article").at(-1)!;
  expect(answer().textContent).toContain("Google's servers are answering");
  expect(document.getElementById("model-state")!.textContent).toBe(
    "Gemini 3.5 Flash-Lite is answering on Google's servers. You can switch when it ends"); // not Qwen, which is loaded
  await send("state", { state: "writing" });
  await send("text", { text: "Because" });
  expect(answer().textContent).toMatch(/Because.*Google's servers are answering/);
  expect(made()).toMatchObject({ "Ran on": "Google's servers", "Requests to Google": "Not finished yet" });
  expect(document.querySelector(".app-main")!.textContent).not.toMatch(/stays on/);
  await send("end", byGemini("a9", "q9", { content: "Because so.", sent_out: 2 }));
  expect(answer().textContent).toContain("Answered by Gemini 3.5 Flash-Lite on Google's servers");
  expect(made()).toMatchObject({ "Ran on": "Google's servers", "Requests to Google": "2" });
  expect(made()).not.toHaveProperty("Loading time");
});

test("an answer in a chat that is not open here is put down to the model that writes it", async () => {
  const state = () => document.getElementById("model-state")!.textContent;
  await open("#/chat/out");
  now = { ...now, running: { message_id: "x", chat_id: "open", model: LITE } };
  await wait(10_000);
  expect(state()).toBe("Gemini 3.5 Flash-Lite is answering on Google's servers. You can switch when it ends");
  now = { ...now, running: { message_id: "x", chat_id: "open", model: "gone" } };
  await wait(1_000);
  expect(state()).toBe("An answer is being written. You can switch when it ends");
});

test("when nothing may leave it says that no model was asked, and how many files were held back", async () => {
  keep("none", [asked("q1", null), byGemini("a1", "q1", { content: "Not found in this project.", source_label: "not_found", sent_out: 0,
    settings: { scope: { use: "all" } }, searched: searched({ files: 0, held_back: 1_204 }) })]);
  await open("#/chat/none");
  screen.getByText("No model was asked. 1,204 files were held back, because they may not leave this PC.");
  expect(screen.queryByText(/Answered by/)).toBeNull();
  expect(made()).toMatchObject({ "Ran on": "No model was asked", "Requests to Google": "0" });
  vi.mocked(api.retryMessage).mockResolvedValue(byGemini("a2", "q1", { state: "waiting", content: "", sent_out: 0 }));
  await press("Ask Google without the files");
  expect(vi.mocked(api.retryMessage).mock.lastCall![1]).toMatchObject({ model: LITE, scope: { use: "none" } });
});

test("a limit that is reached is said, and the question can be asked again on another model", async () => {
  keep("limit", [asked("q1", null), byGemini("a1", "q1", { state: "error", content: "", error: "The free limit is used up." })]);
  await open("#/chat/limit");
  screen.getByText("The free limit is used up.");
  screen.getByText("Google's servers were asked", { selector: ".muted" });
  expect(made()).toMatchObject({ "Ran on": "Google's servers were asked" }); // it may not have got there
  await press("Retry on another model");
  expect(within(screen.getByRole("group", { name: "Retry on" })).getAllByRole("button").map(({ textContent }) => textContent)).toEqual(
    ["Gemma 4 E4B", "Qwen3.5 9B", "Gemini Helium (Google)"]);
});

test("each button that sends to Google says so, and there is none in a private chat", async () => {
  await open("#/chat/open");
  button("Retry on Gemini 3.5 Flash-Lite (Google)");
  expect(screen.queryByRole("button", { name: "Retry" })).toBeNull();
  await press("Compare both answers");
  await press("Gemini Helium (Google)");
  within(screen.getByRole("group", { name: "Compare both answers" })).getByText(
    "Sends this question to Google, with the chat before it. Gemini Helium answers there.");
  keep("was", [asked("q1", null), byGemini("a1", "q1")], { privacy: "private" });
  now = { ...now, revision: 2 };
  await wait(10_000);
  await go("#/chat/was");
  expect(screen.queryByRole("button", { name: /Google|^Retry$/ })).toBeNull();
  await press("Retry on another model");
  expect(screen.queryByRole("button", { name: /Gemini/ })).toBeNull();
});

test("an edit says where it goes too", async () => {
  await open("#/chat/open");
  await pick(LITE);
  await press("Edit");
  within(screen.getByRole("group", { name: "Edit your question" })).getByText(
    "Ask Gemini 3.5 Flash-Lite. Your question goes to Google."); // nothing of the chat is before it
});

const edit = () => within(screen.getByRole("group", { name: "Edit your question" }));

test("each edit goes by what comes before its own question, whatever the end of the chat is", async () => {
  keep("mixed", [asked("q1", null), message("a1", "q1", { state: "interrupted" }), asked("q2", "a1"), message("a2", "q2")]);
  await open("#/chat/mixed");
  await pick(LITE);
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[1]);
  edit().getByText("The chat before this question holds messages that stay on this PC. Start a new public chat to ask Gemini 3.5 Flash-Lite.");
  fireEvent.change(edit().getByRole("textbox"), { target: { value: "Changed" } });
  expect(edit().getByRole<HTMLButtonElement>("button", { name: "Send" }).disabled).toBe(true);
  fireEvent.click(edit().getByRole("button", { name: "Cancel" }));
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[0]);
  expect(edit().getByRole("status").textContent).toBe("Ask Gemini 3.5 Flash-Lite. Your question goes to Google.");
  fireEvent.change(edit().getByRole("textbox"), { target: { value: "Changed" } });
  fireEvent.click(edit().getByRole("button", { name: "Send" }));
  await wait();
  expect(vi.mocked(api.sendMessage).mock.lastCall![1]).toMatchObject({ model: LITE, parent_id: null, text: "Changed" });
});

test("an edit further down says that the chat before it goes too, also where the end of the chat stays", async () => {
  keep("long", [asked("q1", null), byGemini("a1", "q1"), asked("q2", "a1"), message("a2", "q2")]);
  await open("#/chat/long");
  await pick(LITE);
  fireEvent.click(screen.getAllByRole("button", { name: "Edit" })[1]);
  edit().getByText("Ask Gemini 3.5 Flash-Lite. Your question and the chat before it go to Google.");
});

test("a retry or comparison with Gemini does not pick it for the next question", async () => {
  await open("#/chat/open");
  expect(select().value).toBe("qwen");
  vi.mocked(api.retryMessage).mockResolvedValueOnce(byGemini("a2", "q1"));
  await press("Retry on Gemini 3.5 Flash-Lite (Google)");
  expect([select().value, label()]).toEqual(["qwen", "Ask Qwen3.5 9B. It answers on this PC."]);
  vi.mocked(api.retryMessage).mockResolvedValueOnce(byGemini("a3", "q1", { model: helium.id }));
  await press("Compare both answers");
  await press("Gemini Helium (Google)");
  await press("Run it");
  expect(api.retryMessage).toHaveBeenCalledTimes(2);
  expect(select().value).toBe("qwen");
});

test("where a question goes is said to a screen reader when it changes", async () => {
  await open();
  expect(said()).toBe("Ask Qwen3.5 9B. It answers on this PC.");
  await pick(LITE);
  expect(said()).toBe("Ask Gemini 3.5 Flash-Lite. Your question goes to Google.");
  fireEvent.click(radio(PRIVATE));
  expect(said()).toBe("Pick a model on your PC for this chat.");
  await go("#/project/q");
  await pick("qwen");
  expect(said()).toBe("");
});

test("the question whether to compare goes when its model cannot be asked here any more", async () => {
  await open("#/chat/open");
  await press("Compare both answers");
  await press("Gemini Helium (Google)");
  const there = () => screen.queryByRole("group", { name: "Compare both answers" });
  expect(there()).not.toBeNull();
  for (const privacy of ["private", "public"] as const) {
    keep("open", stored.open.messages, { privacy });
    now = { ...now, revision: now.revision + 1 };
    await wait(10_000);
    expect(there()).toBeNull();
  }
});

test("a refusal because something turned private asks the app what is public now", async () => {
  await open("#/chat/open");
  await pick(LITE);
  vi.mocked(api.sendMessage).mockRejectedValue(new api.ApiError("cloud_private",
    "Gemini 3.5 Flash-Lite can only be used in a public chat of a public project.", 409));
  keep("open", stored.open.messages, { privacy: "private" });
  now = { ...now, revision: 2 };
  await ask("Why?");
  expect(box().value).toBe("Why?");
  expect(select().value).toBe("");
});

// -- the switch, in place

test("Make private on the start screen takes Gemini away at once", async () => {
  await open();
  await pick(LITE);
  vi.mocked(api.makeProjectPrivate).mockImplementation(async () => {
    projects = [project("p", "Garden")];
    now = { ...now, revision: 2 };
    return openProject("p", "Garden");
  });
  await press("Make private");
  button("Garden");
  button("Make public");
  expect([google(), screen.queryByRole("radio"), select().value]).toEqual([null, null, ""]);
});

test("a phone can use a public chat and make the project private, but not public", async () => {
  vi.mocked(where.isOutside).mockReturnValue(true);
  await open();
  screen.getByRole("group", { name: "On your PC" });
  await pick(LITE);
  await ask("Why?");
  expect(api.createChat).toHaveBeenCalledWith("p", true);
  await go("#/project/p");
  button("Make private");
  await go("#/project/q");
  expect(screen.queryByRole("button", { name: "Make public" })).toBeNull();
});

// -- what may leave

const menu = (name: string) => within(button(`Options for ${name}`).closest("li")!);
const item = (chat: string, name: string) => menu(chat).queryByRole("button", { name });

test("the start screen of a public project says how many files may leave, on the desktop only", async () => {
  await open();
  screen.getByText("May leave this PC: 412 of 430 files.");
  await go("#/project/q");
  expect(screen.queryByText(/^May leave/)).toBeNull();
  cleanup();
  vi.mocked(api.getLeaving).mockClear();
  vi.mocked(where.isOutside).mockReturnValue(true);
  await open("#/project/p");
  screen.getByText(/^Public: /);
  expect(screen.queryByText(/may leave this|files are read/i)).toBeNull();
  expect(api.getLeaving).not.toHaveBeenCalled();
});

test.each([["not_found", "No model was asked. 3 files were held back"], ["files", "3 files were held back"]])(
  "an answer labelled %s says how many files were held back, with the list one press away on the desktop", async (source_label, words) => {
    keep("some", [asked("q1", null), byGemini("a1", "q1", { source_label, settings: { scope: { use: "all" } }, searched: searched({ held_back: 3 }) })]);
    await open("#/chat/some");
    expect(screen.getByText(/were held back/).textContent).toBe(`${words}, because they may not leave this PC. Show what is held back`);
    await press("Show what is held back");
    within(screen.getByRole("dialog", { name: "What may leave this PC" })).getByRole("checkbox", { name: "notes/a.md" });
    cleanup();
    vi.mocked(where.isOutside).mockReturnValue(true);
    await open("#/chat/some");
    expect(screen.getByText(/were held back/).textContent).toBe(`${words}, because they may not leave your PC.`);
  });

test("an answer for which nothing was held back does not speak of it", async () => {
  keep("all", [asked("q1", null), byGemini("a1", "q1", { source_label: "files", searched: searched({ held_back: 0 }) })]);
  await open("#/chat/all");
  expect(screen.queryByText(/held back/)).toBeNull();
});

test("only a private chat in a public project can be given to Gemini to read, which asks first", async () => {
  keep("in-q", [], { project_id: "q", privacy: "private" });
  await open();
  for (const [name, there] of [["Chat shut", true], ["Chat open", false], ["Chat out", false], ["Chat in-q", false]] as const) {
    await press(`Options for ${name}`);
    expect(item(name, "Let Gemini read this chat") !== null, name).toBe(there);
  }
  vi.mocked(api.makeChatPublic).mockImplementation(async () => { keep("shut", stored.shut.messages); return stored.shut; });
  await press("Let Gemini read this chat");
  const dialog = within(screen.getByRole("dialog", { name: "Let Gemini read this chat?" }));
  expect(api.makeChatPublic).not.toHaveBeenCalled();
  await wait(1_000);
  fireEvent.click(dialog.getByRole("button", { name: "Let Gemini read it" }));
  await wait();
  expect(api.makeChatPublic).toHaveBeenCalledWith("shut", 2);
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(document.activeElement).toBe(button("Options for Chat shut"));
  await press("Options for Chat shut");
  expect(item("Chat shut", "Let Gemini read this chat")).toBeNull();
});

test("a public chat can be kept on the PC again from its menu, also on the phone, which cannot open one to Gemini", async () => {
  vi.mocked(where.isOutside).mockReturnValue(true);
  vi.mocked(api.makeChatPrivate).mockImplementation(async () => { keep("open", stored.open.messages, { privacy: "private" }); return stored.open; });
  await open();
  await press("Options for Chat shut");
  expect(item("Chat shut", "Let Gemini read this chat")).toBeNull();
  await press("Options for Chat open");
  await press("Keep this chat on your PC");
  expect(api.makeChatPrivate).toHaveBeenCalledWith("open");
  await press("Options for Chat open");
  expect(item("Chat open", "Keep this chat on your PC")).toBeNull();
});

test("the notes of a public project say which lines stay, and of a private one nothing", async () => {
  vi.mocked(api.getNotes).mockImplementation(async () => notePage([noteLine("d", { text: "Use compost" })]));
  await open();
  expect(screen.getByText("Use compost").closest("li")!.textContent).toContain("stays on this PC");
  await go("#/project/q");
  expect(screen.getByText("Use compost").closest("li")!.textContent).not.toContain("stays on this PC");
  expect(screen.queryByRole("button", { name: "Let Gemini read this line" })).toBeNull();
});
