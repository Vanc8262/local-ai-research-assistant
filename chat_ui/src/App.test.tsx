import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { App } from "./App";
import { chat, gemma, qwen, status } from "./fixtures";
import type { OpenChat, Status } from "./types";

vi.mock("./api", async (original) => {
  const real = await original<typeof api>();
  return { ApiError: real.ApiError, getStatus: vi.fn(), listChats: vi.fn(), createChat: vi.fn(),
    updateChat: vi.fn(), deleteChat: vi.fn(), loadModel: vi.fn(), freeModel: vi.fn() };
});

let now: Status;

beforeEach(() => {
  vi.useFakeTimers();
  history.replaceState(null, "", "/");
  now = status();
  vi.mocked(api.getStatus).mockImplementation(async () => now);
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First"), chat("2", "Second")]);
  vi.mocked(api.createChat).mockResolvedValue({ id: "3" } as OpenChat);
});

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const press = async (name: string | RegExp, inside: HTMLElement = document.body) => {
  fireEvent.click(within(inside).getByRole("button", { name }));
  await wait();
};
const pressed = () => screen.getByRole("button", { pressed: true }).textContent;

async function open() {
  render(<App />);
  await wait();
}

test("starts on the loaded model, else the default one", async () => {
  await open();
  expect(pressed()).toContain("Qwen3.5 9B");
  cleanup();
  now = status({ models: [gemma, { ...qwen, state: "off" }] });
  await open();
  expect(pressed()).toContain("Gemma 4 E4B");
});

test("the selection stays when the model is unloaded", async () => {
  await open();
  now = status({ models: [gemma, { ...qwen, state: "off" }] });
  await wait(10_000);
  screen.getAllByText("Loads when you send");
  expect(pressed()).toContain("Qwen3.5 9B");
});

test("picking a model selects it and starts loading it once", async () => {
  await open();
  await press(/^Gemma/);
  expect(vi.mocked(api.loadModel).mock.calls).toEqual([["gemma"]]);
  expect(pressed()).toContain("Gemma 4 E4B");
});

test("picking the loaded model loads nothing", async () => {
  await open();
  await press(/^Qwen/);
  expect(api.loadModel).not.toHaveBeenCalled();
});

test("asks every 10 seconds when idle and every second while loading", async () => {
  await open();
  const asked = () => vi.mocked(api.getStatus).mock.calls.length;
  let before = asked();
  await wait(9_000);
  expect(asked()).toBe(before);
  now = status({ models: [gemma, { ...qwen, state: "loading" }], loading: "qwen", loading_for_s: 1 });
  await wait(1_000);
  before = asked();
  await wait(3_000);
  expect(asked()).toBe(before + 3);
});

test("shows a refusal, and why a load failed", async () => {
  await open();
  vi.mocked(api.loadModel).mockRejectedValueOnce(new api.ApiError("busy", "Qwen3.5 9B is still loading.", 409));
  await press(/^Gemma/);
  expect(screen.getByRole("alert").textContent).toBe("Qwen3.5 9B is still loading.");
  cleanup();
  now = status({ last_error: { code: "load", message: "Gemma did not start." } });
  await open();
  expect(screen.getByRole("alert").textContent).toBe("Gemma did not start.");
});

test("a stopped app is one message, not a model shown as ready", async () => {
  await open();
  const offline = new api.ApiError("offline", "The app is not running.", 0);
  vi.mocked(api.getStatus).mockRejectedValue(offline);
  vi.mocked(api.listChats).mockRejectedValue(offline);
  await wait(10_000);
  expect(screen.getAllByText("The app is not running.")).toHaveLength(1);
  expect(screen.queryByText("Loaded and ready")).toBeNull();
});

test("the open chat is in the address and comes back after a refresh", async () => {
  await open();
  screen.getByText("Pick a chat, or start a new one.");
  await press("Second");
  expect(location.hash).toBe("#/chat/2");
  cleanup();
  await open();
  screen.getByRole("heading", { name: "Second" });
});

test("a chat that is gone shows the empty page", async () => {
  location.hash = "#/chat/gone";
  await open();
  screen.getByText("Pick a chat, or start a new one.");
});

test("a new chat opens", async () => {
  await open();
  vi.mocked(api.listChats).mockResolvedValue([chat("3", "New chat")]);
  await press("New chat", screen.getByRole("main"));
  expect(api.createChat).toHaveBeenCalledTimes(1);
  expect(location.hash).toBe("#/chat/3");
});

test("deleting the open chat closes it", async () => {
  location.hash = "#/chat/2";
  await open();
  await press("Options for Second");
  await press("Delete");
  vi.mocked(api.listChats).mockResolvedValue([chat("1", "First")]);
  await press("Delete");
  expect(vi.mocked(api.deleteChat).mock.calls).toEqual([["2"]]);
  expect(location.hash).toBe("");
  screen.getByText("Pick a chat, or start a new one.");
});
