/* Saving a line from a message and opening it again, inside the whole page. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { catchUp, chat, message, noteLine, notePage, openChat, openProject, project, question, source, status } from "./fixtures";
import type { OpenChat } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, getStatus: vi.fn(), listChats: vi.fn(), getChat: vi.fn(), updateChat: vi.fn(), listProjects: vi.fn(),
    getProject: vi.fn(), getNotes: vi.fn(), getCatchUp: vi.fn(), addNote: vi.fn(), getDraft: vi.fn() };
});

let stored: OpenChat;
const LONG = `Dig the beds in March. ${"Then wait. ".repeat(30)}`;

beforeEach(() => {
  vi.useFakeTimers();
  history.replaceState(null, "", "/#/chat/1");
  Element.prototype.scrollIntoView = vi.fn();
  stored = { ...openChat([question("q1", null, "When do I dig?"), message("a1", "q1", { content: LONG }),
    question("q2", "a1", "And then?"), message("a2", "q2", { content: "Plant." })]), project_id: "p" };
  vi.mocked(api.getStatus).mockImplementation(async () => status());
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First", { project_id: "p" }), chat("2", "Other", { project_id: "p" })]);
  vi.mocked(api.listProjects).mockResolvedValue([project("p", "Garden")]);
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden"));
  vi.mocked(api.getChat).mockImplementation(async (id) => (id === "1" ? stored : { ...openChat([]), id, project_id: "p" }));
  vi.mocked(api.updateChat).mockImplementation(async (_id, changes) => ({ ...stored, ...changes }));
  vi.mocked(api.getNotes).mockResolvedValue(notePage());
  vi.mocked(api.getCatchUp).mockResolvedValue(catchUp({ since: null, chat: null }));
  vi.mocked(api.addNote).mockResolvedValue(notePage([noteLine("n")]));
});
afterEach(() => {
  cleanup();
  window.getSelection()!.removeAllRanges();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const open = async () => { render(<App />); await wait(); };
const article = (id: string) => document.getElementById(`answer-${id}`)!;
const saveOf = (id: string) => within(article(id)).getByRole<HTMLButtonElement>("button", { name: /^Save(d)? to notes$/ });
const press = async (button: HTMLElement) => { fireEvent.click(button); await wait(); };
const field = () => screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Line" });
const save = () => press(screen.getByRole("button", { name: "Save" }));
const words = (id: string) => article(id).querySelector(".answer, .question-text")!.querySelector("p")?.firstChild
  ?? article(id).querySelector(".question-text")!.firstChild!;
/** Marks from one text to another, as a drag with the mouse does. */
const mark = (from: Node, start: number, to: Node, end: number) => window.getSelection()!.setBaseAndExtent(from, start, to, end);

test("each question and finished answer of a project's chat can be saved", async () => {
  await open();
  for (const id of ["q1", "a1", "q2", "a2"]) saveOf(id);
});

test("a chat outside a project has no such button", async () => {
  stored = { ...stored, project_id: null };
  await open();
  expect(screen.queryByRole("button", { name: "Save to notes" })).toBeNull();
});

test("stepping between answers keeps one Copy button and one Save to notes, for the answer shown", async () => {
  const warned = vi.spyOn(console, "error").mockImplementation(() => {});
  const writeText = vi.fn(async () => {});
  vi.stubGlobal("navigator", { clipboard: { writeText } });
  const versions = [question("q1", null, "When do I dig?"), message("a1", "q1", { content: "In March." }),
    message("a2", "q1", { content: "In May." }), question("q2", null, "When do I plant?")];
  stored = { ...openChat(versions, "a2"), project_id: "p" };
  vi.mocked(api.updateChat).mockImplementation(async (_id, changes) => (stored = { ...stored, ...changes }));
  await open();
  const names = () => screen.getAllByRole("button", { name: /^(Copy|Save to notes)$/ }).map(({ textContent }) => textContent);
  for (const [step, text] of [["Previous", "In March."], ["Next", "In May."], ["Previous", "In March."]]) {
    await press(screen.getByRole("button", { name: `${step} answer` }));
    screen.getByText(text);
    expect(names()).toEqual(["Save to notes", "Copy", "Save to notes"]); // the first is the question's
    await press(screen.getByRole("button", { name: "Copy" }));
    expect(writeText).toHaveBeenLastCalledWith(text);
    await wait(2_000);
  }
  await press(screen.getByRole("button", { name: "Next question" }));
  expect(names()).toEqual(["Save to notes"]);
  await press(screen.getByRole("button", { name: "Previous question" }));
  expect(names()).toEqual(["Save to notes", "Copy", "Save to notes"]);
  expect(warned).not.toHaveBeenCalled();
  warned.mockRestore();
  vi.unstubAllGlobals();
});

