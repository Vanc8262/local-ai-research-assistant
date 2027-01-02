/* Going public, and back. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { fakeDialogs, held, leaving, noteLine, notePage, openProject } from "./fixtures";
import { ProjectPrivacy } from "./GoPublic";
import * as where from "./outside";
import type { OpenProject } from "./types";

vi.mock("./outside", () => ({ isOutside: vi.fn(() => false) }));
vi.mock("./api", async (original) => ({ ApiError: (await original<typeof api>()).ApiError, isConnection: (await original<typeof api>()).isConnection,
  makeProjectPublic: vi.fn(),
  makeProjectPrivate: vi.fn(), getProject: vi.fn(), getLeaving: vi.fn(), getNotes: vi.fn() }));

let now = 0;
beforeEach(() => {
  fakeDialogs();
  now = 10_000;
  vi.spyOn(performance, "now").mockImplementation(() => now);
  vi.mocked(where.isOutside).mockReturnValue(false);
  vi.mocked(api.getLeaving).mockResolvedValue(leaving([held("a.md")]));
  vi.mocked(api.getNotes).mockResolvedValue(notePage([noteLine("n")]));
  vi.mocked(api.makeProjectPublic).mockResolvedValue(openProject("p", "Garden", { privacy: "public" }));
  vi.mocked(api.makeProjectPrivate).mockResolvedValue(openProject("p", "Garden"));
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.resetAllMocks();
});

const garden = openProject("p", "Garden", { instructions: "Be brief.\nName the month." });
const open = { ...garden, privacy: "public" as const };

function show(project: OpenProject = garden) {
  const onChanged = vi.fn();
  const part = (one: OpenProject, offline = false) => <ProjectPrivacy project={one} offline={offline} onChanged={onChanged} />;
  const { rerender } = render(part(project));
  return { onChanged, again: (one: OpenProject, offline?: boolean) => rerender(part(one, offline)) };
}
const button = (name: string) => screen.getByRole<HTMLButtonElement>("button", { name });
const dialog = () => within(screen.getByRole("dialog", { name: "Make Garden public" }));
const press = async (from: { getByRole: typeof screen.getByRole }, name: string) => {
  now += 1_000;
  await act(async () => { fireEvent.click(from.getByRole("button", { name })); });
};

test("Make public first says what may leave, what stays and what cannot be undone, with the focus on Cancel", async () => {
  show();
  button("Make public").focus();
  await press(screen, "Make public");
  const text = (name: string) => dialog().getByRole("list", { name }).textContent!;
  expect(text("What may leave this PC")).toMatch(/as they are on GitHub now.*public chats.*notes from now on.*name, topic and instructions/);
  expect(text("What stays on this PC")).toMatch(/chats from before.*lines of the notes.*folders.*not on GitHub.*unless you released/);
  for (const words of ["Garden", "What grows where"]) dialog().getByText(words);
  expect(dialog().getByText(/^Be brief/).textContent).toBe("Be brief.\nName the month.");
  dialog().getByText("On Google's free tier, Google may use what is sent to improve its products, and people may read it. "
    + "What was sent cannot be called back.");
  expect(document.activeElement).toBe(dialog().getByRole("button", { name: "Cancel" }));
  expect(api.makeProjectPublic).not.toHaveBeenCalled();
  await press(dialog(), "Cancel");
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(document.activeElement).toBe(button("Make public"));
  expect(api.makeProjectPublic).not.toHaveBeenCalled();
});

test("a project without a topic or instructions says so", async () => {
  show({ ...garden, topic: "", instructions: "" });
  await press(screen, "Make public");
  expect(dialog().getAllByText("None")).toHaveLength(2);
});

test("it is made public with the words that were read, also when newer ones have come in behind the dialog", async () => {
  const { onChanged, again } = show();
  await press(screen, "Make public");
  again({ ...garden, topic: "Secret plans", shown: "hash 2" });
  expect(dialog().queryByText("Secret plans")).toBeNull();
  await press(dialog(), "Make public");
  expect(vi.mocked(api.makeProjectPublic).mock.calls).toEqual([["p", "hash 1"]]);
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(onChanged).toHaveBeenCalledTimes(1);
});

test("words that were changed meanwhile are shown, and have to be agreed to again", async () => {
  show();
  await press(screen, "Make public");
  vi.mocked(api.makeProjectPublic).mockRejectedValueOnce(new api.ApiError("shown_changed",
    "The project's name, topic or instructions were changed meanwhile. Read them again first.", 409));
  vi.mocked(api.getProject).mockResolvedValue({ ...garden, topic: "Another topic", shown: "hash 2" });
  await press(dialog(), "Make public");
  expect(dialog().getByRole("alert").textContent).toContain("Read them again first.");
  dialog().getByText("Another topic");
  fireEvent.click(dialog().getByRole("button", { name: "Make public" })); // the second click of a double one
  expect(api.makeProjectPublic).toHaveBeenCalledTimes(1);
  await press(dialog(), "Make public");
  expect(vi.mocked(api.makeProjectPublic).mock.lastCall).toEqual(["p", "hash 2"]);
});

test("when it fails the dialog stays and says why, and two presses ask once", async () => {
  const { onChanged } = show();
  await press(screen, "Make public");
  let fail = (_: Error) => {};
  vi.mocked(api.makeProjectPublic).mockReturnValue(new Promise((_, reject) => { fail = reject; }));
  await press(dialog(), "Make public");
  await press(dialog(), "Make public");
  await press(dialog(), "Cancel"); // it may be done already, so it does not say that it is not
  expect(api.makeProjectPublic).toHaveBeenCalledTimes(1);
  await act(async () => fail(new api.ApiError("offline", "The app is not running.", 0)));
  expect(dialog().getByRole("alert").textContent).toBe("The app is not running.");
  expect(onChanged).toHaveBeenCalledTimes(1); // it may be public by now, and the page asks
});

test("Make private needs no question, and the keyboard stays at the button", async () => {
  const { onChanged, again } = show(open);
  button("Make private").focus();
  await press(screen, "Make private");
  expect(vi.mocked(api.makeProjectPrivate).mock.calls).toEqual([["p"]]);
  expect(onChanged).toHaveBeenCalledTimes(1);
  again(garden);
  expect(document.activeElement).toBe(button("Make public"));
  fireEvent.click(button("Make public")); // the second click of a double one
  expect(screen.queryByRole("dialog")).toBeNull();
});

test("a refused Make private says why", async () => {
  show(open);
  vi.mocked(api.makeProjectPrivate).mockRejectedValue(new api.ApiError("closing", "The app is closing.", 503));
  await press(screen, "Make private");
  expect(screen.getByRole("alert").textContent).toBe("The app is closing.");
});

test("a phone can only make it private", async () => {
  vi.mocked(where.isOutside).mockReturnValue(true);
  const { again } = show(open);
  button("Make private").focus();
  await press(screen, "Make private");
  again(garden);
  expect(screen.queryByRole("button")).toBeNull();
  expect(screen.getByText("Private: nothing in this project leaves your PC.").closest("[tabindex]")).toBe(document.activeElement);
});

test("neither can be pressed while the app cannot be reached", () => {
  const { again } = show();
  again(garden, true);
  expect(button("Make public").disabled).toBe(true);
});

test("the second click of a double one on Make public does not agree", async () => {
  show();
  fireEvent.click(button("Make public"));
  now += 200;
  await act(async () => { fireEvent.click(dialog().getByRole("button", { name: "Make public" })); });
  expect(api.makeProjectPublic).not.toHaveBeenCalled();
  await press(dialog(), "Make public");
  expect(api.makeProjectPublic).toHaveBeenCalledTimes(1);
});

test("Make private says that it is at work, and after a lost answer the page asks how it is", async () => {
  const { onChanged } = show(open);
  let fail = (_: Error) => {};
  vi.mocked(api.makeProjectPrivate).mockReturnValue(new Promise((_, reject) => { fail = reject; }));
  await press(screen, "Make private");
  screen.getByText("Making it private.");
  await act(async () => fail(new api.ApiError("offline", "The app is not running.", 0)));
  expect(screen.queryByText("Making it private.")).toBeNull();
  expect(screen.getByRole("alert").textContent).toBe("The app is not running.");
  expect(onChanged).toHaveBeenCalledTimes(1);
});

// -- what was released before

test("files and lines that were released before are named, as they may leave again at once", async () => {
  vi.mocked(api.getLeaving).mockResolvedValue(leaving([held("a.md", { released: true }), held("b.md")]));
  vi.mocked(api.getNotes).mockResolvedValue(notePage([noteLine("n", { mark: "cloud", text: "Plant in May" }), noteLine("o")]));
  show();
  await press(screen, "Make public");
  dialog().getByText("From before, 1 file and 1 line of the notes may leave again at once:");
  expect(within(dialog().getByRole("list", { name: "May leave again" })).getAllByRole("listitem").map(({ textContent }) => textContent)).toEqual(
    ["notes/a.md", "Plant in May"]);
});

test("without any it says so", async () => {
  show();
  await press(screen, "Make public");
  dialog().getByText("No file was released before, and no line of the notes may leave yet.");
});

test("while it looks, and when that fails, it says that there can be some", async () => {
  let fail = (_: Error) => {};
  vi.mocked(api.getLeaving).mockReturnValue(new Promise((_, reject) => { fail = reject; }));
  show();
  await press(screen, "Make public");
  expect(dialog().getByText(/Files and lines that could leave before may leave again at once/).textContent).toMatch(/Looking for them/);
  await act(async () => fail(new api.ApiError("failed", "Something went wrong.", 500)));
  expect(dialog().getByText(/Files and lines that could leave before may leave again at once/).textContent).toMatch(/could not look/);
});

test("the dialog does not say that what was released before stays", async () => {
  vi.mocked(api.getLeaving).mockResolvedValue(leaving([held("a.md", { released: true })], { more_released: 20 }));
  show();
  await press(screen, "Make public");
  dialog().getByText("From before, at least 1 file may leave again at once:");
  const stays = within(dialog().getByRole("list", { name: "What stays on this PC" })).getAllByRole("listitem").map(({ textContent }) => textContent!);
  for (const line of stays.filter((text) => /files|lines/i.test(text))) expect(line).toMatch(/unless you released/);
});
