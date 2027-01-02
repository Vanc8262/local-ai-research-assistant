/* "Catch me up" on a project's start screen, inside the whole page. */
import { act, cleanup, fireEvent, render, renderHook, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { useCatchUp } from "./CatchUp";
import { catchUp, chat, choose, message, noteLine, notePage, openChat, openProject, placeChanges, project, question, status } from "./fixtures";
import type { CatchUp, Changes, Recap, Status } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, getStatus: vi.fn(), listChats: vi.fn(), getChat: vi.fn(), listProjects: vi.fn(),
    getProject: vi.fn(), getNotes: vi.fn(), getDraft: vi.fn(), loadModel: vi.fn(), getCatchUp: vi.fn(), getChanges: vi.fn(),
    startRecap: vi.fn(), stopRecap: vi.fn(), addNote: vi.fn(), changeNote: vi.fn(), removeNote: vi.fn(), restoreNotes: vi.fn(),
    noteVersions: vi.fn(), noteVersion: vi.fn() };
});

let now: Status;
let held: CatchUp;
let changed: Changes;

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date(2027, 0, 1, 18, 0)); // a Friday
  history.replaceState(null, "", "/#/project/p");
  Element.prototype.scrollIntoView = vi.fn();
  now = status();
  held = catchUp();
  changed = { since: held.since, places: [] };
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now }));
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First", { project_id: "p" })]);
  vi.mocked(api.listProjects).mockResolvedValue([project("p", "Garden"), project("o", "Shed")]);
  vi.mocked(api.getProject).mockImplementation(async (id) => openProject(id, id === "p" ? "Garden" : "Shed"));
  vi.mocked(api.getChat).mockResolvedValue({ ...openChat([question("q1", null, "When do I dig?"), message("a1", "q1")]),
    project_id: "p" });
  vi.mocked(api.getDraft).mockResolvedValue(null);
  vi.mocked(api.getNotes).mockResolvedValue(notePage());
  vi.mocked(api.getCatchUp).mockImplementation(async (id) => (id === "p" ? held : catchUp({ since: null, chat: null })));
  vi.mocked(api.getChanges).mockImplementation(async () => changed);
  vi.mocked(api.stopRecap).mockResolvedValue(null);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const next = async (changes: Partial<Status> = {}) => {
  now = { ...now, revision: now.revision + 1, ...changes };
  await wait(10_000);
};
async function open(model: string | null = "gemma") {
  render(<App />);
  await wait();
  if (model) { choose(model); await wait(); }
}
const button = (name: string) => screen.getByRole<HTMLButtonElement>("button", { name });
const press = async (control: string | HTMLElement) => {
  fireEvent.click(typeof control === "string" ? button(control) : control);
  await wait();
};
const part = () => within(screen.getByRole("region", { name: "Catch me up" }));
const none = () => screen.queryByRole("region", { name: "Catch me up" });
const describedBy = (control: HTMLElement) => control.getAttribute("aria-describedby")!.split(" ")
  .map((id) => document.getElementById(id)!.textContent).join(" ");
