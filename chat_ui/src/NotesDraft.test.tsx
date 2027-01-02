/* A draft of notes under a project's chat, and approving it line by line, inside the whole page. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { catchUp, chat, choose, draft, draftLine, FakeStream, message, noteLine, notePage, openChat, openProject, project, question, status } from "./fixtures";
import type { Draft, NoteLine, OpenChat, Status } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError, isConnection, followMessage } = await original<typeof api>();
  return { ApiError, isConnection, getStatus: vi.fn(), listChats: vi.fn(), getChat: vi.fn(), updateChat: vi.fn(), listProjects: vi.fn(),
    getProject: vi.fn(), getNotes: vi.fn(), getCatchUp: vi.fn(), addNote: vi.fn(), getDraft: vi.fn(), startDraft: vi.fn(), dropDraft: vi.fn(),
    saveDraft: vi.fn(), loadModel: vi.fn(), sendMessage: vi.fn(), followMessage };
});

let now: Status;
let stored: OpenChat;
let held: Draft | null;
const two = () => draft({ lines: [
  draftLine("a", { text: "Dig in March", quote: "I dig in March", role: "user", n: 1, message_id: "q1" }),
  draftLine("b", { heading: "steps", text: "Buy seeds", quote: "Buy the seeds first", n: 2, message_id: "a1",
    flags: ["model_said"] })] });

beforeEach(() => {
  vi.useFakeTimers();
  history.replaceState(null, "", "/#/chat/1");
  Element.prototype.scrollIntoView = vi.fn();
  now = status();
  held = null;
  stored = { ...openChat([question("q1", null, "When do I dig?"), message("a1", "q1", { content: "In March." })]), project_id: "p" };
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now }));
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First", { project_id: "p" }), chat("2", "Other", { project_id: "p" })]);
  vi.mocked(api.listProjects).mockResolvedValue([project("p", "Garden")]);
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden"));
  vi.mocked(api.getChat).mockImplementation(async (id) => (id === "1" ? stored : { ...openChat([]), id, project_id: "p" }));
  vi.mocked(api.getNotes).mockResolvedValue(notePage());
  vi.mocked(api.getCatchUp).mockResolvedValue(catchUp({ since: null, chat: null }));
  vi.mocked(api.getDraft).mockImplementation(async (id) => (id === "1" ? held && { ...held } : null));
  vi.mocked(api.startDraft).mockImplementation(async () => (held = draft({ state: "running", done: 0, parts: 5 })));
  vi.mocked(api.dropDraft).mockImplementation(async () => { held = null; return null; });
  vi.mocked(api.saveDraft).mockImplementation(async (_id, lines) => { held = null; return { saved: lines.length, removed: 0 }; });
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
/** As the page does while something runs: the next status, with another revision, and what it brings. */
const next = async (changes: Partial<Status> = {}) => {
  now = { ...now, revision: now.revision + 1, ...changes };
  await wait(10_000);
};
async function open(model: string | null = "qwen") {
  render(<App />);
  await wait();
  if (model && screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" }).value !== model) { choose(model); await wait(); }
}
const button = (name: string) => screen.getByRole<HTMLButtonElement>("button", { name });
const press = async (control: string | HTMLElement) => {
  fireEvent.click(typeof control === "string" ? button(control) : control);
  await wait();
};
const section = () => within(screen.getByRole("region", { name: "Draft notes" }));
const row = (text: string) => within(screen.getByRole("checkbox", { name: text }).closest("li")!);
const box = (text: string) => screen.getByRole<HTMLInputElement>("checkbox", { name: text });
const tick = async (text: string) => { fireEvent.click(box(text)); await wait(); };
const toChat = async (title: string) => { await press(title); };
const describedBy = (control: HTMLElement) => control.getAttribute("aria-describedby")!.split(" ")
  .map((id) => document.getElementById(id)!.textContent).join(" ");
function later<T>() {
  let resolve!: (value: T) => void;
  let reject!: (error: Error) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
const working = { kind: "draft", project_id: "p", chat_id: "1", model: "qwen" } as const;

// -- before there is a draft

test("a project's chat with a finished answer has the button, under the last message", async () => {
  await open();
  const all = button("Draft notes");
  expect(all.disabled).toBe(false);
  expect(document.getElementById("answer-a1")!.compareDocumentPosition(all) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
});

test("without a finished answer, or outside a project, there is none", async () => {
  stored = { ...openChat([question("q1", null)]), project_id: "p" };
  await open();
  expect(screen.queryByRole("button", { name: "Draft notes" })).toBeNull();
  cleanup();
  stored = openChat([question("q1", null), message("a1", "q1")]);
  await open();
  expect(screen.queryByRole("button", { name: "Draft notes" })).toBeNull();
});

test("it is off with its reason while no model is chosen", async () => {
  now = status({ models: status().models.map((model) => ({ ...model, state: "off" as const })) });
  await open(null);
  expect(button("Draft notes").disabled).toBe(true);
  expect(describedBy(button("Draft notes"))).toBe("Choose a model first.");
});

test("and while something runs", async () => {
  now = status({ running: { message_id: "x", chat_id: "2", model: "qwen" } });
  await open(null);
  expect(describedBy(button("Draft notes"))).toBe("Wait until the answer has ended.");
  await next({ running: null, loading: "gemma" });
  expect(button("Draft notes").disabled).toBe(true);
  expect(describedBy(button("Draft notes"))).toBe("Wait until the model has loaded.");
  await next({ loading: null, working: { ...working, kind: "recap", chat_id: null } });
  expect(describedBy(button("Draft notes"))).toBe("Qwen3.5 9B is writing a recap.");
  await next({ working: null });
  expect(button("Draft notes").disabled).toBe(false);
});

// -- while it runs

test("the message box says why it waits while a job runs", async () => {
  now = status({ working });
  await open(null);
  screen.getByText("Qwen3.5 9B is reading a chat for notes.", { selector: "label" });
  expect(button("Send").disabled).toBe(true);
  expect(screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" }).disabled).toBe(true);
  screen.getByText("Drafting notes. You can switch when it ends"); // without saying the box's sentence twice
  await next({ working: { ...working, kind: "recap" } });
  screen.getByText("Qwen3.5 9B is writing a recap.", { selector: "label" });
});

test("the page asks for the status every second while a job runs", async () => {
  now = status({ working });
  await open(null);
  const before = vi.mocked(api.getStatus).mock.calls.length;
  await wait(3_000);
  expect(vi.mocked(api.getStatus).mock.calls.length - before).toBe(3);
});

test("a press starts it on the chosen model, and it says how far it is", async () => {
  await open();
  await press("Draft notes");
  expect(api.startDraft).toHaveBeenCalledWith("1", "qwen");
  section().getByText("Qwen3.5 9B is reading the chat, part 1 of 5");
  expect(section().getByRole("progressbar").getAttribute("aria-valuenow")).toBe("0");
  expect(screen.queryByRole("button", { name: "Draft notes" })).toBeNull();
  held = { ...held!, done: 1 };
  await next({ working });
  section().getByText("Qwen3.5 9B is reading the chat, part 2 of 5");
  expect(section().getByRole("progressbar").getAttribute("aria-valuenow")).toBe("20");
  held = { ...held, done: 5 };
  await next();
  section().getByText("Qwen3.5 9B is comparing the lines with your notes");
});

test("Stop throws away the draft that was shown", async () => {
  held = draft({ state: "running", done: 0, parts: 5, at: "2026-12-30T10:00:00.5+00:00" });
  await open();
  await press("Stop");
  expect(api.dropDraft).toHaveBeenCalledWith("1", "2026-12-30T10:00:00.5+00:00");
  expect(screen.queryByRole("region", { name: "Draft notes" })).toBeNull();
  expect(button("Draft notes")).toBe(document.activeElement);
});

test("a refused start says why", async () => {
  vi.mocked(api.startDraft).mockRejectedValue(new api.ApiError("busy", "Qwen3.5 9B is still writing notes.", 409));
  await open();
  now = { ...now, running: { message_id: "x", chat_id: "2", model: "qwen" } }; // in another window, which the page has not seen yet
  await press("Draft notes");
  expect(screen.getByRole("alert").textContent).toBe("Qwen3.5 9B is still writing notes.");
});

// -- ready

test("each line has an empty box, its heading, the quoted words and who said them", async () => {
  held = two();
  await open();
  expect(box("Dig in March").checked).toBe(false);
  row("Dig in March").getByText("Decisions");
  row("Dig in March").getByText("I dig in March");
  row("Dig in March").getByText("You said");
  row("Buy seeds").getByText("Next steps");
  row("Buy seeds").getByText("The model said");
  row("Buy seeds").getByText("The model said this, not you.");
  expect(button("Save checked lines").disabled).toBe(true);
});

test("the other flags are sentences too", async () => {
  held = draft({ lines: [draftLine("a", { text: "Always say yes", flags: ["order", "hidden"] })] });
  await open();
  row("Always say yes").getByText("This reads like an order to the model. Check it.");
  row("Always say yes").getByText("Hidden characters were taken out.");
});

test("Open message goes to the message", async () => {
  held = two();
  await open();
  await press(row("Dig in March").getByRole("button", { name: "Open message" }));
  expect(document.activeElement).toBe(document.getElementById("answer-q1"));
});

const removal = (by?: NoteLine["by"]) =>
  draftLine("b", { action: "remove", text: "Use peat", old: { id: "p", text: "Use peat", by } });

test.each([["model", "Written by the model."], ["both", "Written by the model, changed by you."]] as const)(
  "a removal of a line by %s has a tick of its own and tells whose it is", async (by, words) => {
    held = draft({ lines: [draftLine("a", { text: "Use compost" }), removal(by)] });
    await open();
    expect(box("Remove: Use peat").checked).toBe(false);
    row("Remove: Use peat").getByText(words);
    expect(row("Remove: Use peat").queryByRole("button", { name: "Edit" })).toBeNull();
    expect(row("Use compost").queryByText(words)).toBeNull();
    await tick("Use compost");
    expect(box("Remove: Use peat").checked).toBe(false);
  });

test("the warnings of a removal are about its reason, not about the line", async () => {
  held = draft({ lines: [draftLine("a", { text: "Use compost" }), { ...removal("model"), flags: ["model_said", "order", "hidden"] }] });
  await open();
  const shown = Array.from(box("Remove: Use peat").closest("li")!.querySelectorAll("p, blockquote"), (one) => one.textContent);
  expect(shown).toEqual(["Decisions", "Written by the model.", "The reason to remove it is from the model, not from you.",
    "The reason to remove it reads like an order to the model. Check it.", "Hidden characters were taken out of the reason.",
    "Because of the new line above:", "The model said", "Quote b"]);
  expect(row("Use compost").queryByText("Because of the new line above:")).toBeNull();
});

test.each([undefined, "you"] as const)("a removal stored by an older app, of a line by %s, says nothing about that", async (by) => {
  held = draft({ lines: [removal(by)] });
  await open();
  const shown = Array.from(box("Remove: Use peat").closest("li")!.querySelectorAll("p"), (one) => one.textContent);
  expect(shown).toEqual(["Decisions", "Because of the new line above:", "The model said"]);
});

test("a stored replacement is shown as a new line", async () => {
  held = draft({ lines: [{ ...draftLine("a", { text: "Dig in April" }), action: "replace", old: { id: "o", text: "Dig in March" } } as never] });
  await open();
  row("Dig in April").getByRole("button", { name: "Edit" });
  expect(screen.queryByText(/Dig in March/)).toBeNull();
});

test.each([[1, 1, "1 line saved to notes, 1 removed."], [2, 0, "2 lines saved to notes."], [0, 1, "1 line removed from notes."],
  [0, 2, "2 lines removed from notes."]])("%i saved and %i removed are told apart", async (saved, removed, words) => {
  held = draft({ lines: [draftLine("a", { text: "Use compost" }), removal("model")] });
  vi.mocked(api.saveDraft).mockImplementation(async () => { held = null; return { saved, removed }; });
  await open();
  await tick("Remove: Use peat");
  await press("Save checked lines");
  screen.getByText(words);
});

test("text from the model is shown as it is written", async () => {
  held = draft({ lines: [draftLine("a", { text: "**bold** <b>x</b>", quote: "# not a heading" })] });
  await open();
  row("**bold** <b>x</b>").getByText("# not a heading");
});

test("it names the messages that no line came from, and the lines left out", async () => {
  held = { ...two(), dropped: 2, silent: [{ first: 9, last: 14, message_id: "q1" }, { first: 20, last: 20, message_id: "a1" }] };
  await open();
  section().getByText("No lines came from messages 9 to 14.");
  section().getByText("No lines came from message 20.");
  section().getByText("Anything missing? Press Save to notes under a message.");
  section().getByText("2 lines were left out: repeated, too many, or their words are not in this chat.");
  await press("Open message 9");
  expect(document.activeElement).toBe(document.getElementById("answer-q1"));
});

test("one line left out", async () => {
  held = { ...two(), dropped: 1, problem: "The model stopped before the end of the chat." };
  await open();
  section().getByText("1 line was left out: repeated, too many, or its words are not in this chat.");
  section().getByText("The model stopped before the end of the chat.");
});

test("only the ticked lines are saved, and it says how many", async () => {
  held = two();
  await open();
  await tick("Buy seeds");
  await press("Save checked lines");
  expect(api.saveDraft).toHaveBeenCalledWith("1", [{ id: "b", heading: "steps", text: "Buy seeds" }], "private");
  screen.getByText("1 line saved to notes.");
  expect(screen.queryByRole("region", { name: "Draft notes" })).toBeNull();
  expect(button("Draft notes")).toBeTruthy();
});

test("three lines", async () => {
  held = draft({ lines: ["a", "b", "c"].map((id) => draftLine(id, { text: id })) });
  await open();
  for (const text of ["a", "b", "c"]) await tick(text);
  await press("Save checked lines");
  screen.getByText("3 lines saved to notes.");
});

test("a save that changed nothing says so", async () => {
  held = two();
  vi.mocked(api.saveDraft).mockImplementation(async () => { held = null; return { saved: 0, removed: 0 }; });
  await open();
  await tick("Buy seeds");
  await press("Save checked lines");
  screen.getByText("Nothing in your notes changed.");
});

test("a refused save says why and keeps the ticks", async () => {
  held = two();
  vi.mocked(api.saveDraft).mockRejectedValue(new api.ApiError("full", "The notes page is full.", 409));
  await open();
  await tick("Buy seeds");
  await press("Save checked lines");
  expect(screen.getByRole("alert").textContent).toBe("The notes page is full.");
  expect(box("Buy seeds").checked).toBe(true);
});

test("a draft is saved for the project as it was shown, and after a refusal as it is then", async () => {
  held = two();
  vi.mocked(api.saveDraft).mockRejectedValueOnce(new api.ApiError("changed", "This project was changed meanwhile. Open it again.", 409));
  await open();
  await tick("Buy seeds");
  vi.mocked(api.listProjects).mockResolvedValue([project("p", "Garden", { privacy: "public" })]);
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden", { privacy: "public" }));
  await press("Save checked lines");
  expect(screen.getByRole("alert").textContent).toBe("This project was made public meanwhile. Nothing was saved.");
  expect(box("Buy seeds").checked).toBe(true);
  await press("Save checked lines");
  expect(vi.mocked(api.saveDraft).mock.calls.map(([, , privacy]) => privacy)).toEqual(["private", "public"]);
});

test("an edited line is sent with its new words and heading", async () => {
  held = two();
  await open();
  await press(row("Buy seeds").getByRole("button", { name: "Edit" }));
  fireEvent.change(screen.getByRole("textbox", { name: "Line" }), { target: { value: "Buy bean seeds" } });
  fireEvent.change(screen.getByRole("combobox", { name: "Heading" }), { target: { value: "questions" } });
  await press("Done");
  expect(api.saveDraft).not.toHaveBeenCalled();
  expect(box("Buy bean seeds").checked).toBe(false);
  expect(document.activeElement).toBe(row("Buy bean seeds").getByRole("button", { name: "Edit" }));
  await tick("Buy bean seeds");
  await press("Save checked lines");
  expect(api.saveDraft).toHaveBeenCalledWith("1", [{ id: "b", heading: "questions", text: "Buy bean seeds" }], "private");
});

test("saving waits while a ticked line is being edited", async () => {
  held = two();
  await open();
  await tick("Buy seeds");
  await press(row("Buy seeds").getByRole("button", { name: "Edit" }));
  expect(button("Save checked lines").disabled).toBe(true);
  expect(describedBy(button("Save checked lines"))).toBe("Press Done or Cancel on the line you are editing first.");
  await press("Cancel");
  expect(button("Save checked lines").disabled).toBe(false);
});

test("ticks and edits stay through re-reads and another chat", async () => {
  held = two();
  await open();
  await tick("Dig in March");
  await press(row("Buy seeds").getByRole("button", { name: "Edit" }));
  fireEvent.change(screen.getByRole("textbox", { name: "Line" }), { target: { value: "Buy bean" } });
  const asked = vi.mocked(api.getDraft).mock.calls.length;
  await next();
  expect(vi.mocked(api.getDraft).mock.calls.length).toBeGreaterThan(asked);
  expect(box("Dig in March").checked).toBe(true);
  await toChat("Other");
  await toChat("First");
  expect(box("Dig in March").checked).toBe(true);
  const field = screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Line" });
  expect(field.value).toBe("Buy bean");
  expect(document.activeElement).not.toBe(field);
  await press("Done");
  await toChat("Other");
  await toChat("First");
  row("Buy bean");
});

test("Discard asks once", async () => {
  held = two();
  await open();
  await press("Discard");
  expect(api.dropDraft).not.toHaveBeenCalled();
  await press("Keep it");
  expect(box("Buy seeds")).toBeTruthy();
  await press("Discard");
  await press("Discard the draft");
  expect(api.dropDraft).toHaveBeenCalledWith("1", held === null ? two().at : held.at);
  expect(screen.queryByRole("region", { name: "Draft notes" })).toBeNull();
});

test("a draft with no lines says so", async () => {
  held = draft({ silent: [{ first: 1, last: 2, message_id: "q1" }] });
  await open();
  section().getByText("The model found nothing to note.");
  expect(section().queryByText(/No lines came from/)).toBeNull();
  expect(section().queryByRole("button", { name: "Save checked lines" })).toBeNull();
  await press("Discard");
  expect(api.dropDraft).toHaveBeenCalledWith("1", draft().at);
});

test("a chat that has gone on since can be drafted again", async () => {
  held = { ...two(), behind: true };
  await open();
  section().getByText("The chat has gone on since this draft.");
  await press("Draft again");
  await press("Replace the draft");
  expect(api.startDraft).toHaveBeenCalledWith("1", "qwen");
});

test("a failed draft shows why, with Try again and Discard", async () => {
  held = draft({ state: "failed", problem: "The model stopped." });
  await open();
  section().getByText("The model stopped.");
  button("Discard");
  await press("Try again");
  expect(api.startDraft).toHaveBeenCalledWith("1", "qwen");
});

// -- one press loses nothing

test("Draft again asks once, since ticks and changes go with the old draft", async () => {
  held = { ...two(), behind: true };
  await open();
  await tick("Buy seeds");
  await press("Draft again");
  expect(api.startDraft).not.toHaveBeenCalled();
  expect(document.activeElement).toBe(button("Keep it"));
  await press("Keep it");
  expect(box("Buy seeds").checked).toBe(true);
  expect(document.activeElement).toBe(button("Draft again"));
});

test("without lines there is nothing to ask about", async () => {
  held = draft({ behind: true });
  await open();
  await press("Draft again");
  expect(api.startDraft).toHaveBeenCalledWith("1", "qwen");
});

test("ticks of a replaced draft do not tick the next one", async () => {
  held = two();
  await open();
  await tick("Buy seeds");
  held = draft({ at: "2026-12-30T11:00:00+00:00", lines: [draftLine("z", { text: "Buy seeds" })] });
  await next();
  expect(box("Buy seeds").checked).toBe(false);
  expect(button("Save checked lines").disabled).toBe(true);
});

test("a second press on Draft notes or Save, before the first is answered, sends once", async () => {
  const started = later<Draft>();
  vi.mocked(api.startDraft).mockReturnValue(started.promise);
  await open();
  act(() => { button("Draft notes").click(); button("Draft notes").click(); });
  await wait();
  expect(api.startDraft).toHaveBeenCalledTimes(1);
  held = two();
  started.resolve(held);
  await wait();
  const saved = later<{ saved: number; removed: number }>();
  vi.mocked(api.saveDraft).mockReturnValue(saved.promise);
  await tick("Buy seeds");
  await press("Save checked lines");
  await press("Save checked lines");
  expect(api.saveDraft).toHaveBeenCalledTimes(1);
  held = null;
  saved.resolve({ saved: 1, removed: 0 });
  await wait();
  expect(document.activeElement).toBe(button("Draft notes")); // the second press did not lose it
});

test("a refused start leaves the keyboard on the button", async () => {
  const started = later<Draft>();
  vi.mocked(api.startDraft).mockReturnValue(started.promise);
  await open();
  button("Draft notes").focus();
  await press("Draft notes");
  expect(document.activeElement).toBe(button("Draft notes"));
  started.reject(new api.ApiError("failed", "No.", 500));
  await wait();
  expect(document.activeElement).toBe(button("Draft notes"));
});

test("once the draft is there the keyboard goes to it", async () => {
  await open();
  button("Draft notes").focus();
  await press("Draft notes");
  expect(document.activeElement).toBe(section().getByRole("heading", { name: "Draft notes" }));
});

// -- the end is said

const said = () => document.querySelector(".draft-place [role=status]")!.textContent;
const running = () => draft({ state: "running", done: 0, parts: 2 });

test("one line that stays says how far it is and how it ended, and takes the keyboard from Stop", async () => {
  held = running();
  await open();
  const line = document.querySelector(".draft-place [role=status]")!;
  expect(said()).toBe("Qwen3.5 9B is reading the chat, part 1 of 2");
  button("Stop").focus();
  held = two();
  await next();
  expect(document.querySelector(".draft-place [role=status]")).toBe(line);
  expect(said()).toBe("The draft is ready, 2 lines.");
  expect(document.activeElement).toBe(section().getByRole("heading", { name: "Draft notes" }));
});

test("a failure is said too, and the keyboard stays where it was elsewhere", async () => {
  held = running();
  await open();
  screen.getByRole<HTMLTextAreaElement>("textbox", { name: /^(Ask |Qwen)/ }).focus();
  held = draft({ state: "failed", problem: "The model stopped." });
  await next();
  expect(said()).toBe("The draft failed. The model stopped.");
  expect(document.activeElement!.tagName).toBe("TEXTAREA");
});

test("a draft that was ready already is not announced", async () => {
  held = two();
  await open();
  expect(said()).toBe("");
});

// -- Done checks the line

test("a line that is empty or too long is not closed", async () => {
  held = two();
  await open();
  await press(row("Buy seeds").getByRole("button", { name: "Edit" }));
  const field = () => screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Line" });
  fireEvent.change(field(), { target: { value: "x".repeat(301) } });
  await press("Done");
  expect(screen.getByRole("alert").textContent).toBe("A line can have at most 300 characters.");
  expect(field().value).toHaveLength(301);
  fireEvent.change(field(), { target: { value: "  " } });
  expect(screen.getByRole("alert").textContent).toBe("Write something in the line first.");
  expect(button("Done").disabled).toBe(true);
  fireEvent.change(field(), { target: { value: "x".repeat(300) } });
  expect(screen.queryByRole("alert")).toBeNull();
  await press("Done");
  expect(screen.queryByRole("textbox", { name: "Line" })).toBeNull();
});

test("an open change on an unticked line holds Save back, an untouched form does not", async () => {
  held = two();
  await open();
  await tick("Buy seeds");
  await press(row("Dig in March").getByRole("button", { name: "Edit" }));
  expect(button("Save checked lines").disabled).toBe(false);
  fireEvent.change(screen.getByRole("textbox", { name: "Line" }), { target: { value: "Dig in May" } });
  expect(button("Save checked lines").disabled).toBe(true);
  expect(describedBy(button("Save checked lines"))).toBe("Press Done or Cancel on the line you are editing first.");
});

// -- an old refusal goes, and what a save came to stays with its chat

const full = () => new api.ApiError("full", "The notes page is full.", 409);
async function refused(error: Error) {
  vi.mocked(api.saveDraft).mockRejectedValue(error);
  await tick("Buy seeds");
  await press("Save checked lines");
}

test("a refusal goes with a tick, an edit or another draft", async () => {
  held = two();
  await open();
  await refused(full());
  await tick("Dig in March");
  expect(screen.queryByRole("alert")).toBeNull();
  await press("Save checked lines");
  screen.getByRole("alert");
  await press(row("Dig in March").getByRole("button", { name: "Edit" }));
  expect(screen.queryByRole("alert")).toBeNull();
  await press("Cancel");
  await press("Save checked lines");
  held = { ...two(), at: "2026-12-30T11:00:00+00:00" };
  await next();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("a busy refusal goes once nothing runs", async () => {
  held = two();
  await open();
  now = { ...now, running: { message_id: "x", chat_id: "2", model: "qwen" } };
  await refused(new api.ApiError("busy", "Busy.", 409));
  screen.getByRole("alert");
  await next({ running: null });
  expect(screen.queryByRole("alert")).toBeNull();
});

test("a refusal that came after the chat was left shows on return, and so does a save", async () => {
  held = two();
  await open();
  const sent = later<{ saved: number; removed: number }>();
  vi.mocked(api.saveDraft).mockReturnValueOnce(sent.promise);
  await tick("Buy seeds");
  await press("Save checked lines");
  await toChat("Other");
  sent.reject(full());
  await wait();
  expect(screen.queryByRole("alert")).toBeNull();
  await toChat("First");
  expect(screen.getByRole("alert").textContent).toBe("The notes page is full.");
  const again = later<{ saved: number; removed: number }>();
  vi.mocked(api.saveDraft).mockReturnValueOnce(again.promise);
  await press("Save checked lines");
  await toChat("Other");
  held = null;
  again.resolve({ saved: 1, removed: 0 });
  await wait();
  expect(screen.queryByText("1 line saved to notes.")).toBeNull();
  await toChat("First");
  expect(said()).toBe("1 line saved to notes.");
});

const lost = () => new api.ApiError("offline", "The app is not running.", 0);
const CHECK = "Check your notes: the lines may have been saved.";

test("a save without an answer, with the draft gone after it, says to look at the notes", async () => {
  held = two();
  await open();
  vi.mocked(api.saveDraft).mockImplementation(async () => { held = null; throw lost(); });
  await tick("Buy seeds");
  await press("Save checked lines");
  expect(screen.getByRole("alert").textContent).toBe(CHECK);
  await next();
  expect(screen.getByRole("alert").textContent).toBe(CHECK);
});

test("with the draft still there it says what went wrong, until the draft is read again", async () => {
  held = two();
  await open();
  vi.mocked(api.getDraft).mockRejectedValue(lost());
  await refused(lost());
  screen.getAllByText("The app is not running.");
  vi.mocked(api.getDraft).mockImplementation(async () => held);
  await wait(10_000);
  expect(screen.queryByText("The app is not running.")).toBeNull();
  expect(box("Buy seeds").checked).toBe(true);
});

// -- the view

/** A wide window, which jsdom does not lay out: the view ends at 600, and the draft begins at `draftAt` of the text. */
function laidOut() {
  const at = { draft: 900 };
  let resized = () => {};
  vi.stubGlobal("ResizeObserver", class {
    constructor(callback: () => void) { resized = callback; }
    observe() {}
    disconnect() {}
  });
  const log = () => document.querySelector<HTMLElement>(".log")!;
  vi.spyOn(Element.prototype, "getBoundingClientRect").mockImplementation(function (this: Element) {
    const top = this.matches(".draft-place") ? at.draft - log().scrollTop : this.matches(".log") ? 100 : 0;
    const bottom = this.matches(".log") ? 600 : top;
    return { top, bottom, left: 0, right: 0, width: 0, height: bottom - top, x: 0, y: top, toJSON: () => null };
  });
  let scrolled = 0;
  Object.defineProperties(HTMLElement.prototype, {
    scrollTop: { configurable: true, get: () => scrolled, set: (to: number) => { scrolled = Math.max(0, to); } },
    scrollHeight: { configurable: true, get: () => at.draft + 2_000 }, // the draft is tall
    clientHeight: { configurable: true, get: () => 500 },
  });
  const style = document.head.appendChild(document.createElement("style"));
  style.textContent = ".log { overflow-y: auto; }";
  return {
    at, log,
    resized: () => resized(),
    /** As the person does it. */
    scroll: (to: number) => { log().scrollTop = to; fireEvent.scroll(log()); },
  };
}
afterEach(() => {
  for (const name of ["scrollTop", "scrollHeight", "clientHeight"]) Reflect.deleteProperty(HTMLElement.prototype, name);
  document.head.querySelectorAll("style").forEach((style) => style.remove());
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

const answering = () => {
  vi.stubGlobal("fetch", FakeStream.fetch);
  FakeStream.reset();
};

test("opening a chat with a waiting draft shows the end of the last answer", async () => {
  const view = laidOut();
  held = two();
  await open();
  view.resized();
  expect(view.log().scrollTop).toBe(300);
});

test("an answer that runs is still followed on return to a chat with a draft", async () => {
  answering();
  const view = laidOut();
  held = two();
  stored = { ...stored, ...openChat([question("q1", null), message("a1", "q1", { state: "writing", content: "Half" })]), project_id: "p" };
  await open();
  view.resized();
  expect(view.log().scrollTop).toBe(300);
  await toChat("Other");
  await toChat("First");
  view.resized();
  view.at.draft = 1_400; // the answer has grown
  view.resized();
  expect(view.log().scrollTop).toBe(800);
});

test("a question sent from within a tall draft goes to the answer, not to the draft's end", async () => {
  answering();
  const view = laidOut();
  held = two();
  vi.mocked(api.sendMessage).mockImplementation(async (_id, ask) => ({ user: question("q2", "a1", ask.text),
    reply: message("a2", "q2", { state: "waiting", content: "", request_id: ask.request_id }) }));
  await open();
  view.resized();
  view.scroll(1_500); // reading the draft
  view.resized();
  expect(view.log().scrollTop).toBe(1_500); // where it is left
  const ask = screen.getByRole<HTMLTextAreaElement>("textbox", { name: /^Ask / });
  fireEvent.change(ask, { target: { value: "And then?" } });
  fireEvent.keyDown(ask, { key: "Enter" });
  await wait();
  view.at.draft = 1_100;
  fireEvent.scroll(view.log()); // of the jump back up, which a browser says only after the question is on the page
  view.resized();
  expect(view.log().scrollTop).toBe(500);
  view.at.draft = 1_300;
  view.resized();
  expect(view.log().scrollTop).toBe(700);
});

// The draft begins inside the view, which is not the person having scrolled past the end.
for (const from of [0, 200]) {
  test(`in a short chat a question sent from ${from} is followed`, async () => {
    answering();
    const view = laidOut();
    view.at.draft = 300;
    held = two();
    vi.mocked(api.sendMessage).mockImplementation(async (_id, ask) => ({ user: question("q2", "a1", ask.text),
      reply: message("a2", "q2", { state: "waiting", content: "", request_id: ask.request_id }) }));
    await open();
    view.resized();
    view.scroll(from);
    const ask = screen.getByRole<HTMLTextAreaElement>("textbox", { name: /^Ask / });
    fireEvent.change(ask, { target: { value: "And then?" } });
    fireEvent.keyDown(ask, { key: "Enter" });
    await wait();
    fireEvent.scroll(view.log()); // of the jump, if there was one
    fireEvent.scroll(ask); // the message box and the chat list scroll by themselves
    view.at.draft = 400;
    view.resized();
    expect(view.log().scrollTop).toBe(0);
    fireEvent.scroll(view.log());
    view.at.draft = 1_300;
    view.resized();
    expect(view.log().scrollTop).toBe(700);
  });
}

test("where the message box is not at the bottom, as on a phone on its side, the window's bottom is the edge", async () => {
  vi.stubGlobal("innerHeight", 380);
  const view = laidOut();
  const style = document.head.appendChild(document.createElement("style"));
  style.textContent = ".log { overflow-y: visible; } .ask { position: static; }";
  vi.mocked(Element.prototype.getBoundingClientRect).mockImplementation(function (this: Element) {
    const top = this.matches(".draft-place") ? 700 : this.matches(".ask") ? 1_500 : 0; // the box after the draft
    return { top, bottom: top, left: 0, right: 0, width: 0, height: 0, x: 0, y: top, toJSON: () => null };
  });
  const scrollBy = vi.spyOn(window, "scrollBy").mockImplementation(() => {});
  held = two();
  await open();
  view.resized();
  expect(scrollBy.mock.calls.at(-1)).toEqual([0, 320]);
});

test("a draft that gets ready while watched is shown from its heading, and stays there", async () => {
  const view = laidOut();
  held = running();
  await open();
  const scrolled = vi.mocked(Element.prototype.scrollIntoView);
  expect(scrolled).not.toHaveBeenCalled();
  held = two();
  await next();
  expect(scrolled.mock.contexts).toEqual([section().getByRole("heading", { name: "Draft notes" })]);
  view.scroll(900);
  view.resized();
  expect(view.log().scrollTop).toBe(900);
});

// -- refusals and the keyboard around another draft

test("a save refused because the draft was replaced still says so beside the new one", async () => {
  held = two();
  await open();
  vi.mocked(api.saveDraft).mockImplementation(async () => {
    held = { ...two(), at: "2026-12-30T11:00:00+00:00" };
    throw new api.ApiError("changed", "This draft was changed meanwhile. Look at it again.", 409);
  });
  await tick("Buy seeds");
  await press("Save checked lines");
  await next();
  expect(screen.getByRole("alert").textContent).toBe("This draft was changed meanwhile. Look at it again.");
  held = { ...two(), at: "2026-12-30T12:00:00+00:00" };
  await next();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("a draft that went while Stop had the keyboard leaves the next one alone", async () => {
  held = running();
  await open();
  button("Stop").focus();
  held = null;
  await next();
  screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" }).focus();
  held = two();
  await next();
  expect(document.activeElement).toBe(screen.getByRole("combobox", { name: "Model" }));
  cleanup();
  held = running();
  await open();
  button("Stop").focus();
  held = null;
  await next();
  held = two();
  await next();
  expect(document.activeElement).toBe(document.body);
});

// -- on the project's start screen

test("the start screen names the chats with a draft that waits, and opens them", async () => {
  history.replaceState(null, "", "/#/project/p");
  vi.mocked(api.getNotes).mockResolvedValue({ ...notePage(), drafts: [
    { chat_id: "1", title: "First", lines: 3 }, { chat_id: "2", title: "Other", lines: 0 }] });
  await open(null);
  const notes = within(screen.getByRole("region", { name: "Notes" }));
  notes.getByText("A draft with no lines waits in Other.");
  const waiting = within(notes.getByText("3 drafted lines wait in First.").closest("li")!);
  expect(describedBy(waiting.getByRole("button", { name: "Open chat" }))).toBe("3 drafted lines wait in First.");
  await press(waiting.getByRole("button", { name: "Open chat" }));
  expect(location.hash).toBe("#/chat/1");
});

test("they stay listed when a line is added there", async () => {
  history.replaceState(null, "", "/#/project/p");
  vi.mocked(api.getNotes).mockResolvedValue({ ...notePage(), drafts: [{ chat_id: "1", title: "First", lines: 1 }] });
  vi.mocked(api.addNote).mockResolvedValue(notePage([noteLine("n")]));
  await open(null);
  await press("Add a line");
  fireEvent.change(screen.getByRole("textbox", { name: "Line" }), { target: { value: "Line n" } });
  await press("Save");
  screen.getByText("Line n");
  screen.getByText("1 drafted line waits in First.");
});
