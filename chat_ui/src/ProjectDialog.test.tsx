import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { fakeDialogs, openProject } from "./fixtures";
import { ProjectDialog } from "./ProjectDialog";
import type { Privacy } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, getProject: vi.fn(), pickFolder: vi.fn() };
});

const onSave = vi.fn<(body: api.ProjectBody & { privacy?: Privacy }) => Promise<api.ApiError | null>>();
const onClosed = vi.fn();

beforeEach(() => {
  fakeDialogs();
  onSave.mockResolvedValue(null);
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden"));
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.resetAllMocks();
});

const settle = () => act(async () => {});
async function open(id: string | null = null) {
  render(<ProjectDialog id={id} onSave={onSave} onClosed={onClosed} />);
  await settle();
}
const field = (name: string) => screen.getByRole<HTMLInputElement>("textbox", { name });
const type = (name: string, value: string) => fireEvent.change(field(name), { target: { value } });
const group = (name: string) => within(screen.getByRole("group", { name }));
const press = async (name: string, inside: { getByRole: typeof screen.getByRole } = screen) => {
  fireEvent.click(inside.getByRole("button", { name }));
  await settle();
};
const refusal = (code: string, message: string, place: number | null = null) => new api.ApiError(code, message, 422, place);
const sent = () => onSave.mock.calls.at(-1)![0];

test("a new project has a name, a topic, a folder and any number of repos", async () => {
  await open();
  screen.getByRole("dialog", { name: "New project" });
  expect(document.activeElement).toBe(field("Name"));
  expect(screen.queryByRole("group", { name: "Repo 1" })).toBeNull();
  type("Name", " Garden ");
  type("Topic (optional)", "What grows where");
  type("Folder (optional)", "C:\\notes");
  await press("Add a repo");
  expect(document.activeElement).toBe(field("Repo 1"));
  type("Repo 1", "D:\\code\\app");
  fireEvent.click(group("Repo 1").getByRole("checkbox", { name: "Also read data files (CSV, JSON)" }));
  await press("Add a repo");
  type("Repo 2", " D:\\code\\site ");
  await press("Add a repo"); // left empty, so there is none
  type("Instructions (optional)", "Answer in English.");
  await press("Save");
  expect(sent()).toEqual({ name: "Garden", topic: "What grows where", instructions: "Answer in English.", places: [
    { kind: "folder", path: "C:\\notes", data_files: false },
    { kind: "repo", path: "D:\\code\\app", data_files: true },
    { kind: "repo", path: "D:\\code\\site", data_files: false }] });
  expect(onClosed).toHaveBeenCalledTimes(1);
});

test("the folder is optional, and a repo can be taken away again", async () => {
  await open();
  type("Name", "Garden");
  await press("Add a repo");
  type("Repo 1", "D:\\one");
  await press("Add a repo");
  type("Repo 2", "D:\\two");
  await press("Remove repo 1");
  expect(field("Repo 1").value).toBe("D:\\two");
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Add a repo" }));
  await press("Save");
  expect(sent().places).toEqual([{ kind: "repo", path: "D:\\two", data_files: false }]);
});

