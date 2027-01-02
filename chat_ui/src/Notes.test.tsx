/* A project's notes page, against a stand-in for the API. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { noteLine, notePage, openProject } from "./fixtures";
import { dayOf, timeOf } from "./format";
import { Notes } from "./Notes";
import * as where from "./outside";
import type { NotePage } from "./types";

vi.mock("./outside", () => ({ isOutside: vi.fn(() => false) }));
vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, getNotes: vi.fn(), addNote: vi.fn(), changeNote: vi.fn(), removeNote: vi.fn(), markNote: vi.fn(),
    noteVersions: vi.fn(), noteVersion: vi.fn(), restoreNotes: vi.fn(), getProject: vi.fn() };
});

const onOpenMessage = vi.fn();
const write = vi.fn(async (_text: string) => {});
let stored: NotePage;
const DAY = dayOf("2026-12-30T10:00:00+00:00");
const changed = () => new api.ApiError("changed", "This line was changed meanwhile. It is up to date now.", 409);

beforeEach(() => {
  vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText: write } });
  stored = notePage([
    noteLine("s", { heading: "state", text: "The beds are dug", by: "model", chat_id: "1", message_id: "a1" }),
    noteLine("d", { text: "Use compost", by: "you" }),
    noteLine("e", { text: "Water at night", by: "both" })]);
  vi.mocked(api.getNotes).mockImplementation(async () => stored);
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden"));
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const settle = () => act(async () => {});
const page = (revision: number | undefined = 1, isPublic = false) =>
  <Notes listDrafts isPublic={isPublic} projectId="p" name="Garden" revision={revision} onChanged={vi.fn()}
    onOpenMessage={onOpenMessage} onOpenChat={vi.fn()} />;
async function open(isPublic = false) {
  const shown = render(page(1, isPublic));
  await settle();
  return shown;
}
const button = (name: string, inside: Pick<typeof screen, "getByRole"> = screen) => inside.getByRole<HTMLButtonElement>("button", { name });
const press = async (name: string, inside: Pick<typeof screen, "getByRole"> = screen) => {
  fireEvent.click(button(name, inside));
  await settle();
};
const row = (text: string) => within(screen.getByText(text).closest("li")!);
const field = () => screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Line" });
const type = (value: string) => fireEvent.change(field(), { target: { value } });
const pick = (value: string) => fireEvent.change(screen.getByRole("combobox", { name: "Heading" }), { target: { value } });
const headings = () => screen.queryAllByRole("heading", { level: 3 }).map(({ textContent }) => textContent);

test("lines stand under their headings, with their date and who wrote them", async () => {
  await open();
  screen.getByRole("region", { name: "Notes" });
  expect(headings()).toEqual(["Current state", "Decisions"]);
  row("The beds are dug").getByText(`${DAY} · Model`);
  row("Use compost").getByText(`${DAY} · You`);
  row("Water at night").getByText(`${DAY} · Model, changed by you`);
});

test.each([
  ["you", "model", "You, from the model's answer"], ["you", "you", "You"],
  ["model", "model", "Model"], ["both", "model", "Model, changed by you"]] as const)(
  "a line by %s from a message of %s says: %s", async (by, said, words) => {
    stored = notePage([noteLine("d", { text: "Use compost", by, said })]);
    await open();
    row("Use compost").getByText(`${DAY} · ${words}`);
    await press("Copy as Markdown");
    expect(write).toHaveBeenLastCalledWith(expect.stringContaining(`- Use compost (${DAY}, ${words})`));
});

test("only a line with a message can open it", async () => {
  await open();
  expect(row("Use compost").queryByRole("button", { name: "Open message" })).toBeNull();
  await press("Open message", row("The beds are dug"));
  expect(onOpenMessage).toHaveBeenCalledWith("1", "a1");
});

test("a page without lines says how to get one", async () => {
  stored = notePage();
  await open();
  screen.getByText("No notes yet. Press Save to notes under a message, or add a line here.");
  expect(screen.queryByRole("button", { name: "Copy as Markdown" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Earlier versions" })).toBeNull();
});

test("a line can be added by keyboard", async () => {
  stored = notePage();
  vi.mocked(api.addNote).mockResolvedValue(notePage([noteLine("n", { heading: "steps", text: "Buy seeds" })]));
  await open();
  await press("Add a line");
  expect(document.activeElement).toBe(field());
  expect(screen.getByRole<HTMLSelectElement>("combobox", { name: "Heading" }).value).toBe("decisions");
  type("Buy seeds");
  pick("steps");
  fireEvent.keyDown(field(), { key: "Enter" });
  await settle();
  expect(api.addNote).toHaveBeenCalledWith("p", { heading: "steps", text: "Buy seeds", message_id: null, quote: "", privacy: "private" });
  screen.getByText("Buy seeds");
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(document.activeElement).toBe(button("Add a line"));
});

test("a refused line keeps its text, and Escape drops it", async () => {
  vi.mocked(api.addNote).mockRejectedValue(new api.ApiError("full", "The notes page is full. Shorten or remove a line first.", 409));
  await open();
  await press("Add a line");
  type("One more");
  await press("Save");
  expect(screen.getByRole("alert").textContent).toBe("The notes page is full. Shorten or remove a line first.");
  expect(field().value).toBe("One more");
  fireEvent.keyDown(field(), { key: "Escape" });
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("a line is edited in place", async () => {
  vi.mocked(api.changeNote).mockResolvedValue(notePage([noteLine("d", { heading: "steps", text: "Use more compost" })], 2));
  await open();
  await press("Edit", row("Use compost"));
  expect(field().value).toBe("Use compost");
  expect(screen.queryByText("Use compost", { selector: "p" })).toBeNull(); // the form stands in its place
  expect(document.activeElement).toBe(field());
  type("Use more compost");
  pick("steps");
  await press("Save");
  expect(api.changeNote).toHaveBeenCalledWith("p", "d", { old_text: "Use compost", heading: "steps", text: "Use more compost", privacy: "private" });
  expect(headings()).toEqual(["Next steps"]);
  expect(document.activeElement).toBe(button("Edit", row("Use more compost")));
});

test("a line changed on the phone is refused and then shown as it is now", async () => {
  vi.mocked(api.changeNote).mockRejectedValueOnce(changed());
  await open();
  await press("Edit", row("Use compost"));
  type("Use more compost");
  stored = notePage([noteLine("d", { heading: "constraints", text: "Use peat" })], 2);
  await press("Save");
  expect(screen.getByRole("alert").textContent).toBe("This line was changed meanwhile. It is up to date now.");
  screen.getByText("It now reads: Use peat");
  expect(headings()).toEqual(["Constraints"]);
  expect(field().value).toBe("Use more compost");
  expect(screen.getByRole<HTMLSelectElement>("combobox", { name: "Heading" }).value).toBe("constraints");
  vi.mocked(api.changeNote).mockResolvedValue(notePage([noteLine("d", { text: "Use more compost" })], 3));
  await press("Save"); // now with both texts in view
  expect(api.changeNote).toHaveBeenLastCalledWith("p", "d",
    { old_text: "Use peat", heading: "constraints", text: "Use more compost", privacy: "private" });
});

test("a line that comes anew while it is edited is said, and not overwritten unseen", async () => {
  vi.mocked(api.changeNote).mockRejectedValue(changed());
  const shown = await open();
  await press("Edit", row("Use compost"));
  type("Use more compost");
  stored = notePage([noteLine("d", { text: "Use peat" })], 2);
  shown.rerender(page(2));
  await settle();
  screen.getByText("It now reads: Use peat");
  await press("Save");
  expect(vi.mocked(api.changeNote).mock.calls[0][2].old_text).toBe("Use compost");
});

test("the text of a line that was removed meanwhile stays in view", async () => {
  vi.mocked(api.changeNote).mockRejectedValue(changed());
  await open();
  await press("Edit", row("Use compost"));
  type("Use more compost");
  stored = notePage([noteLine("e", { text: "Water at night" })], 2);
  await press("Save");
  screen.getByText("This line was removed meanwhile. Copy your text if you still need it.");
  expect(field().value).toBe("Use more compost");
  expect(screen.queryByRole("button", { name: "Save" })).toBeNull();
  await press("Cancel");
  expect(screen.queryByRole("textbox")).toBeNull();
});

test("a line can be removed", async () => {
  vi.mocked(api.removeNote).mockResolvedValue(notePage([noteLine("d", { text: "Use compost" })], 2));
  await open();
  await press("Remove", row("Water at night"));
  expect(api.removeNote).toHaveBeenCalledWith("p", "e");
  expect(screen.queryByText("Water at night")).toBeNull();
  expect(document.activeElement).toBe(screen.getByRole("region", { name: "Notes" }));
});

test("a line added on another device comes with the next revision", async () => {
  const shown = await open();
  stored = notePage([...stored.lines, noteLine("n", { text: "From the phone" })], 2);
  shown.rerender(page(2));
  await settle();
  screen.getByText("From the phone");
});

test("notes that could not be read say so and are asked for again", async () => {
  vi.mocked(api.getNotes).mockRejectedValueOnce(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  await open();
  expect(screen.getByRole("alert").textContent).toBe("Something went wrong in the app. Try again.");
  await act(() => vi.advanceTimersByTimeAsync(10_000));
  screen.getByText("Use compost");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("the page is copied as Markdown", async () => {
  await open();
  await press("Copy as Markdown");
  expect(write).toHaveBeenCalledWith(["# Garden notes", "", "## Current state", "", `- The beds are dug (${DAY}, Model)`, "",
    "## Decisions", "", `- Use compost (${DAY}, You)`, `- Water at night (${DAY}, Model, changed by you)`, ""].join("\n"));
  button("Copied");
});

const AT = ["2026-12-30T10:00:00+00:00", "2026-12-29T10:00:00+00:00", "2026-12-28T10:00:00+00:00"];
const when = (at: string) => `${dayOf(at)}, ${timeOf(at)}`;
const VERSIONS = [{ number: 3, at: AT[0], count: 3 }, { number: 2, at: AT[1], count: 2 }, { number: 1, at: AT[2], count: 1 }];

test("an earlier version can be read and brought back", async () => {
  vi.mocked(api.noteVersions).mockResolvedValue(VERSIONS);
  vi.mocked(api.noteVersion).mockResolvedValue(notePage([noteLine("o", { text: "Use manure" })], 1));
  vi.mocked(api.restoreNotes).mockResolvedValue(notePage([noteLine("o", { text: "Use manure" })], 4));
  stored = { ...stored, number: 3 };
  await open();
  await press("Earlier versions");
  screen.getByText("Removed lines stay in earlier versions.");
  button(`${when(AT[1])}, 2 lines`);
  expect(screen.queryByRole("button", { name: `${when(AT[0])}, 3 lines` })).toBeNull(); // that is the page as it is
  await press(`${when(AT[2])}, 1 line`);
  expect(api.noteVersion).toHaveBeenCalledWith("p", 1);
  screen.getByText("Use manure");
  await press("Bring this version back");
  expect(api.restoreNotes).toHaveBeenCalledWith("p", 1, "private");
  expect(screen.queryByText("Use compost")).toBeNull();
  expect(screen.queryByText("Removed lines stay in earlier versions.")).toBeNull();
  expect(document.activeElement).toBe(button("Earlier versions"));
});

test("a late answer for a version pressed before is ignored", async () => {
  vi.mocked(api.noteVersions).mockResolvedValue(VERSIONS);
  const slow = later<NotePage>();
  vi.mocked(api.noteVersion).mockReturnValueOnce(slow.promise)
    .mockResolvedValue(notePage([noteLine("o", { text: "Use manure" })], 1));
  stored = { ...stored, number: 3 };
  await open();
  await press("Earlier versions");
  await press(`${when(AT[1])}, 2 lines`);
  await press(`${when(AT[2])}, 1 line`);
  slow.resolve(notePage([noteLine("x", { text: "Use straw" })], 2));
  await settle();
  screen.getByText("Use manure");
  expect(screen.queryByText("Use straw")).toBeNull();
});

test("a page that was never changed has no earlier versions to open", async () => {
  await open();
  expect(screen.queryByRole("button", { name: "Earlier versions" })).toBeNull();
});

// -- one form, and what is typed in it

function later<T>() {
  let resolve!: (value: T) => void, reject!: (error: unknown) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
const off = (control: HTMLElement) => control.getAttribute("aria-disabled") === "true";
const said = (control: HTMLElement) => document.getElementById(control.getAttribute("aria-describedby")!.split(" ").at(-1)!)!.textContent;
const WRITING = "Save or cancel the line you are writing first.";

test("an edit with changed text is not replaced, and the other buttons say why", async () => {
  await open();
  await press("Edit", row("Use compost"));
  const other = () => button("Edit", row("Water at night"));
  expect(off(other())).toBe(false);
  type("Use more compost");
  for (const control of [other(), button("Add a line")]) {
    expect(off(control)).toBe(true);
    expect(said(control)).toBe(WRITING);
    fireEvent.click(control);
  }
  await settle();
  expect(field().value).toBe("Use more compost");
  expect(screen.getAllByRole("textbox")).toHaveLength(1);
});

test("a changed heading counts too", async () => {
  await open();
  await press("Edit", row("Use compost"));
  pick("steps");
  expect(off(button("Add a line"))).toBe(true);
});

test("an untouched form gives way to another", async () => {
  await open();
  await press("Edit", row("Use compost"));
  await press("Edit", row("Water at night"));
  expect(field().value).toBe("Water at night");
  await press("Add a line");
  expect(field().value).toBe("");
});

test("a new line being written is not dropped", async () => {
  await open();
  await press("Add a line");
  type("Buy seeds");
  await press("Add a line");
  await press("Edit", row("Use compost"));
  expect(field().value).toBe("Buy seeds");
  expect(off(button("Edit", row("Use compost")))).toBe(true);
});

test("a form that is being saved is not replaced", async () => {
  vi.mocked(api.changeNote).mockReturnValue(later<NotePage>().promise);
  await open();
  await press("Edit", row("Use compost"));
  await press("Save");
  await press("Edit", row("Water at night"));
  expect(field().value).toBe("Use compost");
  expect(off(button("Add a line"))).toBe(true);
});

test("a save that answers after its form was cancelled leaves the next form alone", async () => {
  const sent = later<NotePage>();
  vi.mocked(api.changeNote).mockReturnValue(sent.promise);
  await open();
  await press("Edit", row("Use compost"));
  await press("Save");
  await press("Cancel");
  await press("Add a line");
  type("Buy seeds");
  sent.resolve({ ...stored, number: 2 });
  await settle();
  expect(field().value).toBe("Buy seeds");
});

test("and a refusal of it does not stand in the next form", async () => {
  const sent = later<NotePage>();
  vi.mocked(api.changeNote).mockReturnValue(sent.promise);
  await open();
  await press("Edit", row("Use compost"));
  await press("Save");
  await press("Cancel");
  await press("Edit", row("Water at night"));
  sent.reject(new api.ApiError("full", "The notes page is full.", 409));
  await settle();
  const form = screen.getByRole("group", { name: "Edit the line" });
  expect(within(form).queryByRole("alert")).toBeNull();
  expect(screen.getByRole("alert").textContent).toBe("The notes page is full.");
});

test("a form that another device moves does not take the keyboard", async () => {
  const shown = await open();
  await press("Edit", row("Use compost"));
  button("Copy as Markdown").focus();
  stored = notePage([noteLine("d", { heading: "steps", text: "Use compost" })], 2);
  shown.rerender(page(2));
  await settle();
  expect(headings()).toEqual(["Next steps"]);
  expect(document.activeElement).toBe(button("Copy as Markdown"));
  stored = notePage([], 3);
  shown.rerender(page(3));
  await settle();
  screen.getByText("This line was removed meanwhile. Copy your text if you still need it.");
  expect(document.activeElement).not.toBe(field());
});

test("a press during another action is done after it, not dropped", async () => {
  const first = later<NotePage>();
  vi.mocked(api.removeNote).mockReturnValueOnce(first.promise).mockResolvedValue(notePage([], 3));
  await open();
  await press("Remove", row("Use compost"));
  await press("Remove", row("Water at night"));
  expect(api.removeNote).toHaveBeenCalledTimes(1);
  first.resolve(notePage([noteLine("e", { text: "Water at night" })], 2));
  await settle();
  expect(api.removeNote).toHaveBeenLastCalledWith("p", "e");
  expect(screen.queryByText("Water at night")).toBeNull();
});

test("the buttons of a line are described by its text, and a removal is said", async () => {
  vi.mocked(api.removeNote).mockResolvedValue(notePage([noteLine("d", { text: "Use compost" })], 2));
  await open();
  for (const name of ["Open message", "Edit", "Remove"]) expect(said(button(name, row("The beds are dug")))).toBe("The beds are dug");
  const status = screen.getByRole("status");
  expect(status.textContent).toBe("");
  await press("Remove", row("Water at night"));
  expect(status.textContent).toBe("Line removed.");
});

test("typing does not push the form down: the sentence has its place from the start", async () => {
  await open();
  await press("Add a line");
  const form = screen.getByRole("group", { name: "Add a line" });
  const above = form.previousElementSibling!;
  expect(above.textContent).toBe(WRITING);
  expect(above.classList).toContain("is-unseen");
  type("Dig");
  expect(form.previousElementSibling).toBe(above);
  expect(above.classList).not.toContain("is-unseen");
});

// -- in a public project

const STAYS = "stays on this PC";
const LET = "Let Gemini read this line";
const KEEP = "Keep this line on this PC";

test("each line that stays says so, and can be given to Gemini and taken back with the keyboard in the same place", async () => {
  vi.spyOn(performance, "now").mockReturnValue(10_000);
  vi.mocked(api.markNote).mockImplementation(async (_p, id, { may_leave }) => {
    stored = { ...stored, lines: stored.lines.map((line) => (line.id === id ? { ...line, mark: may_leave ? "cloud" : "local" } : line)) };
    return stored;
  });
  await open(true);
  row("Use compost").getByText(`${DAY} · You · ${STAYS}`);
  const toggle = button(LET, row("Use compost"));
  toggle.focus();
  await press(LET, row("Use compost"));
  expect(vi.mocked(api.markNote).mock.calls).toEqual([["p", "d", { may_leave: true, old_text: "Use compost" }]]);
  row("Use compost").getByText(`${DAY} · You · may leave this PC`);
  row("Water at night").getByText(new RegExp(STAYS));
  expect(document.activeElement).toBe(button(KEEP, row("Use compost")));
  await press(KEEP, row("Use compost")); // the second click of a double one
  expect(api.markNote).toHaveBeenCalledTimes(1);
  vi.mocked(performance.now).mockReturnValue(11_000);
  await press(KEEP, row("Use compost"));
  expect(vi.mocked(api.markNote).mock.lastCall).toEqual(["p", "d", { may_leave: false, old_text: "Use compost" }]);
  row("Use compost").getByText(new RegExp(STAYS));
});

test("a line that reads differently by now is not released, and is shown as it is", async () => {
  await open(true);
  stored = notePage([noteLine("d", { text: "Use sand" })], 2);
  vi.mocked(api.markNote).mockRejectedValue(changed());
  await press(LET, row("Use compost"));
  expect(screen.getByRole("alert").textContent).toMatch(/changed meanwhile/);
  row("Use sand").getByText(new RegExp(STAYS));
});

test("a phone sees which lines stay and cannot change that", async () => {
  vi.mocked(where.isOutside).mockReturnValue(true);
  await open(true);
  row("Use compost").getByText(/stays on your PC/);
  expect(screen.queryByRole("button", { name: /Gemini/ })).toBeNull();
});

test("a private project says nothing of it", async () => {
  await open();
  expect(screen.queryByText(/stays on|may leave/)).toBeNull();
  expect(screen.queryByRole("button", { name: LET })).toBeNull();
});

// -- the project turns public while a line is written

const turned = () => new api.ApiError("changed", "This project was changed meanwhile. Open it again.", 409);
const NOW_PUBLIC = "This project was made public meanwhile. Nothing was saved. What you save now may leave this PC.";

test.each(["Add a line", "Edit"])("%s: words typed for a private project are not saved in a public one before that is said", async (what) => {
  const call = what === "Edit" ? vi.mocked(api.changeNote) : vi.mocked(api.addNote);
  const sent = () => (call.mock.lastCall!.at(-1) as { privacy: string }).privacy;
  const { rerender } = await open();
  if (what === "Edit") await press(what, row("Use compost"));
  else await press(what);
  type("Secret");
  rerender(page(2, true)); // the page knows before the save, and the form was opened before that
  await settle();
  call.mockRejectedValueOnce(turned());
  vi.mocked(api.getProject).mockResolvedValue(openProject("p", "Garden", { privacy: "public" }));
  await press("Save");
  expect(sent()).toBe("private");
  expect(screen.getByRole("alert").textContent).toBe(NOW_PUBLIC);
  expect(field().value).toBe("Secret");
  call.mockResolvedValueOnce(stored);
  await press("Save");
  expect(sent()).toBe("public");
  expect(screen.queryByRole("textbox")).toBeNull();
});

test("when the project cannot be asked for, the next save is refused again", async () => {
  await open();
  await press("Add a line");
  type("Secret");
  vi.mocked(api.addNote).mockRejectedValue(turned());
  vi.mocked(api.getProject).mockRejectedValue(new api.ApiError("offline", "The app is not running.", 0));
  await press("Save");
  expect(screen.getByRole("alert").textContent).toBe("This project was changed meanwhile. Open it again.");
  await press("Save");
  expect(vi.mocked(api.addNote).mock.calls.map(([, { privacy }]) => privacy)).toEqual(["private", "private"]);
});

test("a new line of a public project says that it may leave", async () => {
  await open(true);
  await press("Add a line");
  within(screen.getByRole("group", { name: "Add a line" })).getByText("This line may leave this PC.");
  await press("Cancel");
  cleanup();
  await open();
  await press("Add a line");
  expect(screen.queryByText("This line may leave this PC.")).toBeNull();
});

test("the second click of a double one is only ignored on the same line", async () => {
  vi.spyOn(performance, "now").mockReturnValue(10_000);
  vi.mocked(api.markNote).mockImplementation(async () => stored);
  await open(true);
  await press(LET, row("Use compost"));
  await press(LET, row("Use compost"));
  expect(api.markNote).toHaveBeenCalledTimes(1);
  await press(LET, row("Water at night"));
  expect(vi.mocked(api.markNote).mock.lastCall![1]).toBe("e");
});
