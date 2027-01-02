/* Projects inside the whole page, against a stand-in for the API. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { catchUp, chat, fakeDialogs, index, message, notePage, openChat, openProject, project, question, status } from "./fixtures";
import * as where from "./outside";
import type { Chat, OpenProject, Project, Status } from "./types";

vi.mock("./outside", async (original) => ({ ...await original<typeof where>(), isOutside: vi.fn(() => false) }));
vi.mock("./PairGate", () => ({ PairGate: ({ children }: { children: unknown }) => children }));
vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, getStatus: vi.fn(), listChats: vi.fn(), createChat: vi.fn(), getChat: vi.fn(), updateChat: vi.fn(),
    sendMessage: vi.fn(), followMessage: vi.fn(() => new Promise(() => {})), listProjects: vi.fn(), getProject: vi.fn(),
    createProject: vi.fn(), changeProject: vi.fn(), deleteProject: vi.fn(), deleteEmptyChat: vi.fn(), pickFolder: vi.fn(), refreshProject: vi.fn(), getNotes: vi.fn(), getCatchUp: vi.fn(), getDraft: vi.fn() };
});

let now: Status;
let chats: Chat[];
let projects: Project[];
let opened: OpenProject;
const gone = () => new api.ApiError("not_found", "That is not here any more.", 404);

beforeEach(() => {
  vi.useFakeTimers();
  fakeDialogs();
  history.replaceState(null, "", "/");
  now = status();
  chats = [chat("1", "First"), chat("2", "Second", { project_id: "p" })];
  projects = [project("p", "Garden"), project("q", "House")];
  opened = openProject("p", "Garden");
  vi.mocked(where.isOutside).mockReturnValue(false);
  vi.mocked(api.getStatus).mockImplementation(async () => ({ ...now }));
  vi.mocked(api.listChats).mockImplementation(async () => chats);
  vi.mocked(api.listProjects).mockImplementation(async () => projects);
  vi.mocked(api.getProject).mockImplementation(async () => opened);
  vi.mocked(api.getChat).mockImplementation(async (id) =>
    ({ ...openChat([]), id, project_id: chats.find((one) => one.id === id)?.project_id ?? null }));
  vi.mocked(api.createChat).mockImplementation(async (projectId = null) => ({ ...openChat([]), id: "3", project_id: projectId }));
  vi.mocked(api.sendMessage).mockImplementation(async (_id, ask) =>
    ({ user: question("q1", null, ask.text), reply: message("a1", "q1", { state: "waiting", content: "" }) }));
  vi.mocked(api.updateChat).mockResolvedValue(openChat([]));
  vi.mocked(api.deleteProject).mockResolvedValue(null);
  vi.mocked(api.getNotes).mockImplementation(async () => notePage());
  vi.mocked(api.getCatchUp).mockResolvedValue(catchUp({ since: null, chat: null }));
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.restoreAllMocks();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const open = async (at = "") => { if (at) location.hash = at; render(<App />); await wait(); };
const nav = (name: string) => within(screen.getByRole("navigation", { name }));
const button = (name: string) => screen.getByRole<HTMLButtonElement>("button", { name });
const press = async (name: string, inside: { getByRole: typeof screen.getByRole } = screen) => {
  fireEvent.click(inside.getByRole("button", { name }));
  await wait();
};
const main = () => within(screen.getByRole("main"));
const title = () => screen.getByRole("heading", { level: 1 }).textContent;
const box = () => screen.getByRole<HTMLTextAreaElement>("textbox", { name: /^Ask / });
const write = (value: string) => fireEvent.change(box(), { target: { value } });
const asked = () => vi.mocked(api.getProject).mock.calls.length;

// -- the list

test("Projects stands above Chats with a + like the one there, and shows each project's chats under it", async () => {
  await open();
  const [one, other] = [screen.getByRole("navigation", { name: "Projects" }), screen.getByRole("navigation", { name: "Chats" })];
  expect(one.compareDocumentPosition(other) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  const plus = button("New project");
  expect([plus.title, plus.className]).toEqual(["New project", button("New chat").className]);
  expect(plus.previousElementSibling).toBe(screen.getByRole("heading", { name: "Projects" }));
  within(screen.getByRole("list", { name: "Chats in Garden" })).getByRole("button", { name: "Second" });
  expect(screen.queryByRole("list", { name: "Chats in House" })).toBeNull();
  expect(nav("Chats").queryByRole("button", { name: "Second" })).toBeNull();
  nav("Chats").getByRole("button", { name: "First" });
});

test("no projects yet is said, but not before the list has arrived", async () => {
  projects = [];
  vi.mocked(api.listProjects).mockReturnValueOnce(new Promise(() => {}));
  await open();
  expect(screen.queryByText("No projects yet.")).toBeNull();
  now = status({ revision: 2 });
  await wait(10_000);
  screen.getByText("No projects yet.");
});

test("a project that another window made comes with the next status", async () => {
  await open();
  projects = [...projects, project("r", "Boat")];
  now = status({ revision: 2 });
  await wait(10_000);
  nav("Projects").getByRole("button", { name: "Boat" });
});

// -- the start screen

test("a project's row opens its start screen", async () => {
  opened = openProject("p", "Garden", { index: index({
    skipped: [{ place_id: "f", place: "notes", path: "big.md", why: "is larger than 1 MB" },
      { place_id: "r", place: "app 2", path: "", why: "may hold a password or key", count: 3 },
      { place_id: "r", place: "app 2", path: "", why: "more than 5,000 files" }] }) });
  await open();
  await press("Garden");
  expect(location.hash).toBe("#/project/p");
  expect(title()).toBe("Garden");
  expect(button("Garden").getAttribute("aria-current")).toBe("page");
  expect(document.activeElement).toBe(screen.getByRole("main"));
  for (const text of ["What grows where", "notes", "Folder", "C:\\Users\\van\\notes", "app 2", "Repo", "D:\\code\\app",
    "Also data files", "412 files read.", "notes/big.md is larger than 1 MB", "app 2: 3 names that may hold a password or key",
    "app 2: more than 5,000 files"]) main().getByText(text);
  expect(main().getByText("What was skipped and why").tagName).toBe("SUMMARY");
});

test("a place that could not be read says so there, and an index that failed too", async () => {
  opened = openProject("p", "Garden", { index: index({ state: "problem", problems: [{ place: "app 2", why: "was not found" }] }) });
  await open("#/project/p");
  const place = main().getByText("app 2 was not found.").closest("li")!;
  within(place).getByText("D:\\code\\app");
  main().getByText("412 files read.");
  cleanup();
  opened = openProject("p", "Garden", { index: index({ state: "problem", files: 0 }) });
  await open("#/project/p");
  main().getByText("The files of this project could not be read.");
  expect(main().queryByText(/files read/)).toBeNull();
});

test("the notes stand above the folders and repos", async () => {
  await open("#/project/p");
  const notes = main().getByRole("region", { name: "Notes" });
  const places = main().getByRole("list", { name: "Folders and repos" });
  expect(notes.compareDocumentPosition(places) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(api.getNotes).toHaveBeenCalledWith("p", expect.anything());
});

test("a refresh of the page comes back to the project", async () => {
  await open("#/project/p");
  expect(title()).toBe("Garden");
  screen.getByText("412 files read.");
});

test("while the files are read it shows how far that is and goes on by itself, then stops asking", async () => {
  opened = openProject("p", "Garden", { index: index({ state: "reading", done: 120, of: 400, files: 0 }) });
  await open("#/project/p");
  main().getByText("Reading the files");
  main().getByText("120 of 400 read");
  expect(screen.getByRole("progressbar", { name: "Reading the files" }).getAttribute("aria-valuenow")).toBe("30");
  expect(asked()).toBe(1);
  opened = openProject("p", "Garden", { index: index({ state: "reading", done: 300, of: 400, files: 0 }) });
  await wait(1_900);
  expect(asked()).toBe(1);
  await wait(100);
  main().getByText("300 of 400 read");
  opened = openProject("p", "Garden");
  await wait(2_000);
  main().getByText("412 files read.");
  const before = asked();
  await wait(60_000);
  expect(asked()).toBe(before);
});

test("it does not ask while the page is hidden, nor for a project that is not open any more", async () => {
  opened = openProject("p", "Garden", { index: index({ state: "reading", done: 0, of: 0, files: 0 }) });
  await open("#/project/p");
  const seen = vi.spyOn(document, "visibilityState", "get").mockReturnValue("hidden");
  fireEvent(document, new Event("visibilitychange"));
  let before = asked();
  await wait(9_000);
  now = status({ revision: 2 }); // a change elsewhere is no reason either
  await wait(20_000);
  expect(asked()).toBe(before);
  seen.mockReturnValue("visible");
  fireEvent(document, new Event("visibilitychange"));
  await wait();
  expect(asked()).toBe(before + 1);
  await press("First");
  before = asked();
  await wait(60_000);
  expect(asked()).toBe(before);
});

test("a project that could not be opened says so and is asked for again", async () => {
  vi.mocked(api.getProject).mockRejectedValueOnce(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  await open("#/project/p");
  main().getByText("Something went wrong in the app. Try again.");
  await wait(10_000);
  main().getByText("412 files read.");
  expect(main().queryByRole("alert")).toBeNull();
});

test("a failure after the project was shown is said beside what is known", async () => {
  opened = openProject("p", "Garden", { index: index({ state: "reading", done: 120, of: 400, files: 0 }) });
  await open("#/project/p");
  vi.mocked(api.getProject).mockRejectedValueOnce(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  await wait(2_000);
  expect(main().getByRole("alert").textContent).toBe("Something went wrong in the app. Try again.");
  main().getByText("120 of 400 read");
  await wait(10_000);
  expect(main().queryByRole("alert")).toBeNull();
});

test("the files can be read again, but not while they are being read", async () => {
  await open("#/project/p");
  let done = () => {};
  vi.mocked(api.refreshProject).mockReturnValueOnce(new Promise((resolve) => { done = () => resolve(null); }));
  button("Read the files again").focus();
  await press("Read the files again");
  await press("Read the files again");
  expect(vi.mocked(api.refreshProject).mock.calls).toEqual([["p"]]);
  opened = openProject("p", "Garden", { index: index({ state: "reading", done: 10, of: 400 }) });
  await act(async () => done());
  await wait();
  main().getByText("10 of 400 read");
  expect(screen.queryByRole("button", { name: "Read the files again" })).toBeNull();
  expect(main().getByText("Reading the files").closest("[tabindex]")).toBe(document.activeElement);
  opened = openProject("p", "Garden");
  await wait(2_000);
  vi.mocked(api.refreshProject).mockRejectedValueOnce(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  await press("Read the files again");
  main().getByText("Something went wrong in the app. Try again.");
});

test("a project deleted in another window leads to the empty start, with what was typed", async () => {
  await open("#/project/p");
  write("Half a thought");
  vi.mocked(api.getProject).mockRejectedValue(gone());
  now = status({ revision: 2 });
  await wait(10_000);
  screen.getByText("This project was deleted in another window.");
  expect([location.hash, title(), box().value]).toEqual(["", "Ask something, or pick a chat.", "Half a thought"]);
});

test("each start screen keeps its own text", async () => {
  await open();
  write("Outside");
  await press("Garden");
  expect(box().value).toBe("");
  write("Inside");
  await press("New chat");
  expect([title(), box().value]).toEqual(["Ask something, or pick a chat.", "Outside"]);
  await press("Garden");
  expect(box().value).toBe("Inside");
});

// -- chats in a project

test("a question on the start screen makes the chat in that project, whose title line names it", async () => {
  await open("#/project/p");
  write("Why?");
  chats = [...chats, chat("3", "Why?", { project_id: "p" })];
  await press("Send");
  expect(vi.mocked(api.createChat).mock.calls).toEqual([["p"]]);
  expect(location.hash).toBe("#/chat/3");
  expect(title()).toBe("Why?");
  screen.getByText("In Garden");
  within(screen.getByRole("list", { name: "Chats in Garden" })).getByRole("button", { name: "Why?" });
});

test("a question on the empty start makes a chat without a project", async () => {
  await open();
  write("Why?");
  await press("Send");
  expect(vi.mocked(api.createChat).mock.calls).toEqual([[null]]);
  expect(screen.queryByText(/^In /)).toBeNull();
});

test("a chat that was still being made does not open over another project", async () => {
  await open("#/project/p");
  write("Why?");
  let made = () => {};
  vi.mocked(api.createChat).mockReturnValueOnce(new Promise((resolve) => {
    made = () => resolve({ ...openChat([]), id: "3", project_id: "p" });
  }));
  await press("Send");
  await press("House");
  await act(async () => made());
  await wait();
  expect(location.hash).toBe("#/project/q");
});

test("a chat is moved from its options, and the keyboard goes with it", async () => {
  await open("#/chat/1");
  await press("Options for First");
  await press("Move to project");
  chats = [chat("1", "First", { project_id: "q" }), chats[1]];
  now = status({ revision: 2 });
  await press("House", within(screen.getByRole("group", { name: "Move First to" })));
  expect(vi.mocked(api.updateChat).mock.calls).toEqual([["1", { project_id: "q" }]]);
  within(screen.getByRole("list", { name: "Chats in House" })).getByRole("button", { name: "First" });
  expect(document.activeElement).toBe(button("Options for First"));
  screen.getByText("In House");
  await press("Options for First");
  await press("Move to project");
  chats = [chat("1", "First"), chats[1]];
  await press("No project");
  expect(vi.mocked(api.updateChat).mock.lastCall).toEqual(["1", { project_id: null }]);
  nav("Chats").getByRole("button", { name: "First" });
});

test("a move that is refused says why and leaves the chat where it is", async () => {
  await open();
  now = status({ running: { message_id: "m", chat_id: "1", model: "qwen" } });
  vi.mocked(api.updateChat).mockRejectedValue(new api.ApiError("busy", "This chat is still answering. Wait for it, or stop it.", 409));
  await press("Options for First");
  await press("Move to project");
  await press("House", within(screen.getByRole("group", { name: "Move First to" })));
  screen.getByText("This chat is still answering. Wait for it, or stop it.");
  nav("Chats").getByRole("button", { name: "First" });
});

// -- making, editing and deleting, on the desktop

test("+ opens the dialog, and the new project's start screen comes after it", async () => {
  await open();
  button("New project").focus();
  await press("New project");
  const dialog = within(screen.getByRole("dialog", { name: "New project" }));
  fireEvent.change(dialog.getByRole("textbox", { name: "Name" }), { target: { value: "Boat" } });
  fireEvent.change(dialog.getByRole("textbox", { name: "Folder (optional)" }), { target: { value: "C:\\boat" } });
  opened = openProject("b", "Boat", { index: index({ state: "reading", files: 0 }) });
  projects = [project("b", "Boat"), ...projects];
  vi.mocked(api.createProject).mockResolvedValue(opened);
  await press("Save");
  expect(vi.mocked(api.createProject).mock.calls).toEqual([
    [{ name: "Boat", topic: "", instructions: "", places: [{ kind: "folder", path: "C:\\boat", data_files: false }] }]]);
  expect(screen.queryByRole("dialog")).toBeNull();
  expect([location.hash, title()]).toEqual(["#/project/b", "Boat"]);
  main().getByText("Reading the files");
  expect(document.activeElement).toBe(box());
});

test("Edit changes the project and gives the keyboard back to its options", async () => {
  await open("#/project/p");
  await press("Options for project Garden");
  await press("Edit");
  const dialog = within(screen.getByRole("dialog", { name: "Edit Garden" }));
  fireEvent.change(dialog.getByRole("textbox", { name: "Name" }), { target: { value: "Yard" } });
  projects = [project("p", "Yard"), projects[1]];
  opened = openProject("p", "Yard", { topic: "New topic" });
  now = status({ revision: 2 });
  vi.mocked(api.changeProject).mockResolvedValue(opened);
  await press("Save");
  expect(vi.mocked(api.changeProject).mock.calls[0]).toMatchObject(["p", { name: "Yard" }]);
  expect(title()).toBe("Yard");
  main().getByText("New topic");
  expect(document.activeElement).toBe(button("Options for project Yard"));
});

test("a refusal that comes after the dialog was closed is said in the header", async () => {
  await open();
  await press("Options for project Garden");
  await press("Edit");
  let fail = (_: Error) => {};
  vi.mocked(api.changeProject).mockReturnValue(new Promise((_, reject) => { fail = reject; }));
  await press("Save");
  await press("Close");
  await act(async () => fail(new api.ApiError("not_repo", "This is not the top folder of a git repo.", 422, 1)));
  expect(within(screen.getByRole("banner")).getByRole("alert").textContent).toBe("This is not the top folder of a git repo.");
});

test("deleting asks first, keeps the chats, and leaves the start screen", async () => {
  await open("#/project/p");
  write("Half a thought");
  await press("Options for project Garden");
  await press("Delete");
  screen.getByText("Delete this project? Its chats and your files stay.");
  await press("Cancel");
  expect(api.deleteProject).not.toHaveBeenCalled();
  expect(document.activeElement).toBe(button("Options for project Garden"));
  await press("Options for project Garden");
  await press("Delete");
  projects = [projects[1]];
  chats = [chats[0], chat("2", "Second")];
  now = status({ revision: 2 });
  vi.mocked(api.deleteProject).mockResolvedValue({ message: "The old text will be cleared later." });
  await press("Delete");
  expect(vi.mocked(api.deleteProject).mock.calls).toEqual([["p"]]);
  nav("Chats").getByRole("button", { name: "Second" });
  expect([location.hash, title(), box().value]).toEqual(["", "Ask something, or pick a chat.", "Half a thought"]);
  screen.getByText("The old text will be cleared later.");
  expect(document.activeElement).toBe(button("New project"));
});

test("a project deleted here is not called deleted in another window, also when that news is first", async () => {
  await open("#/project/p");
  let deleted = (_: null) => {};
  vi.mocked(api.deleteProject).mockReturnValue(new Promise((resolve) => { deleted = resolve; }));
  await press("Options for project Garden");
  await press("Delete");
  await press("Delete");
  vi.mocked(api.getProject).mockRejectedValue(gone());
  now = status({ revision: 2 });
  await wait(10_000);
  await act(async () => deleted(null));
  await wait();
  expect(title()).toBe("Ask something, or pick a chat.");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("the open chat of a deleted project stays open and names it no more", async () => {
  await open("#/chat/2");
  screen.getByText("In Garden");
  await press("Options for project Garden");
  await press("Delete");
  projects = [projects[1]];
  chats = [chats[0], chat("2", "Second")];
  now = status({ revision: 2 });
  await press("Delete");
  expect([location.hash, title()]).toEqual(["#/chat/2", "Second"]);
  expect(screen.queryByText("In Garden")).toBeNull();
});

// -- phone and laptop

test("outside there is no +, Edit, Delete or path, but the projects, their start screens and Move to project", async () => {
  vi.mocked(where.isOutside).mockReturnValue(true);
  const { instructions: _, places, ...rest } = openProject("p", "Garden");
  opened = { ...rest, places: places.map(({ path: _, ...place }) => place) };
  await open();
  await press("Garden");
  main().getByText("notes");
  main().getByText("412 files read.");
  expect(document.body.textContent).not.toMatch(/[A-Z]:\\/);
  for (const name of [/New project/, /Read the files again/, /^Edit/, /^Delete/, /Options for project/]) expect(screen.queryByRole("button", { name })).toBeNull();
  write("Why?");
  await press("Send");
  expect(api.createChat).toHaveBeenCalledWith("p");
  await press("Options for First");
  await press("Move to project");
  await press("House", within(screen.getByRole("group", { name: "Move First to" })));
  expect(api.updateChat).toHaveBeenCalledWith("1", { project_id: "q" });
});