function later<T>() {
  let resolve!: (value: T) => void;
  let reject!: (error: Error) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
const recap = { text: "You were planning the beds. Seeds come next.", model: "gemma" };
const toProject = (name: string) => press(name);

// -- the list

test("a project that has had a question starts with where it was left off", async () => {
  await open(null);
  part().getByRole("heading", { name: "Catch me up" });
  part().getByText("Since Tuesday, 3:40 PM");
  part().getByRole("heading", { name: "Where you left off" });
  part().getByText("First");
  part().getByText("When do I dig?");
  expect(api.getCatchUp).toHaveBeenCalledWith("p", expect.anything());
});

test("before the first question there is none, and what changed is not asked for", async () => {
  held = catchUp({ since: null, chat: null });
  await open(null);
  screen.getByRole("region", { name: "Notes" });
  expect(none()).toBeNull();
  expect(api.getChanges).not.toHaveBeenCalled();
});

test.each([
  [new Date(2027, 0, 1, 9, 5), "Since 9:05 AM"],
  [new Date(2026, 11, 26, 9, 5), "Since Saturday, 9:05 AM"],
  [new Date(2026, 11, 25, 23, 0), "Since December 25, 2026"],
])("the time since %s reads %s", async (at, text) => {
  held = catchUp({ since: at.toISOString() });
  await open(null);
  part().getByText(text);
});

test("Open chat goes to the last question", async () => {
  await open(null);
  const control = part().getByRole("button", { name: "Open chat" });
  expect(describedBy(control)).toContain("When do I dig?");
  await press(control);
  expect(document.activeElement).toBe(document.getElementById("answer-q1"));
});

test("the notes' next steps and current state are listed as plain text", async () => {
  held = catchUp({ steps: [noteLine("s", { heading: "steps", text: "Buy **seeds**" })],
    state: [noteLine("c", { heading: "state", text: "Beds are dug" })] });
  await open(null);
  part().getByRole("heading", { name: "Next steps" });
  part().getByText("Buy **seeds**");
  part().getByRole("heading", { name: "Current state" });
  part().getByText("Beds are dug");
});

test("a line added, changed, removed or brought back in the notes shows here at once", async () => {
  let number = 2;
  const steps = (...texts: string[]) => {
    const lines = texts.map((text) => noteLine(text, { heading: "steps", text }));
    const page = notePage(lines, ++number);
    held = catchUp({ steps: lines });
    now = { ...now, revision: now.revision + 1 };
    vi.mocked(api.getNotes).mockResolvedValue(page);
    return page;
  };
  steps("Buy seeds");
  vi.mocked(api.addNote).mockImplementation(async () => steps("Buy seeds", "Dig"));
  vi.mocked(api.changeNote).mockImplementation(async () => steps("Buy seeds", "Dig late"));
  vi.mocked(api.removeNote).mockImplementation(async () => steps("Dig late"));
  vi.mocked(api.noteVersions).mockResolvedValue([{ number: 1, at: held.since!, count: 1 }]);
  vi.mocked(api.noteVersion).mockResolvedValue(notePage([noteLine("Water")]));
  vi.mocked(api.restoreNotes).mockImplementation(async () => steps("Water"));
  await open(null);
  const listed = () => part().getAllByRole("listitem").map(({ textContent }) => textContent);
  const inNotes = (text: string, name: string) => within(within(screen.getByRole("region", { name: "Notes" }))
    .getByText(text).closest("li")!).getByRole("button", { name });
  const write = async (value: string) => {
    fireEvent.change(screen.getByRole("textbox", { name: "Line" }), { target: { value } });
    await press("Save");
  };
  expect(listed()).toEqual(["Buy seeds"]);
  await press("Add a line");
  await write("Dig");
  expect(listed()).toEqual(["Buy seeds", "Dig"]);
  await press(inNotes("Dig", "Edit"));
  await write("Dig late");
  expect(listed()).toEqual(["Buy seeds", "Dig late"]);
  await press(inNotes("Buy seeds", "Remove"));
  expect(listed()).toEqual(["Dig late"]);
  await press("Earlier versions");
  await press(within(screen.getByRole("list", { name: "Earlier versions" })).getByRole("button"));
  await press("Bring this version back");
  expect(listed()).toEqual(["Water"]);
});

test("a title that was cut gets no full stop after its mark", async () => {
  held = catchUp({ drafts: [{ chat_id: "1", title: "All about the…", lines: 2 }, { chat_id: "2", title: "About a…", lines: 0 }] });
  await open(null);
  part().getByText("2 drafted lines wait in All about the…");
  part().getByText("A draft with no lines waits in About a…");
});

test("without such lines there are no headings for them", async () => {
  await open(null);
  expect(part().queryByRole("heading", { name: "Next steps" })).toBeNull();
  expect(part().queryByRole("heading", { name: "Current state" })).toBeNull();
});

test("drafts that wait are listed here, and not a second time in the notes", async () => {
  const drafts = [{ chat_id: "1", title: "First", lines: 2 }];
  held = catchUp({ drafts });
  vi.mocked(api.getNotes).mockResolvedValue({ ...notePage(), drafts });
  await open(null);
  part().getByText("2 drafted lines wait in First.");
  expect(screen.getAllByText("2 drafted lines wait in First.")).toHaveLength(1);
});

test("without Catch me up the notes list them", async () => {
  held = catchUp({ since: null, chat: null });
  vi.mocked(api.getNotes).mockResolvedValue({ ...notePage(), drafts: [{ chat_id: "1", title: "First", lines: 2 }] });
  await open(null);
  within(screen.getByRole("region", { name: "Notes" })).getByText("2 drafted lines wait in First.");
});

test("Catch me up stands before the notes, and the notes before the folders", async () => {
  await open(null);
  const order = [screen.getByRole("region", { name: "Catch me up" }), screen.getByRole("region", { name: "Notes" }),
    screen.getByRole("list", { name: "Folders and repos" })];
  order.slice(1).forEach((later, at) =>
    expect(order[at].compareDocumentPosition(later) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy());
});

test("it is asked for again when something has changed", async () => {
  await open(null);
  held = catchUp({ steps: [noteLine("s", { heading: "steps", text: "Water" })] });
  await next();
  part().getByText("Water");
});

test("when it cannot be read it says why, tries again, and the notes list the drafts", async () => {
  vi.mocked(api.getCatchUp).mockRejectedValueOnce(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  vi.mocked(api.getNotes).mockResolvedValue({ ...notePage(), drafts: [{ chat_id: "1", title: "First", lines: 2 }] });
  await open(null);
  expect(screen.getByRole("alert").textContent).toBe("Something went wrong in the app. Try again.");
  screen.getByText("2 drafted lines wait in First.");
  await wait(10_000);
  part().getByText("When do I dig?");
  expect(screen.queryByRole("alert")).toBeNull();
});

// -- what changed

test("the list shows while what changed is still looked for", async () => {
  const answer = later<Changes>();
  vi.mocked(api.getChanges).mockReturnValue(answer.promise);
  await open(null);
  part().getByText("When do I dig?");
  part().getByText("Looking for changes");
  answer.resolve(changed);
  await wait();
  expect(part().queryByText("Looking for changes")).toBeNull();
  part().getByText("No changes in the files.");
});

test("each place with changes says how many, and opens to the titles and names", async () => {
  changed = { since: held.since, places: [
    placeChanges("r", "app", { commits: [{ hash: "1a2b3c4d", at: "2026-12-30T10:00:00+00:00", title: "Add <b>beds</b>" },
      { hash: "5e6f7a8b", at: "2026-12-30T09:00:00+00:00", title: "" }], more_commits: 2, files: ["src/*a*.py"], more_files: 1 }),
    placeChanges("f", "notes", { kind: "folder", files: ["soil.md"] }),
    placeChanges("q", "quiet"),
  ] };
  await open(null);
  const app = part().getByText("4 commits, 2 files").closest("details")!;
  expect(app.open).toBe(false);
  within(app).getByText("app");
  within(app).getByText("Add <b>beds</b>");
  within(app).getByText("(no message)");
  within(app).getByText("and 2 more commits");
  within(app).getByText("src/*a*.py");
  within(app).getByText("and 1 more file");
  part().getByText("1 file");
  expect(part().queryByText("quiet")).toBeNull();
  expect(part().queryByText("No changes in the files.")).toBeNull();
});

test("a place that could not be read is named, beside what could be read", async () => {
  changed = { since: held.since, places: [placeChanges("r", "app", { files: ["a.py"], problem: "was not found" })] };
  await open(null);
  part().getByText("app was not found.");
  part().getByText("1 file");
});

test("a problem alone does not read as no changes", async () => {
  changed = { since: held.since, places: [placeChanges("r", "app", { problem: "was not found" })] };
  await open(null);
  part().getByText("app was not found.");
  expect(part().queryByText("No changes in the files.")).toBeNull();
});

test("it is not asked for again while it runs, also after the start screen was left, nor when something changes", async () => {
  const answer = later<Changes>();
  vi.mocked(api.getChanges).mockReturnValue(answer.promise);
  await open(null);
  await next();
  await toProject("Shed");
  await toProject("Garden");
  part().getByText("Looking for changes");
  expect(api.getChanges).toHaveBeenCalledTimes(1);
  answer.resolve(changed);
  await wait();
  part().getByText("No changes in the files.");
  await next();
  expect(api.getChanges).toHaveBeenCalledTimes(1);
});

test("a start screen that is opened anew asks again", async () => {
  await open(null);
  await toProject("Shed");
  await toProject("Garden");
  expect(api.getChanges).toHaveBeenCalledTimes(2);
});

test("after an error, Look again asks once more", async () => {
  vi.mocked(api.getChanges).mockRejectedValueOnce(new api.ApiError("offline", "Can't reach it.", 0));
  await open(null);
  part().getByText("Can't reach it.");
  const again = part().getByRole("button", { name: "Look again" });
  again.focus();
  await press(again);
  part().getByText("No changes in the files.");
  expect(part().queryByText("Can't reach it.")).toBeNull();
  expect(api.getChanges).toHaveBeenCalledTimes(2);
  expect(document.activeElement).not.toBe(document.body);
});

// -- the two sentences

test("Put it into words writes the recap on the chosen model, above the list", async () => {
  const answer = later<Recap>();
  vi.mocked(api.startRecap).mockReturnValue(answer.promise);
  await open();
  const control = button("Put it into words");
  control.focus();
  await press(control);
  expect(api.startRecap).toHaveBeenCalledWith("p", "gemma");
  part().getByText("Gemma 4 E4B is writing");
  expect(button("Stop")).toBe(control); // the keyboard keeps its place
  answer.resolve({ text: "Beds are **done**. <i>Seeds</i> next.", model: "gemma" });
  await wait();
  const text = part().getByText("Beds are **done**. <i>Seeds</i> next.");
  part().getByText("Written by Gemma 4 E4B. Check it against the list.");
  expect(text.compareDocumentPosition(part().getByRole("heading", { name: "Where you left off" }))
    & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(button("Put it into words").disabled).toBe(false);
  await next();
  part().getByText("Beds are **done**. <i>Seeds</i> next.");
});

test("it is off with the reason, as Draft notes is", async () => {
  now = status({ models: status().models.map((model) => ({ ...model, state: "off" as const })) });
  await open(null);
  expect(button("Put it into words").disabled).toBe(true);
  expect(describedBy(button("Put it into words"))).toBe("Choose a model first.");
  choose("gemma");
  await next({ running: { message_id: "x", chat_id: "1", model: "qwen" } });
  expect(describedBy(button("Put it into words"))).toBe("Wait until the answer has ended.");
});

test("Stop stops it, and a stopped recap shows nothing", async () => {
  const answer = later<Recap>();
  vi.mocked(api.startRecap).mockReturnValue(answer.promise);
  await open();
  await press("Put it into words");
  await wait(1_000); // not the second click of a double click
  await press("Stop");
  expect(api.stopRecap).toHaveBeenCalledWith("p");
  answer.reject(new api.ApiError("stopped", "The recap was stopped.", 409));
  await wait();
  expect(screen.queryByRole("alert")).toBeNull();
  expect(part().queryByText(/is writing$/)).toBeNull();
  button("Put it into words");
});

test("an answer that crossed the stop is not shown", async () => {
  const answer = later<Recap>();
  vi.mocked(api.startRecap).mockReturnValue(answer.promise);
  await open();
  await press("Put it into words");
  await wait(1_000);
  await press("Stop");
  answer.resolve(recap);
  await wait();
  expect(screen.queryByText(recap.text)).toBeNull();
});

test("a double click does not stop what it has just started", async () => {
  vi.mocked(api.startRecap).mockReturnValue(later<Recap>().promise);
  await open();
  const control = button("Put it into words");
  await press(control);
  await press(control);
  expect(api.stopRecap).not.toHaveBeenCalled();
});

test("a refusal shows beside the button, and one that passes goes when it has", async () => {
  vi.mocked(api.startRecap).mockRejectedValueOnce(new api.ApiError("no_answer", "The model gave no answer.", 409))
    .mockRejectedValueOnce(new api.ApiError("busy", "Qwen3.5 9B is still writing notes.", 409));
  await open();
  await press("Put it into words");
  expect(part().getByRole("alert").textContent).toBe("The model gave no answer.");
  await next(); // it stays: it does not pass by itself
  part().getByRole("alert");
  now = { ...now, running: { message_id: "x", chat_id: "1", model: "qwen" } }; // in another window, which the page has not seen yet
  await press("Put it into words");
  expect(part().getByRole("alert").textContent).toBe("Qwen3.5 9B is still writing notes.");
  await next({ running: null });
  expect(part().queryByRole("alert")).toBeNull();
});

test.each(["resolve", "reject"] as const)("an answer that comes in another project does not show there (%s)", async (how) => {
  const answer = later<Recap>();
  vi.mocked(api.startRecap).mockReturnValue(answer.promise);
  vi.mocked(api.getCatchUp).mockImplementation(async () => held);
  await open();
  await press("Put it into words");
  await toProject("Shed");
  expect(part().queryByText(/is writing$/)).toBeNull();
  if (how === "resolve") answer.resolve(recap);
  else answer.reject(new api.ApiError("no_answer", "The model gave no answer.", 409));
  await wait();
  expect(screen.queryByText(recap.text)).toBeNull();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("coming back while it is still written, it can be stopped", async () => {
  now = status({ working: { kind: "recap", project_id: "p", chat_id: null, model: "gemma" } });
  await open(null);
  part().getByText("Gemma 4 E4B is writing");
  await press("Stop");
  expect(api.stopRecap).toHaveBeenCalledWith("p");
  await next({ working: null });
  button("Put it into words");
});

test("the status that still shows the job just after its answer does not bring Stop back", async () => {
  const answer = later<Recap>();
  takes(answer.promise);
  await open();
  await press("Put it into words");
  await wait(1_000);
  vi.mocked(api.getStatus).mockReturnValue(new Promise(() => {})); // the next status is slow
  answer.resolve(recap);
  await wait();
  expect(screen.queryByRole("button", { name: "Stop" })).toBeNull();
});

test("the view of a start screen is not pulled to its end", async () => {
  let resized = () => {};
  vi.stubGlobal("ResizeObserver", class {
    constructor(callback: () => void) { resized = callback; }
    observe() {}
    disconnect() {}
  });
  await open(null);
  const log = document.querySelector<HTMLElement>(".log")!;
  log.style.overflowY = "auto";
  Object.defineProperties(log, { scrollHeight: { value: 5_000 }, clientHeight: { value: 500 }, scrollTop: { value: 0, writable: true } });
  act(() => resized());
  expect(log.scrollTop).toBe(0);
  vi.unstubAllGlobals();
});

// -- a newer question than what changed was asked for

const LATER = new Date(2027, 0, 1, 12, 0).toISOString();
const asked = () => vi.mocked(api.getChanges).mock.calls.length;

test("a newer question makes what changed be asked for once more, and not again", async () => {
  await open(null);
  held = catchUp({ since: LATER }); // asked from the phone
  changed = { since: LATER, places: [placeChanges("r", "app", { files: ["a.py"] })] };
  await next();
  part().getByText("1 file");
  expect(asked()).toBe(2);
  await next();
  expect(asked()).toBe(2);
});

test("what changed is asked for once more when the newest chat is deleted, and Since goes back", async () => {
  const old = held;
  held = catchUp({ since: LATER });
  changed = { since: LATER, places: [] };
  await open(null);
  held = old;
  changed = { since: old.since, places: [placeChanges("r", "app", { files: ["a.py"] })] };
  await next();
  part().getByText("1 file");
  expect(asked()).toBe(2);
  await next();
  expect(asked()).toBe(2);
});

test("an answer that stays newer is taken, and not asked for again and again", async () => {
  const old = held;
  held = catchUp({ since: LATER });
  changed = { since: LATER, places: [] };
  await open(null);
  held = old;
  await next();
  await next();
  expect(asked()).toBe(2);
});

test("a recap goes when another question is the last one", async () => {
  vi.mocked(api.startRecap).mockResolvedValue(recap);
  await open();
  await press("Put it into words");
  await next();
  part().getByText(recap.text);
  held = catchUp({ chat: { ...held.chat!, message_id: "q9" } });
  await next();
  expect(part().queryByText(recap.text)).toBeNull();
  await press("Put it into words");
  part().getByText(recap.text);
});

test("nor does one show that was asked for about the question before", async () => {
  const answer = later<Recap>();
  takes(answer.promise);
  await open();
  await press("Put it into words");
  held = catchUp({ chat: { ...held.chat!, message_id: "q9" } });
  await next();
  button("Stop");
  answer.resolve(recap);
  await wait();
  await next({ working: null });
  button("Put it into words");
  expect(part().queryByText(recap.text)).toBeNull();
});

test("an answer that stays older is taken, and not asked for again and again", async () => {
  await open(null);
  held = catchUp({ since: LATER });
  await next();
  await next();
  expect(asked()).toBe(2);
  part().getByText("No changes in the files.");
});

test("a slow answer from before a newer question is followed by one more, never two at once", async () => {
  const first = later<Changes>();
  vi.mocked(api.getChanges).mockReturnValueOnce(first.promise);
  const old = held.since;
  await open(null);
  held = catchUp({ since: LATER });
  changed = { since: LATER, places: [placeChanges("r", "app", { files: ["a.py"] })] };
  await next();
  await next();
  expect(asked()).toBe(1);
  first.resolve({ since: old, places: [] });
  await wait();
  expect(asked()).toBe(2);
  part().getByText("1 file");
});

// -- a recap whose request never settles

const working = { kind: "recap", project_id: "p", chat_id: null, model: "gemma" } as const;
/** As the app does: it has the job from the moment it takes the request, and no longer after a stop. */
function takes(...answers: Promise<Recap>[]) {
  let at = 0;
  vi.mocked(api.startRecap).mockImplementation(() => {
    now = { ...now, working };
    return answers[Math.min(at++, answers.length - 1)];
  });
  vi.mocked(api.stopRecap).mockImplementation(async () => { now = { ...now, working: null }; return null; });
}

test("Stop ends the wait at once, and the old answer is ignored when it comes after all", async () => {
  const first = later<Recap>();
  takes(first.promise, later<Recap>().promise);
  await open();
  await press("Put it into words");
  await wait(1_000);
  await press("Stop");
  button("Put it into words");
  expect(part().queryByText(/is writing$/)).toBeNull();
  await wait(1_000);
  await press("Put it into words");
  first.resolve(recap);
  await wait();
  expect(screen.queryByText(recap.text)).toBeNull();
  button("Stop"); // still the second one
});

test("a job that is gone from the status ends the wait when no answer follows", async () => {
  takes(later<Recap>().promise);
  await open();
  await press("Put it into words");
  await wait(30_000);
  button("Stop"); // for as long as the job runs
  now = { ...now, revision: now.revision + 1, working: null };
  await wait(1_000);
  button("Stop"); // the answer gets a moment
  await wait(10_000);
  button("Put it into words");
  expect(part().getByRole("alert").textContent).toBe("No answer came back. Try again.");
});

test.each(["an answer", "Stop"])("a press right after %s starts nothing", async (end) => {
  const answer = later<Recap>();
  takes(answer.promise);
  await open();
  await press("Put it into words");
  await wait(1_000);
  if (end === "Stop") await press("Stop");
  else { now = { ...now, working: null }; answer.resolve(recap); await wait(); }
  await press("Put it into words");
  expect(api.startRecap).toHaveBeenCalledTimes(1);
  await wait(500);
  await press("Put it into words");
  expect(api.startRecap).toHaveBeenCalledTimes(2);
});

// -- what is said about the wait

test("after 20 seconds it says that a first reading can take minutes", async () => {
  vi.mocked(api.getChanges).mockReturnValue(later<Changes>().promise);
  await open(null);
  await wait(19_000);
  expect(part().queryByText("The first reading of a folder can take minutes.")).toBeNull();
  await wait(1_000);
  part().getByText("The first reading of a folder can take minutes.");
});

const said = () => within(part().getByRole("group", { name: "What changed" })).getByRole("status");

test("one status says how many places changed, from the start", async () => {
  const answer = later<Changes>();
  vi.mocked(api.getChanges).mockReturnValue(answer.promise);
  await open(null);
  const status = said();
  expect(status.textContent).toBe("Looking for changes");
  answer.resolve({ since: held.since, places: [placeChanges("r", "app", { files: ["a.py"] }),
    placeChanges("f", "notes", { files: ["b.md"] }), placeChanges("q", "quiet")] });
  await wait();
  expect(said()).toBe(status);
  expect(status.textContent).toBe("2 places changed.");
});

test.each([
  [[], "No changes in the files."],
  [[placeChanges("r", "app", { problem: "was not found" })], "1 place could not be read."],
])("it also says %#", async (places, text) => {
  changed = { since: held.since, places };
  await open(null);
  expect(said().textContent).toBe(text);
});

test("the keyboard goes to the named part when Look again is pressed", async () => {
  vi.mocked(api.getChanges).mockRejectedValueOnce(new api.ApiError("failed", "No.", 500));
  await open(null);
  await press("Look again");
  expect(document.activeElement).toBe(part().getByRole("group", { name: "What changed" }));
});

test("a problem of one project is not another's", async () => {
  vi.mocked(api.getCatchUp).mockImplementation((id) => (id === "p"
    ? Promise.reject(new api.ApiError("failed", "No.", 500)) : new Promise(() => {})));
  const { result, rerender } = renderHook((id) => useCatchUp(id, 1), { initialProps: "p" });
  await wait();
  expect(result.current.problem).toBe("No.");
  rerender("o");
  expect(result.current.problem).toBeNull();
});
