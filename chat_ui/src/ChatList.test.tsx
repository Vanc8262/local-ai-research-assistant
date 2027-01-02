import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { ChatList } from "./ChatList";
import { chat, project } from "./fixtures";
import type { Chat, Project } from "./types";

afterEach(cleanup);

function show(chats: Chat[] | null, current: string | null = null, projects: Project[] | null = [], projectsFailed = false) {
  const calls = { onOpen: vi.fn(), onNew: vi.fn(), onRename: vi.fn(), onDelete: vi.fn(), onMove: vi.fn(), onLetRead: vi.fn(), onKeep: vi.fn() };
  render(<ChatList chats={chats} projects={projects} projectsFailed={projectsFailed} current={current} {...calls} />);
  return calls;
}

const press = (name: string) => fireEvent.click(screen.getByRole("button", { name }));

test("opens a chat and marks the open one", () => {
  const { onOpen } = show([chat("1", "First"), chat("2", "Second")], "2");
  press("First");
  expect(onOpen.mock.calls).toEqual([["1"]]);
  expect(screen.getByRole("button", { name: "Second" }).getAttribute("aria-current")).toBe("page");
  expect(screen.getByRole("button", { name: "First" }).getAttribute("aria-current")).toBeNull();
});

test("starts a new chat", () => {
  const { onNew } = show([]);
  screen.getByText("No chats yet.");
  const plus = screen.getByRole("button", { name: "New chat" });
  expect(plus.title).toBe("New chat");
  expect(plus.previousElementSibling).toBe(screen.getByRole("heading", { name: "Chats" }));
  fireEvent.click(plus);
  expect(onNew).toHaveBeenCalledTimes(1);
});

test("a list that has not arrived is not called empty", () => {
  show(null);
  expect(screen.queryByText("No chats yet.")).toBeNull();
});

test("a title with HTML in it shows as text", () => {
  show([chat("1", "<b>x</b>")]);
  screen.getByText("<b>x</b>");
  expect(document.querySelector("b")).toBeNull();
});

test("says which chat is being answered", () => {
  show([chat("1", "First", { running: true })]);
  screen.getByRole("button", { name: "First Answering" });
});

test("deleting asks in the page first", () => {
  const confirm = vi.spyOn(window, "confirm");
  const { onDelete } = show([chat("1", "First")]);
  press("Options for First");
  press("Delete");
  screen.getByText("Delete this chat? This can't be undone.");
  expect(onDelete).not.toHaveBeenCalled();
  press("Cancel");
  expect(screen.queryByText("Delete this chat? This can't be undone.")).toBeNull();
  press("Options for First");
  press("Delete");
  press("Delete");
  expect(onDelete.mock.calls).toEqual([["1"]]);
  expect(confirm).not.toHaveBeenCalled();
});

test("renames with the trimmed text", () => {
  const { onRename } = show([chat("1", "First")]);
  press("Options for First");
  press("Rename");
  const box = screen.getByLabelText<HTMLInputElement>("Chat name");
  expect(box.value).toBe("First");
  expect(document.activeElement).toBe(box);
  fireEvent.change(box, { target: { value: "  Better name " } });
  press("Save");
  expect(onRename.mock.calls).toEqual([["1", "Better name"]]);
});

test("Escape or an unchanged or blank name renames nothing", () => {
  const { onRename } = show([chat("1", "First")]);
  for (const value of ["First", "   "]) {
    press("Options for First");
    press("Rename");
    fireEvent.change(screen.getByLabelText("Chat name"), { target: { value } });
    press("Save");
  }
  press("Options for First");
  press("Rename");
  fireEvent.keyDown(screen.getByLabelText("Chat name"), { key: "Escape" });
  expect(screen.queryByLabelText("Chat name")).toBeNull();
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Options for First" }));
  expect(onRename).not.toHaveBeenCalled();
});

// -- projects

test("lists only the chats without a project", () => {
  show([chat("1", "First"), chat("2", "Second", { project_id: "p" })], null, [project("p", "Garden")]);
  screen.getByRole("button", { name: "First" });
  expect(screen.queryByRole("button", { name: "Second" })).toBeNull();
  cleanup();
  show([chat("2", "Second", { project_id: "p" })], null, [project("p", "Garden")]);
  screen.getByText("No chats yet.");
});

test("a chat's options move it to a project", () => {
  const { onMove } = show([chat("1", "First")], null, [project("p", "Garden"), project("q", "House")]);
  press("Options for First");
  press("Move to project");
  const list = screen.getByRole("group", { name: "Move First to" });
  expect(within(list).getAllByRole("button").map(({ textContent }) => textContent)).toEqual(["No project", "Garden", "House", "Cancel"]);
  expect(within(list).getByRole("button", { name: "No project" }).getAttribute("aria-pressed")).toBe("true");
  expect(list.contains(document.activeElement)).toBe(true);
  press("House");
  expect(onMove.mock.calls).toEqual([["1", "q"]]);
  expect(screen.queryByRole("group", { name: "Move First to" })).toBeNull();
});

test("choosing the place a chat has already, Cancel and Escape move nothing", () => {
  const { onMove } = show([chat("1", "First")], null, [project("p", "Garden")]);
  for (const name of ["No project", "Cancel"]) {
    press("Options for First");
    press("Move to project");
    press(name);
    expect(document.activeElement).toBe(screen.getByRole("button", { name: "Options for First" }));
  }
  press("Options for First");
  press("Move to project");
  fireEvent.keyDown(document.activeElement!, { key: "Escape" });
  expect(screen.queryByRole("button", { name: "Garden" })).toBeNull();
  expect(onMove).not.toHaveBeenCalled();
});

test("with no projects there is nothing to move a chat to", () => {
  show([chat("1", "First")]);
  press("Options for First");
  expect(screen.queryByRole("button", { name: "Move to project" })).toBeNull();
});

test("a chat whose project is not in the list is among the chats, once that list has arrived or failed", () => {
  const chats = [chat("2", "Second", { project_id: "gone" })];
  show(chats, null, null);
  expect(screen.queryByRole("button", { name: "Second" })).toBeNull();
  cleanup();
  show(chats, null, null, true);
  screen.getByRole("button", { name: "Second" });
  cleanup();
  show(chats, null, [project("p", "Garden")]);
  screen.getByRole("button", { name: "Second" });
  press("Options for Second");
  press("Move to project");
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "No project" }));
});