test("a name and one place are needed", async () => {
  await open();
  type("Folder (optional)", "C:\\notes");
  await press("Save");
  expect(onSave).not.toHaveBeenCalled();
  type("Name", "Garden");
  type("Folder (optional)", "  ");
  await press("Save");
  expect(screen.getByRole("alert").textContent).toBe("Choose a folder or add a repo.");
  expect(onSave).not.toHaveBeenCalled();
  type("Folder (optional)", "C:\\notes");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("there is room for 20 places", async () => {
  await open();
  for (let at = 0; at < 19; at++) await press("Add a repo");
  expect(screen.queryByRole("button", { name: "Add a repo" })).toBeNull();
  await press("Remove repo 19");
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Add a repo" }));
});

test("an unchanged place is sent as it came, and a changed one as a new one", async () => {
  await open("p");
  screen.getByRole("dialog", { name: "Edit Garden" });
  expect([field("Name").value, field("Topic (optional)").value, field("Folder (optional)").value, field("Repo 1").value,
    field("Instructions (optional)").value])
    .toEqual(["Garden", "What grows where", "C:\\Users\\van\\notes", "D:\\code\\app", "Answer in English."]);
  type("Name", "Garden 2");
  onSave.mockResolvedValue(refusal("failed", "Try again.")); // so the dialog stays
  await press("Save");
  expect(sent()).toMatchObject({ name: "Garden 2", places: [
    { id: "f", kind: "folder", name: "notes", path: "C:\\Users\\van\\notes", data_files: false },
    { id: "r", kind: "repo", name: "app 2", path: "D:\\code\\app", data_files: true }] });
  fireEvent.click(group("Repo 1").getByRole("checkbox"));
  type("Folder (optional)", "C:\\other");
  await press("Save");
  expect(sent().places).toEqual([{ kind: "folder", path: "C:\\other", data_files: false },
    { id: "r", kind: "repo", name: "app 2", path: "D:\\code\\app", data_files: false }]);
  type("Folder (optional)", "C:\\Users\\van\\notes"); // typed back
  await press("Save");
  expect(sent().places[0]).toMatchObject({ id: "f", name: "notes" });
});

test("a project without a folder can get one", async () => {
  const { places } = openProject("p", "Garden");
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden", { places: [places[1]] }));
  await open("p");
  expect(field("Folder (optional)").value).toBe("");
  type("Folder (optional)", "C:\\notes");
  await press("Save");
  expect(sent().places.map(({ kind }) => kind)).toEqual(["folder", "repo"]);
});

test("a refused place says so at that place, counted from 0 in the list that was sent", async () => {
  await open();
  type("Name", "Garden");
  await press("Add a repo"); // stays empty, so the next one is the first that is sent
  await press("Add a repo");
  type("Repo 2", "D:\\code");
  onSave.mockResolvedValue(refusal("not_repo", "This is not the top folder of a git repo.", 0));
  await press("Save");
  expect(group("Repo 2").getByRole("alert").textContent).toBe("This is not the top folder of a git repo.");
  expect(screen.getAllByRole("alert")).toHaveLength(1);
  expect(document.activeElement).toBe(field("Repo 2"));
  expect(field("Repo 2").getAttribute("aria-invalid")).toBe("true");
  expect(document.getElementById(field("Repo 2").getAttribute("aria-describedby")!)!.textContent)
    .toBe("This is not the top folder of a git repo.");
  expect(onClosed).not.toHaveBeenCalled();
  type("Repo 2", "D:\\code\\app");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("any other refusal is said beside Save", async () => {
  await open();
  type("Name", "Garden");
  type("Folder (optional)", "C:\\notes");
  onSave.mockResolvedValue(refusal("failed", "Something went wrong in the app. Try again."));
  await press("Save");
  expect(screen.getByRole("alert").textContent).toBe("Something went wrong in the app. Try again.");
  expect(screen.queryByRole("button", { name: "Load it again" })).toBeNull();
});

test("saving says that it is busy, and one press is one save", async () => {
  await open();
  type("Name", "Garden");
  type("Folder (optional)", "C:\\notes");
  let done = (_: null) => {};
  onSave.mockReturnValue(new Promise((resolve) => { done = resolve; }));
  await press("Save");
  await press("Save");
  expect(onSave).toHaveBeenCalledTimes(1);
  screen.getByText("Checking the folders. This can take a while.");
  expect(screen.getByRole("button", { name: "Save" }).getAttribute("aria-disabled")).toBe("true");
  await act(async () => done(null));
  expect(onClosed).toHaveBeenCalledTimes(1);
});

test("a project that was changed meanwhile can be loaded again, and only a press gives up what was typed", async () => {
  await open("p");
  type("Name", "Mine");
  onSave.mockResolvedValue(refusal("changed", "This project was changed meanwhile. Open it again."));
  await press("Save");
  expect(screen.getByRole("alert").textContent).toBe("This project was changed meanwhile. Open it again.");
  screen.getByText(/drops what you typed/);
  expect(field("Name").value).toBe("Mine");
  vi.mocked(api.getProject).mockRejectedValueOnce(refusal("offline", "The app is not running."));
  await press("Load it again");
  expect(field("Name").value).toBe("Mine");
  screen.getByText("The app is not running.");
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Theirs"));
  await press("Load it again");
  expect(field("Name").value).toBe("Theirs");
  expect(document.activeElement).toBe(field("Name"));
  expect(screen.queryByRole("alert")).toBeNull();
});

test("a project that could not be opened can be asked for again", async () => {
  vi.mocked(api.getProject).mockRejectedValueOnce(refusal("failed", "Something went wrong in the app. Try again."));
  await open("p");
  expect(screen.getByRole("alert").textContent).toBe("Something went wrong in the app. Try again.");
  expect(screen.queryByRole("textbox")).toBeNull();
  await press("Try again");
  expect(field("Name").value).toBe("Garden");
});

test("what is saved names the privacy that the page showed, and a new project none", async () => {
  await open("p");
  await press("Save");
  expect(sent().privacy).toBe("private");
  cleanup();
  await open();
  type("Name", "Garden");
  type("Folder (optional)", "C:\\notes");
  await press("Save");
  expect(sent()).not.toHaveProperty("privacy");
});

test("a project that became public meanwhile says so, keeps what was typed, and needs another press", async () => {
  let time = 10_000;
  vi.spyOn(performance, "now").mockImplementation(() => time);
  await open("p");
  type("Instructions (optional)", "My secret plan");
  expect(screen.queryByText(/^This project is public/)).toBeNull();
  onSave.mockResolvedValueOnce(refusal("changed", "This project was changed meanwhile. Open it again."));
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden", { privacy: "public" }));
  await press("Save");
  expect(field("Instructions (optional)").value).toBe("My secret plan");
  screen.getByText(/^This project is public. What you save here may leave/);
  expect(screen.getByRole("alert").textContent).toBe("This project was made public meanwhile. Nothing was saved. What you save now may leave this PC.");
  screen.getByText(/but the project stays public/);
  await press("Save"); // the second click of a double one
  expect(onSave).toHaveBeenCalledTimes(1);
  time += 1_000;
  await press("Save");
  expect(sent()).toMatchObject({ privacy: "public", instructions: "My secret plan" });
  expect(onClosed).toHaveBeenCalledTimes(1);
});

test("when the project cannot be read after that, saving again is refused again and not sent as something else", async () => {
  await open("p");
  onSave.mockResolvedValueOnce(refusal("changed", "This project was changed meanwhile. Open it again."));
  vi.mocked(api.getProject).mockRejectedValueOnce(refusal("offline", "The app is not running."));
  type("Name", "Mine");
  await press("Save");
  expect(field("Name").value).toBe("Mine");
  screen.getByText("The app could not read what was changed.");
  await press("Save");
  expect(sent()).toMatchObject({ name: "Mine", privacy: "private" });
});

test("what was changed meanwhile is named before it is overwritten", async () => {
  let time = 10_000;
  vi.spyOn(performance, "now").mockImplementation(() => time);
  await open("p");
  type("Name", "Mine");
  onSave.mockResolvedValueOnce(refusal("changed", "This project was changed meanwhile. Open it again."));
  const old = openProject("p", "Garden");
  const theirs = { ...old, name: "Theirs", topic: "", instructions: "Long. ".repeat(50), places: [old.places[1], { ...old.places[0], id: "n", path: "C:\\new" }] };
  vi.mocked(api.getProject).mockResolvedValue(theirs);
  await press("Save");
  const list = () => within(screen.getByRole("list", { name: "Changed meanwhile" })).getAllByRole("listitem").map(({ textContent }) => textContent);
  expect(list()).toEqual(["Name, now: Theirs", "Topic, now empty", "Instructions, too long to show here", "Folders and repos, now: D:\\code\\app with data files, C:\\new"]);
  expect(field("Name").value).toBe("Mine");
  screen.getByRole("button", { name: "Save", description: /Topic, now empty/ });
  await press("Save"); // the second click of a double one
  expect(onSave).toHaveBeenCalledTimes(1);
  time += 1_000;
  onSave.mockResolvedValueOnce(refusal("changed", "This project was changed meanwhile. Open it again."));
  vi.mocked(api.getProject).mockResolvedValue({ ...theirs, topic: "Beans" });
  await press("Save");
  expect(list()).toContain("Name, now: Theirs"); // still not what was loaded here
  expect(list()).toContain("Topic, now: Beans");
  await press("Load it again");
  expect(screen.queryByRole("list", { name: "Changed meanwhile" })).toBeNull();
  expect(field("Topic (optional)").value).toBe("Beans");
});

test("a change that is the same as what is typed here is not named, and nothing is when nothing differs", async () => {
  await open("p");
  type("Name", "Theirs");
  onSave.mockResolvedValueOnce(refusal("changed", "This project was changed meanwhile. Open it again."));
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Theirs"));
  await press("Save");
  expect(screen.queryByRole("list", { name: "Changed meanwhile" })).toBeNull();
});

const CHANGED = "This project was changed meanwhile. Open it again.";
const UNKNOWN = "This folder is no longer part of the project. Open the project again.";

test("a place that the other change took away can still be saved, as a new one", async () => {
  await open("p");
  type("Instructions (optional)", "Mine");
  onSave.mockResolvedValueOnce(refusal("changed", CHANGED));
  await press("Save");
  onSave.mockResolvedValueOnce(refusal("unknown_place", UNKNOWN, 1));
  await press("Save");
  expect(sent().places[1].id).toBe("r");
  expect(group("Repo 1").getByRole("alert").textContent).toBe(UNKNOWN);
  screen.getByRole("button", { name: "Load it again" });
  await press("Save");
  expect(sent()).toMatchObject({ instructions: "Mine", places: [{ id: "f" }, {}] });
  expect(sent().places[1]).toEqual({ kind: "repo", path: "D:\\code\\app", data_files: true });
  expect(onClosed).toHaveBeenCalledTimes(1);
});

test("an unknown place alone offers to load the project again too", async () => {
  await open("p");
  onSave.mockResolvedValueOnce(refusal("unknown_place", UNKNOWN, 0));
  await press("Save");
  expect(group("Folder").getByRole("alert").textContent).toBe(UNKNOWN);
  await press("Load it again");
  expect(screen.queryByRole("alert")).toBeNull();
  expect(screen.queryByRole("button", { name: "Load it again" })).toBeNull();
});

test("the offer to load it again stays through other refusals and a folder window that fails", async () => {
  await open("p");
  onSave.mockResolvedValueOnce(refusal("changed", CHANGED));
  await press("Save");
  onSave.mockResolvedValueOnce(refusal("not_repo", "This is not the top folder of a git repo.", 1));
  await press("Save");
  vi.mocked(api.pickFolder).mockRejectedValue(refusal("window_open", "The window for choosing a folder is already open."));
  await press("Choose folder", group("Folder"));
  expect(group("Folder").getByRole("alert").textContent).toBe("The window for choosing a folder is already open.");
  expect(group("Repo 1").getByRole("alert").textContent).toBe("This is not the top folder of a git repo.");
  screen.getByText(CHANGED);
  screen.getByRole("button", { name: "Load it again" });
});

test("a folder window that fails for a refused row says so there", async () => {
  await open("p");
  onSave.mockResolvedValueOnce(refusal("not_repo", "This is not the top folder of a git repo.", 1));
  await press("Save");
  vi.mocked(api.pickFolder).mockRejectedValue(refusal("window_open", "The window for choosing a folder is already open."));
  await press("Choose folder", group("Repo 1"));
  expect(group("Repo 1").getByRole("alert").textContent).toBe("The window for choosing a folder is already open.");
});

test("while it is loaded again that shows, and nothing can be typed or saved", async () => {
  await open("p");
  onSave.mockResolvedValueOnce(refusal("changed", CHANGED));
  await press("Save");
  let arrive = (_: ReturnType<typeof openProject>) => {};
  vi.mocked(api.getProject).mockReturnValueOnce(new Promise((resolve) => { arrive = resolve; }));
  await press("Load it again");
  await press("Load it again");
  expect(api.getProject).toHaveBeenCalledTimes(3); // the first was at the start, the second after the refusal
  screen.getByText("Opening the project.");
  expect(field("Name").closest("[inert]")).not.toBeNull();
  await press("Save");
  expect(onSave).toHaveBeenCalledTimes(1);
  await act(async () => arrive(openProject("p", "Theirs")));
  expect(field("Name").value).toBe("Theirs");
  expect(field("Name").closest("[inert]")).toBeNull();
  expect(screen.queryByText("Opening the project.")).toBeNull();
});

// -- the folder window

test("Save waits until the folder window is closed, and says so", async () => {
  await open("p");
  let answer = (_: { path: string | null }) => {};
  vi.mocked(api.pickFolder).mockReturnValue(new Promise((resolve) => { answer = resolve; }));
  await press("Choose folder", group("Repo 1"));
  screen.getByText("Close the folder window first.");
  expect(screen.getByRole("button", { name: "Save" }).getAttribute("aria-disabled")).toBe("true");
  await press("Save");
  expect(onSave).not.toHaveBeenCalled();
  await act(async () => answer({ path: "E:\\new" }));
  expect(screen.queryByText("Close the folder window first.")).toBeNull();
  await press("Save");
  expect(sent().places[1].path).toBe("E:\\new");
});

test("a folder window that fails for a row that was removed says nothing and hides nothing", async () => {
  await open();
  type("Name", "Garden");
  await press("Add a repo");
  let fail = (_: Error) => {};
  vi.mocked(api.pickFolder).mockReturnValue(new Promise((_, reject) => { fail = reject; }));
  await press("Choose folder", group("Repo 1"));
  await press("Remove repo 1");
  await act(async () => fail(refusal("closing", "The app is closing.")));
  expect(screen.queryByRole("alert")).toBeNull();
});

test("Choose folder fills the box, and closing the window without one changes nothing", async () => {
  await open("p");
  vi.mocked(api.pickFolder).mockResolvedValueOnce({ path: "E:\\new" });
  await press("Choose folder", group("Repo 1"));
  expect([field("Repo 1").value, field("Folder (optional)").value]).toEqual(["E:\\new", "C:\\Users\\van\\notes"]);
  vi.mocked(api.pickFolder).mockResolvedValueOnce({ path: null });
  await press("Choose folder", group("Repo 1"));
  expect(field("Repo 1").value).toBe("E:\\new");
});

test("while the folder window is open the dialog can be used, but no second one can be opened", async () => {
  await open();
  await press("Add a repo");
  let answer = (_: { path: string | null }) => {};
  vi.mocked(api.pickFolder).mockReturnValue(new Promise((resolve) => { answer = resolve; }));
  await press("Choose folder", group("Repo 1"));
  group("Repo 1").getByText("Choose it in the folder window. That may be behind this one.");
  await press("Choose folder", group("Repo 1"));
  await press("Choose folder", group("Folder"));
  expect(api.pickFolder).toHaveBeenCalledTimes(1);
  expect(group("Folder").getByRole("button", { name: "Choose folder" }).getAttribute("aria-disabled")).toBe("true");
  type("Name", "Garden");
  await press("Add a repo");
  await act(async () => answer({ path: "D:\\code\\app" }));
  expect([field("Name").value, field("Repo 1").value, field("Repo 2").value]).toEqual(["Garden", "D:\\code\\app", ""]);
  expect(screen.queryByText(/folder window/)).toBeNull();
  vi.mocked(api.pickFolder).mockResolvedValue({ path: "C:\\notes" });
  await press("Choose folder", group("Folder"));
  expect(field("Folder (optional)").value).toBe("C:\\notes");
});

test("a folder window that could not open says so at its place", async () => {
  await open();
  vi.mocked(api.pickFolder).mockRejectedValue(refusal("window_open", "The window for choosing a folder is already open."));
  await press("Choose folder", group("Folder"));
  expect(group("Folder").getByRole("alert").textContent).toBe("The window for choosing a folder is already open.");
});

// -- instructions

test("the instructions have a live count, in letters as the app counts them", async () => {
  await open();
  screen.getByText("0 of 4,000 characters");
  type("Instructions (optional)", "x".repeat(1_233) + "🌱");
  screen.getByText("1,234 of 4,000 characters");
});

test("instructions that are too long are kept but not sent", async () => {
  await open();
  type("Name", "Garden");
  type("Folder (optional)", "C:\\notes");
  type("Instructions (optional)", "x".repeat(4_001));
  screen.getByText("4,001 of 4,000 characters");
  expect(screen.getByRole("alert").textContent).toBe("Shorten the instructions to 4,000 characters.");
  await press("Save");
  expect(onSave).not.toHaveBeenCalled();
  expect(document.activeElement).toBe(field("Instructions (optional)"));
  type("Instructions (optional)", "x".repeat(4_000));
  await press("Save");
  expect(onSave).toHaveBeenCalledTimes(1);
});

test("more than 10 lines that start with a list mark get a hint", async () => {
  const hint = "Over 10 rules. Small models follow a few rules better.";
  await open();
  const marks = ["-", "*", "+", "•", "1.", "2)", "  -", "-", "-", "10."];
  type("Instructions (optional)", ["A line", ...marks.map((mark) => `${mark} rule`), "-not a rule", "2026 was good"].join("\n"));
  expect(screen.queryByText(hint)).toBeNull();
  type("Instructions (optional)", [...marks, "-"].map((mark) => `${mark} rule`).join("\n"));
  screen.getByText(hint);
});

test("a public project says that new words and repos may leave with the next question, a private one does not", async () => {
  await open("p");
  expect(screen.queryByText(/^This project is public/)).toBeNull();
  cleanup();
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden", { privacy: "public" }));
  await open("p");
  screen.getByRole("dialog", { name: "Edit Garden Public" });
  screen.getByText(/^This project is public\. What you save here may leave this PC with the next question/);
});
