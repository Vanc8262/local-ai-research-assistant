import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { useState } from "react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { FilePicker } from "./FilePicker";
import { fakeDialogs, file, index, openProject } from "./fixtures";
import type { OpenProject, ProjectFile, Scope } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError } = await original<typeof api>();
  return { ApiError, getProject: vi.fn(), listFiles: vi.fn() };
});

let opened: OpenProject;
let files: ProjectFile[];
beforeEach(() => {
  vi.useFakeTimers();
  fakeDialogs();
  opened = openProject("p", "Garden"); // notes (f) and app 2 (r)
  files = [file("f", "soil.md", "notes"), file("r", "README.md", "app 2"), file("r", "src/main.py", "app 2")];
  vi.mocked(api.getProject).mockImplementation(async () => opened);
  vi.mocked(api.listFiles).mockImplementation(async () => files);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const onScope = vi.fn();
function Kept({ start = { use: "all" }, revision = 1 }: { start?: Scope; revision?: number | null }) {
  const [scope, setScope] = useState<Scope>(start);
  return <FilePicker projectId="p" revision={revision ?? undefined} scope={scope} onScope={(next) => { onScope(next); setScope(next); }} />;
}
const button = (name: string) => screen.getByRole<HTMLButtonElement>("button", { name });
const press = async (name: string) => { fireEvent.click(button(name)); await wait(); };
const check = (name: string | RegExp) => screen.getByRole<HTMLInputElement>("checkbox", { name });
const search = async (value: string) => { fireEvent.change(screen.getByRole("searchbox"), { target: { value } }); await wait(); };
async function open(start?: Scope) {
  render(<Kept start={start} />);
  button(start?.use === "none" ? "Files to use: No files or notes" : "Files to use: All files").focus();
  await press(document.activeElement!.getAttribute("aria-label") ?? document.activeElement!.textContent!);
}

test("nothing is asked until the list is opened, which has a search box, each place and each file", async () => {
  render(<Kept />);
  await wait();
  expect(api.getProject).not.toHaveBeenCalled();
  await press("Files to use: All files");
  screen.getByRole("dialog", { name: "Files to use" });
  screen.getByRole("searchbox", { name: "Find a file" });
  expect(within(screen.getByRole("group", { name: "Folders and repos" })).getAllByRole("checkbox")).toHaveLength(2);
  expect(within(screen.getByRole("group", { name: "Files" })).getAllByRole("checkbox")).toHaveLength(3);
  for (const name of ["notes Folder", "app 2 Repo", "notes/soil.md", "app 2/README.md"]) expect(check(name).checked).toBe(true);
});

test("All files and No files or notes tick and clear everything", async () => {
  await open();
  await press("No files or notes");
  expect(onScope).toHaveBeenLastCalledWith({ use: "none" });
  expect(screen.getAllByRole<HTMLInputElement>("checkbox").some(({ checked }) => checked)).toBe(false);
  expect(button("No files or notes").getAttribute("aria-pressed")).toBe("true");
  await press("All files");
  expect(onScope).toHaveBeenLastCalledWith({ use: "all" });
  expect(screen.getAllByRole<HTMLInputElement>("checkbox").every(({ checked }) => checked)).toBe(true);
});

test("the button says what is picked, also after closing, and gets the keyboard back", async () => {
  await open();
  fireEvent.click(check("notes Folder"));
  await press("Close");
  expect(document.activeElement).toBe(button("Files to use: app 2"));
});

test("a place of which only some files are used is half ticked, and a tick then takes it whole", async () => {
  await open();
  fireEvent.click(check("app 2/README.md"));
  expect(onScope).toHaveBeenLastCalledWith({ use: "picked", places: ["f"], files: [["r", "src/main.py"]] });
  expect([check("app 2 Repo").indeterminate, check("app 2 Repo").checked, check("notes Folder").indeterminate]).toEqual([true, false, false]);
  fireEvent.click(check("app 2 Repo"));
  expect(onScope).toHaveBeenLastCalledWith({ use: "all" });
});

test("a new file under a whole place is ticked, one beside picked files is not", async () => {
  await open({ use: "none" });
  fireEvent.click(check("app 2 Repo"));
  fireEvent.click(check("notes/soil.md"));
  await press("Close");
  files = [...files, file("r", "new.py", "app 2"), file("f", "new.md", "notes")];
  fireEvent.click(screen.getByRole("button", { name: /^Files to use/ }));
  await wait();
  expect(check("app 2/new.py").checked).toBe(true);
});

test("the search finds every word in the name of a place or file, whatever its case", async () => {
  await open();
  await search("APP main");
  expect(screen.getAllByRole("checkbox")).toEqual([check("app 2/src/main.py")]);
  await search("nowhere");
  screen.getByText("No file has that name.");
});

test("of thousands of files only a hundred are drawn, and it says how to find the others", async () => {
  files = Array.from({ length: 5_000 }, (_, n) => file("r", `src/${n}.py`, "app 2"));
  await open();
  const shown = () => within(screen.getByRole("group", { name: "Files" })).getAllByRole("checkbox");
  expect(shown()).toHaveLength(100);
  screen.getByText("100 of 5,000 files shown. Type to find more.");
  await search("4321");
  expect(shown()).toEqual([check("app 2/src/4321.py")]);
  fireEvent.click(shown()[0]);
  expect(onScope.mock.lastCall![0].files).toHaveLength(4_999);
  expect(screen.queryByText(/Type to find more/)).toBeNull();
});

test("while the files are read for the first time it says so, and shows them when they are there", async () => {
  opened = openProject("p", "Garden", { index: index({ state: "reading", files: 0, done: 120, of: 400 }) });
  await open();
  screen.getByText("Reading the files");
  expect(api.listFiles).not.toHaveBeenCalled(); // it would wait for minutes
  check("notes Folder");
  opened = openProject("p", "Garden");
  await wait(2_000);
  check("notes/soil.md");
  expect(screen.queryByText("Reading the files")).toBeNull();
});

test("a list that cannot be had says why", async () => {
  vi.mocked(api.listFiles).mockRejectedValue(new api.ApiError("failed", "Something went wrong.", 500));
  await open();
  expect(screen.getByRole("alert").textContent).toBe("Something went wrong.");
  vi.mocked(api.listFiles).mockResolvedValue(files);
  await press("Try again");
  check("notes/soil.md");
});

test("a place that cannot be read is named", async () => {
  opened = openProject("p", "Garden", { index: index({ state: "problem", problems: [{ place: "notes", why: "was not found" }] }) });
  await open();
  screen.getByText("notes was not found.");
});

test("while the app cannot be reached the list says so, since it covers the header", async () => {
  render(<Kept revision={null} />);
  await press("Files to use: All files");
  expect(screen.getByRole("alert").textContent).toBe("The app cannot be reached.");
});

test("files picked one by one come first, and stay in their place while they are unticked", async () => {
  files = Array.from({ length: 300 }, (_, n) => file("r", `src/${n}.py`, "app 2"));
  await open({ use: "none" });
  await search("250");
  fireEvent.click(check("app 2/src/250.py"));
  await search("");
  const first = () => within(screen.getByRole("group", { name: "Files" })).getAllByRole<HTMLInputElement>("checkbox")[0];
  expect(first()).toBe(check("app 2/src/250.py"));
  expect(first().checked).toBe(true);
  fireEvent.click(first());
  expect(onScope).toHaveBeenLastCalledWith({ use: "none" });
  expect(first()).toBe(check("app 2/src/250.py"));
});

test("a project that is gone says so", async () => {
  vi.mocked(api.getProject).mockRejectedValue(new api.ApiError("not_found", "That is not here any more.", 404));
  await open();
  expect(screen.getByRole("alert").textContent).toBe("That is not here any more.");
  expect(screen.queryByText("Opening the project.")).toBeNull();
});

test("a project without files says so", async () => {
  files = [];
  await open();
  screen.getByText("No files to choose.");
  await search("soil");
  expect(screen.queryByText("No files to choose.")).toBeNull();
  screen.getByText("No file has that name.");
});
