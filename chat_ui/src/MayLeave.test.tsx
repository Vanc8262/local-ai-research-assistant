/* What may leave the PC: the count on the start screen, the list, and releasing single files. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { fakeDialogs, held, leaving } from "./fixtures";
import { HeldBackLink, MayLeave } from "./MayLeave";
import type { Leaving } from "./types";

vi.mock("./api", async (original) => ({ ApiError: (await original<typeof api>()).ApiError, getLeaving: vi.fn(), releaseFiles: vi.fn(),
  takeBackFile: vi.fn() }));

const onChanged = vi.fn();
let now: Leaving;
beforeEach(() => {
  fakeDialogs();
  now = leaving([held("a.md"), held("b.md")]);
  vi.mocked(api.getLeaving).mockImplementation(async () => now);
  vi.mocked(api.releaseFiles).mockResolvedValue({ not_released: [] });
  vi.mocked(api.takeBackFile).mockResolvedValue({});
});
afterEach(() => {
  cleanup();
  vi.resetAllMocks();
});

const settle = () => act(async () => {});
const part = (revision: number | undefined = 1, waiting = false) =>
  <MayLeave projectId="p" revision={revision} waiting={waiting} onChanged={onChanged} />;
async function show() {
  const shown = render(part());
  await settle();
  return shown;
}
type Inside = { getByRole: typeof screen.getByRole };
const press = async (name: string, inside: Inside = screen) => {
  fireEvent.click(inside.getByRole("button", { name }));
  await settle();
};
const dialog = () => within(screen.getByRole("dialog", { name: "What may leave this PC" }));
const open = async () => { const shown = await show(); await press("Show the files"); return shown; };
const box = (name: string | RegExp) => dialog().getByRole<HTMLInputElement>("checkbox", { name });
const tick = (name: string) => fireEvent.click(box(name));
const RELEASE = /^Release .*as (it is|they are) now$/;
const release = () => dialog().getByRole("button", { name: RELEASE });
const later = <T,>() => {
  let done = (_: T) => {}, fail = (_: Error) => {};
  const promise = new Promise<T>((resolve, reject) => { done = resolve; fail = reject; });
  return { promise, done: (found: T) => act(async () => done(found)), fail: (error: Error) => act(async () => fail(error)) };
};

test("the start screen says how many files may leave, and a button opens the list", async () => {
  await show();
  screen.getByText("May leave this PC: 412 of 430 files.");
  const button = screen.getByRole("button", { name: "Show the files" });
  await press("Show the files");
  const places = within(dialog().getByRole("list", { name: "Folders and repos" })).getAllByRole("listitem");
  expect(places[0].textContent).toMatch(/notes.*Folder.*not on GitHub.*0 of 10 files may leave/);
  expect(places[1].textContent).toMatch(/app 2.*Repo.*Public on GitHub.*412 of 420 files may leave/);
  await press("Close", dialog());
  expect(document.activeElement).toBe(button);
});

test("a repo that is not known to be public says so", async () => {
  now = leaving([], { places: [
    { id: "r", name: "app", kind: "repo", github: "unknown", may_leave: 0, held_back: 2 },
    { id: "s", name: "site", kind: "repo", github: "no", may_leave: 1, held_back: 0 }] });
  await open();
  const places = within(dialog().getByRole("list", { name: "Folders and repos" })).getAllByRole("listitem");
  expect(places[0].textContent).toMatch(/GitHub did not say that it is public/);
  expect(places[1].textContent).toMatch(/No repo on GitHub.*1 of 1 file may leave/);
});

test("the first look says that it is at work, and that it can take a while", async () => {
  const first = later<Leaving>();
  vi.mocked(api.getLeaving).mockReturnValueOnce(first.promise);
  await show();
  expect(screen.getByRole("status").textContent).toMatch(/Looking which files may leave.*half a minute/);
  await press("Show the files");
  expect(dialog().getByRole("status").textContent).toMatch(/half a minute/);
  await first.done(now);
  expect(dialog().getByRole("status").textContent).toBe("May leave this PC: 412 of 430 files.");
});

test("an old count is never shown as a new one: not while it looks again, not when that fails, not without the app", async () => {
  const { rerender } = await show();
  const old = "At the last look, 412 of 430 files could leave this PC.";
  const second = later<Leaving>();
  vi.mocked(api.getLeaving).mockReturnValueOnce(second.promise);
  rerender(part(2));
  await settle();
  expect(screen.getByRole("status").textContent).toBe(`${old} Looking again.`);
  await second.fail(new api.ApiError("failed", "Something went wrong in the app. Try again.", 500));
  expect(screen.getByRole("status").textContent).toBe(old);
  expect(screen.getByRole("alert").textContent).toBe("Something went wrong in the app. Try again.");
  await press("Look again");
  screen.getByText("May leave this PC: 412 of 430 files.");
  expect(screen.queryByRole("alert")).toBeNull();
  rerender(<MayLeave projectId="p" revision={undefined} waiting={false} onChanged={onChanged} />);
  await settle();
  expect(screen.getByRole("status").textContent).toBe(old);
});

test("one look at a time: what changed meanwhile is looked at after it", async () => {
  const first = later<Leaving>();
  vi.mocked(api.getLeaving).mockReturnValueOnce(first.promise);
  const { rerender } = await show();
  rerender(part(2));
  rerender(part(3));
  await settle();
  expect(api.getLeaving).toHaveBeenCalledTimes(1);
  const second = later<Leaving>();
  vi.mocked(api.getLeaving).mockReturnValueOnce(second.promise);
  await first.done(now);
  expect(api.getLeaving).toHaveBeenCalledTimes(2);
  expect(screen.getByRole("status").textContent).toContain("Looking again.");
  await second.done(leaving([], { places: [{ id: "f", name: "notes", kind: "folder", github: "no", may_leave: 1, held_back: 1 }] }));
  screen.getByText("May leave this PC: 1 of 2 files.");
});

test("nothing is asked before the files are read for the first time", async () => {
  const { rerender } = render(part(1, true));
  await settle();
  expect(api.getLeaving).not.toHaveBeenCalled();
  expect(screen.getByRole("status").textContent).toMatch(/once the files are read/);
  rerender(part(1, false));
  await settle();
  screen.getByText("May leave this PC: 412 of 430 files.");
});

test("each reason says what it means, and a file with a key or one that was not read whole has no tick", async () => {
  now = leaving([held("a.md"), held("new.py", { place_id: "r", why: "not_on_github" }), held("old.py", { place_id: "r", why: "changed" }),
    held("big.pdf", { why: "partly", sha: null }), held("live.md", { why: "changed", sha: null }), held("keys.md", { why: "key", sha: null }),
    held("odd.md", { why: "other" as "key" }), held("key2.md", { why: "key" })]);
  await open();
  const group = (name: RegExp) => within(dialog().getByRole("group", { name }));
  group(/^In a folder/).getByRole("checkbox", { name: "notes/a.md" });
  group(/^Not on GitHub/).getByRole("checkbox", { name: "app 2/new.py" });
  group(/^Changed/).getByRole("checkbox", { name: "app 2/old.py" });
  group(/^Read only in part/).getByText("notes/big.pdf");
  group(/^Just changed/).getByText("notes/live.md");
  group(/^A key or password/).getByText("notes/keys.md");
  group(/^A key or password/).getByText("notes/key2.md");
  group(/^Stays here/).getByText("notes/odd.md");
  expect(dialog().getAllByRole("checkbox")).toHaveLength(3);
});

test("ticked files are released as they were when they were ticked", async () => {
  const { rerender } = await open();
  expect(release().getAttribute("aria-disabled")).toBe("true");
  await press("Release as they are now", dialog());
  expect(api.releaseFiles).not.toHaveBeenCalled();
  tick("notes/a.md");
  tick("notes/b.md");
  tick("notes/b.md");
  expect(api.releaseFiles).not.toHaveBeenCalled(); // only the button does it
  now = leaving([held("a.md", { released: true }), held("b.md")]);
  await press("Release 1 file as it is now", dialog());
  expect(vi.mocked(api.releaseFiles).mock.calls).toEqual([["p", [held("a.md")]]]);
  expect(onChanged).toHaveBeenCalledTimes(1);
  within(dialog().getByRole("list", { name: "Released by you" })).getByText("notes/a.md");
  expect(dialog().queryByRole("checkbox", { name: "notes/a.md" })).toBeNull();
  expect(document.activeElement!.textContent).toBe("1 file released. It may leave this PC now.");
  rerender(part(2));
  await settle();
  expect(dialog().getAllByText("notes/a.md")).toHaveLength(1);
});

test("a file that was not released stays unticked and says why, until it is ticked again", async () => {
  await open();
  tick("notes/a.md");
  tick("notes/b.md");
  vi.mocked(api.releaseFiles).mockResolvedValueOnce({ not_released: [{ place_id: "f", path: "b.md" }] });
  now = leaving([held("a.md", { released: true }), held("b.md", { sha: "newer" })]);
  await press("Release 2 files as they are now", dialog());
  expect(document.activeElement!.textContent).toBe("1 file released. It may leave this PC now. 1 file was not released.");
  expect(box("notes/b.md").checked).toBe(false);
  const why = document.getElementById(box("notes/b.md").getAttribute("aria-describedby")!)!;
  expect(why.textContent).toBe("Changed meanwhile. Look again.");
  tick("notes/b.md");
  expect(dialog().queryByText("Changed meanwhile. Look again.")).toBeNull();
  await press("Release 1 file as it is now", dialog());
  expect(vi.mocked(api.releaseFiles).mock.lastCall).toEqual(["p", [held("b.md", { sha: "newer" })]]);
});

test("a tick does not go over to another content of the file", async () => {
  const { rerender } = await open();
  tick("notes/a.md");
  now = leaving([held("a.md", { sha: "newer" }), held("b.md")]);
  rerender(part(2));
  await settle();
  expect(box("notes/a.md").checked).toBe(false);
  dialog().getByText("Changed meanwhile. Look again.");
  expect(release().getAttribute("aria-disabled")).toBe("true");
});

test("a released file can be taken back at once, also while the app looks again", async () => {
  now = leaving([held("a.md", { released: true }), held("b.md")]);
  await open();
  dialog().getByText(/held back again as soon as it changes/);
  vi.mocked(api.getLeaving).mockReturnValue(new Promise(() => {}));
  await press("Take back notes/a.md", dialog());
  expect(vi.mocked(api.takeBackFile).mock.calls[0]).toMatchObject(["p", { place_id: "f", path: "a.md" }]);
  expect(box("notes/a.md").checked).toBe(false);
  expect(document.activeElement!.textContent).toBe("notes/a.md stays on this PC again.");
  expect(onChanged).toHaveBeenCalledTimes(1);
});

test("an answer from before the press does not undo it on the page", async () => {
  const { rerender } = await open();
  const before = later<Leaving>();
  vi.mocked(api.getLeaving).mockReturnValueOnce(before.promise);
  rerender(part(2));
  await settle();
  tick("notes/a.md");
  const after = later<Leaving>();
  vi.mocked(api.getLeaving).mockReturnValueOnce(after.promise);
  await press("Release 1 file as it is now", dialog());
  await before.done(leaving([held("a.md"), held("b.md")]));
  dialog().getByRole("button", { name: "Take back notes/a.md" });
  await after.done(leaving([held("a.md", { released: true }), held("b.md")]));
  dialog().getByRole("button", { name: "Take back notes/a.md" });
});

test("a refused release keeps the ticks and says why, and two presses ask once", async () => {
  await open();
  tick("notes/a.md");
  const answer = later<Awaited<ReturnType<typeof api.releaseFiles>>>();
  vi.mocked(api.releaseFiles).mockReturnValueOnce(answer.promise);
  await press("Release 1 file as it is now", dialog());
  await press("Release 1 file as it is now", dialog());
  expect(api.releaseFiles).toHaveBeenCalledTimes(1);
  await answer.fail(new api.ApiError("private_project", "Make the project public first.", 409));
  expect(dialog().getByRole("alert").textContent).toBe("Make the project public first.");
  expect(box("notes/a.md").checked).toBe(true);
  expect(onChanged).toHaveBeenCalledTimes(1); // the page did not know that
});

test("how many are not listed is said", async () => {
  now = leaving([held("a.md"), held("b.md", { released: true })], { more: 1_204, more_released: 1 });
  await open();
  dialog().getByText("1,204 more files are held back. This list shows the first 1: when you release some, the next ones move up.");
  dialog().getByText("1 more file is released. This list shows the first 1: when you take some back, the next ones move up.");
});

test("where none of those listed can be released, the next ones are not promised", async () => {
  now = leaving([held("keys.md", { why: "key", sha: null })], { more: 3 });
  await open();
  dialog().getByText("3 more files are held back. This list shows the first 1.");
});

test("files from beyond the end move up once others are released", async () => {
  now = leaving([held("a.md")], { more: 1 });
  await open();
  tick("notes/a.md");
  now = leaving([held("b.md"), held("a.md", { released: true })]);
  await press("Release 1 file as it is now", dialog());
  expect(box("notes/b.md").checked).toBe(false);
  dialog().getByRole("button", { name: "Take back notes/a.md" });
  expect(dialog().queryByText(/more file/)).toBeNull();
});

test("without files held back it says so", async () => {
  now = leaving([]);
  await open();
  dialog().getByText("No file is held back.");
  expect(dialog().queryByRole("button", { name: RELEASE })).toBeNull();
});

test("under an answer a link opens the same list, and looks only then", async () => {
  render(<p><HeldBackLink projectId="p" revision={1} onChanged={onChanged} /></p>);
  await settle();
  expect(api.getLeaving).not.toHaveBeenCalled();
  await press("Show what is held back");
  expect(box("notes/a.md").checked).toBe(false);
  expect(screen.getByRole("dialog").parentElement).toBe(document.body); // the page moves its parts
  await press("Close", dialog());
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Show what is held back" }));
});