test("the button says whether its form is open", async () => {
  await open();
  const expanded = () => saveOf("q1").getAttribute("aria-expanded");
  expect(expanded()).toBe("false");
  await press(saveOf("q1"));
  expect(expanded()).toBe("true");
  await press(saveOf("q1"));
  expect(expanded()).toBe("false");
});

test("a short message is the line, and saving says so for 2 seconds", async () => {
  await open();
  await press(saveOf("q1"));
  expect(field().value).toBe("When do I dig?");
  expect(document.activeElement).toBe(field());
  expect(screen.getByRole<HTMLSelectElement>("combobox", { name: "Heading" }).value).toBe("decisions");
  await save();
  expect(api.addNote).toHaveBeenCalledWith("p", { heading: "decisions", text: "When do I dig?", message_id: "q1", quote: "", privacy: "private" });
  expect(screen.queryByRole("textbox", { name: "Line" })).toBeNull();
  expect(saveOf("q1").textContent).toBe("Saved to notes");
  expect(saveOf("q1").querySelector("[aria-live]")!.textContent).toBe("Saved to notes");
  expect(document.activeElement).toBe(saveOf("q1"));
  await wait(2_000);
  expect(saveOf("q1").textContent).toBe("Save to notes");
});

test("a long message leaves the line empty, and Cancel closes the form", async () => {
  await open();
  await press(saveOf("a1"));
  expect(field().value).toBe("");
  await press(screen.getByRole("button", { name: "Cancel" }));
  expect(screen.queryByRole("textbox", { name: "Line" })).toBeNull();
  expect(document.activeElement).toBe(saveOf("a1"));
  expect(api.addNote).not.toHaveBeenCalled();
});

test("the words selected in the message are the line and the quote, also when the press clears the selection", async () => {
  await open();
  mark(words("a1"), 0, words("a1"), 22);
  const button = saveOf("a1");
  fireEvent.pointerDown(button);
  expect(fireEvent.mouseDown(button)).toBe(false); // which would move the selection
  window.getSelection()!.removeAllRanges(); // as some browsers do nonetheless
  fireEvent.click(button, { detail: 1 });
  await wait();
  expect(field().value).toBe("Dig the beds in March.");
  await save();
  expect(api.addNote).toHaveBeenCalledWith("p",
    { heading: "decisions", text: "Dig the beds in March.", message_id: "a1", quote: "Dig the beds in March.", privacy: "private" });
});

test("the keyboard takes the selection as it is then", async () => {
  await open();
  fireEvent.pointerDown(saveOf("a2")); // a press that was dragged away
  mark(words("a2"), 0, words("a2"), 3);
  await press(saveOf("a2"));
  expect(field().value).toBe("Pla");
});

test("a selection inside another message is not taken", async () => {
  await open();
  mark(words("a1"), 0, words("a1"), 22);
  await press(saveOf("q1"));
  expect(field().value).toBe("When do I dig?");
});

test("nor is one that only begins or only ends in the message", async () => {
  await open();
  mark(words("q1"), 0, words("a1"), 5);
  await press(saveOf("q1"));
  expect(field().value).toBe("When do I dig?");
  await press(screen.getByRole("button", { name: "Cancel" }));
  await press(saveOf("a1"));
  expect(field().value).toBe("");
});

test("a refusal shows in the form, and its text stays", async () => {
  vi.mocked(api.addNote).mockRejectedValue(new api.ApiError("too_long", "A line can have at most 300 characters.", 422));
  await open();
  await press(saveOf("q1"));
  fireEvent.change(field(), { target: { value: "Dig late" } });
  await save();
  expect(within(article("q1")).getByRole("alert").textContent).toBe("A line can have at most 300 characters.");
  expect(field().value).toBe("Dig late");
  expect(saveOf("q1").textContent).toBe("Save to notes");
});

