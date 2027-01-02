/* Letting Gemini read a chat that was private. */
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { fakeDialogs, message, openChat, question } from "./fixtures";
import { ReadChat } from "./ReadChat";

vi.mock("./api", async (original) => ({ ApiError: (await original<typeof api>()).ApiError, getChat: vi.fn(), makeChatPublic: vi.fn() }));

const onClosed = vi.fn();
const onChanged = vi.fn();
const messages = [question("q1", null), message("a1", "q1"), message("a2", "q1")];
let now = 0;
beforeEach(() => {
  fakeDialogs();
  now = 10_000;
  vi.spyOn(performance, "now").mockImplementation(() => now);
  vi.mocked(api.getChat).mockResolvedValue(openChat(messages));
  vi.mocked(api.makeChatPublic).mockResolvedValue(openChat(messages));
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.resetAllMocks();
});
const show = async () => { render(<ReadChat id="1" onChanged={onChanged} onClosed={onClosed} />); await act(async () => {}); };
const press = async (name: string) => {
  now += 1_000;
  await act(async () => { fireEvent.click(screen.getByRole("button", { name })); });
};

test("it says that the whole chat may be sent, with the focus on Cancel, and sends how many messages that was", async () => {
  await show();
  const text = screen.getByRole("dialog", { name: "Let Gemini read this chat?" }).textContent;
  expect(text).toMatch(/First/);
  expect(text).toMatch(/The whole chat may then be sent to Google: 3 messages, with every version/);
  expect(text).toMatch(/files and notes that stay on this PC/);
  expect(text).toMatch(/cannot be called back/);
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Cancel" }));
  expect(api.makeChatPublic).not.toHaveBeenCalled();
  await press("Let Gemini read it");
  expect(vi.mocked(api.makeChatPublic).mock.calls).toEqual([["1", 3]]);
  expect(onChanged).toHaveBeenCalledTimes(1);
  expect(onClosed).toHaveBeenCalledTimes(1);
});

test("a message that is still being written does not count", async () => {
  vi.mocked(api.getChat).mockResolvedValue(openChat([...messages, question("q2", "a2"), message("a3", "q2", { state: "writing" })]));
  await show();
  await press("Let Gemini read it");
  expect(api.makeChatPublic).toHaveBeenCalledWith("1", 4);
});

test("nothing can be agreed to before the chat is there, and a failed look can be tried again", async () => {
  vi.mocked(api.getChat).mockRejectedValueOnce(new api.ApiError("failed", "Try again.", 500));
  await show();
  expect(screen.getByRole("alert").textContent).toBe("Try again.");
  await press("Let Gemini read it");
  expect(api.makeChatPublic).not.toHaveBeenCalled();
  await press("Look again");
  await press("Let Gemini read it");
  expect(api.makeChatPublic).toHaveBeenCalledWith("1", 3);
});

test("a chat that was changed meanwhile is read again, and has to be agreed to again", async () => {
  await show();
  vi.mocked(api.makeChatPublic).mockRejectedValueOnce(new api.ApiError("chat_changed", "This chat was changed meanwhile. Read it again first.", 409));
  vi.mocked(api.getChat).mockResolvedValue(openChat([...messages, question("q2", "a2")]));
  await press("Let Gemini read it");
  expect(screen.getByRole("alert").textContent).toMatch(/changed meanwhile/);
  screen.getByText(/Google: 4 messages/);
  fireEvent.click(screen.getByRole("button", { name: "Let Gemini read it" })); // the second click of a double one
  expect(api.makeChatPublic).toHaveBeenCalledTimes(1);
  await press("Let Gemini read it");
  expect(vi.mocked(api.makeChatPublic).mock.lastCall).toEqual(["1", 4]);
});

test("another refusal is shown and the dialog stays", async () => {
  await show();
  vi.mocked(api.makeChatPublic).mockRejectedValueOnce(new api.ApiError("busy", "This chat is still answering. Wait for it, or stop it.", 409));
  await press("Let Gemini read it");
  expect(screen.getByRole("alert").textContent).toMatch(/still answering/);
  expect(onClosed).not.toHaveBeenCalled();
});

test("after a lost answer it says that the chat may be public, and the page asks how it is", async () => {
  await show();
  vi.mocked(api.makeChatPublic).mockRejectedValueOnce(new api.ApiError("offline", "The app is not running.", 0));
  await press("Let Gemini read it");
  expect(screen.getByRole("alert").textContent).toBe("The app is not running. Gemini may be able to read the chat all the same.");
  expect(onChanged).toHaveBeenCalledTimes(1);
  vi.mocked(api.makeChatPublic).mockRejectedValueOnce(new api.ApiError("failed", "Something went wrong.", 500));
  await press("Let Gemini read it");
  expect(screen.getByRole("alert").textContent).toBe("Something went wrong.");
  expect(onChanged).toHaveBeenCalledTimes(2);
});

test("that the whole chat may be sent is said to a screen reader once it is known", async () => {
  let arrive = (_: ReturnType<typeof openChat>) => {};
  vi.mocked(api.getChat).mockReturnValueOnce(new Promise((resolve) => { arrive = resolve; }));
  await show();
  const status = screen.getByRole("status");
  expect(status.textContent).toBe("Opening the chat.");
  await act(async () => arrive(openChat(messages)));
  expect(screen.getByRole("status")).toBe(status); // the same one, or nothing is read out
  expect(status.textContent).toMatch(/The whole chat may then be sent to Google: 3 messages.*files and notes that stay/);
});
