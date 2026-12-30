import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { ChatList } from "./ChatList";
import { chat } from "./fixtures";
import type { Chat } from "./types";

afterEach(cleanup);

function show(chats: Chat[] | null, current: string | null = null) {
  const calls = { onOpen: vi.fn(), onNew: vi.fn(), onRename: vi.fn(), onDelete: vi.fn() };
  render(<ChatList chats={chats} current={current} {...calls} />);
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