// -- an answer's words as they are shown, without its source marks

async function openAnswer(content: string, asked = "How long [3]?") {
  stored = { ...openChat([question("q1", null, asked), message("a1", "q1",
    { content, source_label: "files", sources: [source(1), source(2), source(3)] })]), project_id: "p" };
  await open();
}
const answer = () => article("a1").querySelector(".answer")!;
/** The text on the page that holds these words. */
const textWith = (part: string) => {
  const texts = document.createTreeWalker(answer(), NodeFilter.SHOW_TEXT);
  while (texts.nextNode()) if (texts.currentNode.textContent!.includes(part)) return texts.currentNode;
  throw new Error(`not shown: ${part}`);
};

test.each([
  ["It starts below **30 percent** and runs for 20 seconds [3].", "It starts below 30 percent and runs for 20 seconds."],
  ["Wet [1, 2] soil [1-3], and `a[3]` stays [[2]]", "Wet soil, and a[3] stays"],
  ["Wet [1], [2] (see [3]) and dry ([1])", "Wet (see) and dry"],
  ["[3] Dig. Year [2027] and [9] stay, with 1, 2 [1, 9] 3.", "Dig. Year [2027] and [9] stay, with 1, 2 3."],
  ["- Dig the *beds* [1]\n- Water\n\nThen\\\nwait [2].\n\n| a | b |\n| - | - |\n| c | d |", "Dig the beds Water Then wait. a b c d"],
  ["The load is $\\frac{a}{2}$ [1].", "The load is $\\frac{a}{2}$."],
])("the whole of %j becomes the line %j", async (content, words) => {
  await openAnswer(content);
  await press(saveOf("a1"));
  expect(field().value).toBe(words);
});

test("a selection across a source mark leaves it out of the line and the quote", async () => {
  await openAnswer("It runs for **20 seconds** [3], then [1, 2] stops. Later.");
  mark(textWith("It runs"), 3, textWith(" stops"), 7);
  await press(saveOf("a1"));
  expect(field().value).toBe("runs for 20 seconds, then stops.");
  await save();
  expect(api.addNote).toHaveBeenCalledWith("p", { heading: "decisions", text: "runs for 20 seconds, then stops.",
    message_id: "a1", quote: "runs for 20 seconds, then stops.", privacy: "private" });
});

test("so does one that ends inside a mark, and one inside a formula takes the whole of it", async () => {
  await openAnswer("It runs [1, 2] for $x^2$ days");
  mark(textWith("It runs"), 0, textWith(", "), 1);
  await press(saveOf("a1"));
  expect(field().value).toBe("It runs");
  await press(screen.getByRole("button", { name: "Cancel" }));
  const inFormula = answer().querySelector(".katex-html")!;
  mark(inFormula, 0, textWith(" days"), 5);
  await press(saveOf("a1"));
  expect(field().value).toBe("$x^2$ days");
});

test("the limit is for the words without marks", async () => {
  await openAnswer(`${"x".repeat(299)}. ${"[1] ".repeat(9)}`);
  await press(saveOf("a1"));
  expect(field().value).toBe(`${"x".repeat(299)}.`);
});

test("a question stays as it was typed, and so does a number in an answer without sources", async () => {
  await openAnswer("Dig [3].", "Is **this** in [3]?");
  await press(saveOf("q1"));
  expect(field().value).toBe("Is **this** in [3]?");
  cleanup();
  stored = { ...openChat([question("q1", null, "And?"), message("a1", "q1", { content: "Dig [3]." })]), project_id: "p" };
  await open();
  await press(saveOf("a1"));
  expect(field().value).toBe("Dig [3].");
});

// -- what is typed is kept

const toChat = async (title: string) => { await press(screen.getByRole("button", { name: title })); };
const line = () => screen.queryByRole<HTMLTextAreaElement>("textbox", { name: "Line" });
const type = (value: string) => fireEvent.change(field(), { target: { value } });
function later<T>() {
  let resolve!: (value: T) => void;
  return { promise: new Promise<T>((yes) => { resolve = yes; }), resolve };
}

test("an unsent form keeps its text through another chat, without taking the keyboard", async () => {
  await open();
  await press(saveOf("q1"));
  type("Dig late");
  fireEvent.change(screen.getByRole("combobox", { name: "Heading" }), { target: { value: "steps" } });
  await toChat("Other");
  expect(line()).toBeNull();
  await toChat("First");
  expect(field().value).toBe("Dig late");
  expect(screen.getByRole<HTMLSelectElement>("combobox", { name: "Heading" }).value).toBe("steps");
  expect(document.activeElement).not.toBe(field());
  await save();
  expect(api.addNote).toHaveBeenCalledWith("p", { heading: "steps", text: "Dig late", message_id: "q1", quote: "", privacy: "private" });
  await toChat("Other");
  await toChat("First");
  expect(line()).toBeNull();
});

test("Cancel forgets it", async () => {
  await open();
  await press(saveOf("q1"));
  type("Dig late");
  await press(screen.getByRole("button", { name: "Cancel" }));
  await toChat("Other");
  await toChat("First");
  expect(line()).toBeNull();
});

test("a save that ends after the chat was left drops what it saved", async () => {
  const sent = later<ReturnType<typeof notePage>>();
  vi.mocked(api.addNote).mockReturnValue(sent.promise);
  await open();
  await press(saveOf("q1"));
  await save();
  await toChat("Other");
  sent.resolve(notePage());
  await wait();
  await toChat("First");
  expect(line()).toBeNull();
});

test("an old save does not close a form opened after it", async () => {
  const sent = later<ReturnType<typeof notePage>>();
  vi.mocked(api.addNote).mockReturnValue(sent.promise);
  await open();
  await press(saveOf("q1"));
  await save();
  await press(screen.getByRole("button", { name: "Cancel" }));
  await press(saveOf("q1"));
  type("Another line");
  sent.resolve(notePage());
  await wait();
  expect(field().value).toBe("Another line");
  expect(document.activeElement).not.toBe(saveOf("q1"));
});

// -- Open message

async function fromNotes(messageId: string, chatId = "1") {
  history.replaceState(null, "", "/#/project/p");
  vi.mocked(api.getNotes).mockResolvedValue(notePage([noteLine("n", { chat_id: chatId, message_id: messageId })]));
  await open();
  await press(screen.getByRole("button", { name: "Open message" }));
}

test("Open message shows the chat on the branch that holds it, and gives it the keyboard", async () => {
  stored = { ...openChat([question("q1", null, "First try"), message("a1", "q1"), question("q9", null, "Second try"), message("a9", "q9")]),
    project_id: "p" };
  await fromNotes("q1");
  expect(api.updateChat).toHaveBeenCalledWith("1", { active_leaf: "a1" });
  expect(location.hash).toBe("#/chat/1");
  expect(document.activeElement).toBe(article("q1"));
  expect(vi.mocked(Element.prototype.scrollIntoView).mock.contexts).toContain(article("q1"));
});

test("a message on the shown branch is not a reason to change the branch", async () => {
  await fromNotes("a1");
  expect(document.activeElement).toBe(article("a1"));
  expect(api.updateChat).not.toHaveBeenCalled();
});

test("a message that is gone is said", async () => {
  await fromNotes("zz");
  expect(screen.getByRole("alert").textContent).toBe("That message is no longer there.");
});

test("and so is one whose chat is gone", async () => {
  vi.mocked(api.getChat).mockRejectedValue(new api.ApiError("not_found", "That is not here any more.", 404));
  await fromNotes("a1");
  expect(screen.getByRole("alert").textContent).toBe("That message is no longer there.");
});

// As a triple click in Chrome does with the last paragraph.
test("a selection that ends where the next part begins is still the message's", async () => {
  await open();
  mark(words("a1"), 0, article("a1").querySelector(".answer")!.nextElementSibling!, 0);
  await press(saveOf("a1"));
  expect(field().value).toBe(LONG.trim());
});

test("a question with an unfinished edit gets the keyboard too", async () => {
  vi.mocked(api.getNotes).mockResolvedValue(notePage([noteLine("n", { chat_id: "1", message_id: "q1" })]));
  await open();
  await press(within(article("q1")).getByRole("button", { name: "Edit" }));
  await press(screen.getByRole("button", { name: "Garden" }));
  await press(screen.getByRole("button", { name: "Open message" }));
  expect(document.activeElement).toBe(article("q1"));
  expect(within(article("q1")).getByRole<HTMLTextAreaElement>("textbox").value).toBe("When do I dig?");
});

// -- leftovers of the review

const heading = () => screen.getByRole<HTMLSelectElement>("combobox", { name: "Heading" });

test("while it is being saved the heading is off, also after another chat, and it cannot be sent again", async () => {
  const sent = later<ReturnType<typeof notePage>>();
  vi.mocked(api.addNote).mockReturnValue(sent.promise);
  await open();
  await press(saveOf("q1"));
  await save();
  expect(heading().disabled).toBe(true);
  await toChat("Other");
  await toChat("First");
  expect(heading().disabled).toBe(true);
  expect(field().readOnly).toBe(true);
  await save();
  fireEvent.keyDown(field(), { key: "Enter" });
  await wait();
  expect(api.addNote).toHaveBeenCalledTimes(1);
  sent.resolve(notePage());
  await wait();
  expect(line()).toBeNull();
});

test("a refusal after the chat was left gives the form back", async () => {
  let refuse!: (error: Error) => void;
  vi.mocked(api.addNote).mockReturnValueOnce(new Promise((_yes, no) => { refuse = no; }));
  await open();
  await press(saveOf("q1"));
  await save();
  await toChat("Other");
  await toChat("First");
  refuse(new api.ApiError("full", "The notes page is full.", 409));
  await wait();
  expect(heading().disabled).toBe(false);
  await save();
  expect(api.addNote).toHaveBeenCalledTimes(2);
});

test("a refusal for a form that was closed and opened again stands outside the new one", async () => {
  let refuse!: (error: Error) => void;
  vi.mocked(api.addNote).mockReturnValue(new Promise((_yes, no) => { refuse = no; }));
  await open();
  await press(saveOf("q1"));
  await save();
  await press(screen.getByRole("button", { name: "Cancel" }));
  await press(saveOf("q1"));
  refuse(new api.ApiError("full", "The notes page is full.", 409));
  await wait();
  const alert = within(article("q1")).getByRole("alert");
  expect(alert.textContent).toBe("The notes page is full.");
  expect(alert.closest(".note-form")).toBeNull();
  fireEvent.change(field(), { target: { value: "Another" } });
  await wait();
  expect(within(article("q1")).queryByRole("alert")).toBeNull();
});

test("Escape drops an edit from inside the box, not when the box itself has the keyboard", async () => {
  await open();
  await press(within(article("q1")).getByRole("button", { name: "Edit" }));
  fireEvent.keyDown(article("q1"), { key: "Escape" });
  await wait();
  const typed = within(article("q1")).getByRole("textbox");
  fireEvent.keyDown(typed, { key: "Escape" });
  await wait();
  expect(within(article("q1")).queryByRole("textbox")).toBeNull();
});

test("a line is saved for the project as it was shown when the form was opened", async () => {
  await open();
  await press(saveOf("q1"));
  vi.mocked(api.addNote).mockRejectedValueOnce(new api.ApiError("changed", "This project was changed meanwhile. Open it again.", 409));
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden", { privacy: "public" }));
  await save();
  expect(screen.getByRole("alert").textContent).toBe(
    "This project was made public meanwhile. Nothing was saved."); // its chats are private then, and so is a line from them
  expect(field().value).toBe("When do I dig?");
  await save();
  expect(vi.mocked(api.addNote).mock.calls.map(([, { privacy }]) => privacy)).toEqual(["private", "public"]);
});

test.each([
  ["a public chat, from a message that may leave", "public", "public", "cloud", "This line may leave this PC."],
  ["a public chat, from a message that stays", "public", "public", "local", "This line stays on this PC."],
  ["a private chat of a public project", "public", "private", "cloud", "This line stays on this PC."],
  ["a private project", "private", "private", "cloud", null],
] as const)("the form in %s says where the line may go", async (_name, project_privacy, privacy, mark, words) => {
  vi.mocked(api.listProjects).mockResolvedValue([project("p", "Garden", { privacy: project_privacy })]);
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First", { project_id: "p", privacy })]);
  stored = { ...stored, privacy, messages: stored.messages.map((one) => ({ ...one, mark })) };
  await open();
  await press(saveOf("a1"));
  const form = screen.getByRole("group", { name: "Save to notes" });
  expect(/This line [^.]*\./.exec(form.textContent!)?.[0] ?? null).toBe(words);
});
