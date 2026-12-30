import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { gemma, model, qwen, status } from "./fixtures";
import { ModelBar } from "./ModelBar";
import type { Status } from "./types";

afterEach(cleanup);

function show(changes: Partial<Status> = {}, selected: string | null = "qwen") {
  const onPick = vi.fn();
  const onFree = vi.fn();
  render(<ModelBar status={status(changes)} selected={selected} onPick={onPick} onFree={onFree} />);
  return { onPick, onFree };
}

const card = (label: string) => screen.getByRole<HTMLButtonElement>("button", { name: new RegExp(`^${label}`) });
const description = (element: HTMLElement) =>
  document.getElementById(element.getAttribute("aria-describedby")!)!.textContent;

test("a loaded model and the time to switch to another", () => {
  show();
  within(card("Qwen3.5 9B")).getByText("Loaded and ready");
  within(card("Qwen3.5 9B")).getByText("Leans research, coding");
  within(card("Gemma 4 E4B")).getByText("About 14 seconds to switch");
  expect(card("Qwen3.5 9B").getAttribute("aria-pressed")).toBe("true");
  expect(card("Gemma 4 E4B").getAttribute("aria-pressed")).toBe("false");
});

test("nothing loaded", () => {
  show({ models: [gemma, { ...qwen, state: "off" }] });
  within(card("Qwen3.5 9B")).getByText("Loads when you send");
  within(card("Gemma 4 E4B")).getByText("Loads when you send");
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Free the graphics card" }).disabled).toBe(true);
});

const loading = (seconds: number | null, estimate_s: number | null = 16.6): Partial<Status> => ({
  models: [gemma, { ...qwen, state: "loading", estimate_s }], loading: "qwen", loading_for_s: seconds });

test("a loading model fills its bar over the estimate", () => {
  show(loading(8.3));
  within(card("Qwen3.5 9B")).getByText("Loading, usually about 17 seconds");
  expect(screen.getByRole("progressbar", { name: "Loading Qwen3.5 9B" }).getAttribute("aria-valuenow")).toBe("50");
});

test("the loading bar holds at 95%", () => {
  show(loading(60));
  expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("95");
});

test("a model that was never timed shows no made-up number", () => {
  show(loading(5, null));
  within(card("Qwen3.5 9B")).getByText("Loading, not timed yet");
  expect(screen.queryByRole("progressbar")).toBeNull();
  cleanup();
  show({ models: [{ ...gemma, estimate_s: null }, qwen] });
  within(card("Gemma 4 E4B")).getByText("Switch not timed yet");
});

test("other models wait for a load, and say why", () => {
  const { onPick } = show(loading(5));
  within(card("Gemma 4 E4B")).getByText("Off until Qwen3.5 9B has loaded");
  fireEvent.click(card("Gemma 4 E4B"));
  expect(onPick).not.toHaveBeenCalled();
});

test("picking calls onPick once", () => {
  const { onPick } = show();
  fireEvent.click(card("Gemma 4 E4B"));
  expect(onPick.mock.calls).toEqual([["gemma"]]);
});

test("other models are off during a reply, and say why", () => {
  const { onPick } = show({ running: { message_id: "m", chat_id: "c" } });
  expect(card("Gemma 4 E4B").disabled).toBe(true);
  expect(card("Qwen3.5 9B").disabled).toBe(false);
  within(card("Gemma 4 E4B")).getByText("Off until this answer ends");
  fireEvent.click(card("Gemma 4 E4B"));
  expect(onPick).not.toHaveBeenCalled();
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Free the graphics card" }).disabled).toBe(true);
});

test("during a reply the model at work keeps its own state, whatever is selected here", () => {
  const running = { message_id: "m", chat_id: "c" };
  show({ running }, "gemma"); // another tab asked Qwen
  within(card("Qwen3.5 9B")).getByText("Loaded and ready");
  within(card("Gemma 4 E4B")).getByText("Off until this answer ends");
  cleanup();
  show({ ...loading(5), running }, "gemma");
  within(card("Qwen3.5 9B")).getByText("Loading, usually about 17 seconds");
  within(card("Gemma 4 E4B")).getByText("Off until this answer ends");
  expect(screen.queryByText(/to switch$/)).toBeNull();
});

test("an untested role says so, and the note describes the button", () => {
  show({ models: [{ ...gemma, basis: "untested" }, { ...qwen, leans: [], basis: "untested" }] });
  within(card("Gemma 4 E4B")).getByText("Leans quick chat, coordinator (untested)");
  within(card("Qwen3.5 9B")).getByText("No role yet (untested)");
  expect(description(card("Gemma 4 E4B"))).toBe("About Gemma 4 E4B");
});

const four = [
  model("a", "Model A", { last_used: "2026-12-01T10:00:00+00:00" }),
  model("b", "Model B"),
  model("c", "Model C", { last_used: "2026-12-30T10:00:00+00:00" }),
  model("d", "Model D", { state: "ready" }),
];

test("four models show three and More models", () => {
  const { onPick } = show({ models: four }, "d");
  for (const label of ["Model A", "Model C", "Model D"]) card(label);
  expect(screen.queryByText("Model B")).toBeNull();
  const more = screen.getByRole("button", { name: "More models" });
  expect(more.getAttribute("aria-expanded")).toBe("false");
  fireEvent.click(more);
  expect(more.getAttribute("aria-expanded")).toBe("true");
  expect(more.nextElementSibling!.id).toBe(more.getAttribute("aria-controls")); // right after its button
  expect(more.parentElement!.lastElementChild).toBe(more.nextElementSibling);
  fireEvent.click(card("Model B"));
  expect(onPick.mock.calls).toEqual([["b"]]);
  expect(more.getAttribute("aria-expanded")).toBe("false");
});

test("the selected model is always in the bar", () => {
  show({ models: four }, "b");
  for (const label of ["Model B", "Model C", "Model D"]) card(label);
  expect(screen.queryByText("Model A")).toBeNull();
});

test("a missing model is listed under More models with its reason", () => {
  show({ missing: [{ id: "x", label: "Phi 5", reason: "model file not found" }] });
  expect(screen.queryByText("Phi 5")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "More models" }));
  screen.getByText("Phi 5");
  screen.getByText("Not available: model file not found");
});

test("two models and none missing need no More models", () => {
  show();
  expect(screen.queryByRole("button", { name: "More models" })).toBeNull();
});

test("the memory block", () => {
  const { onFree } = show();
  screen.getByText("Graphics memory: 7.8 of 12 GB");
  screen.getByRole("img", { name: "65 percent used" });
  screen.getByText("Unloads after 15 idle minutes");
  fireEvent.click(screen.getByRole("button", { name: "Free the graphics card" }));
  expect(onFree).toHaveBeenCalledTimes(1);
});

test("no GPU numbers", () => {
  show({ gpu: null });
  screen.getByText("Graphics memory: not available");
  expect(screen.queryByRole("img")).toBeNull();
});

test("no models at all", () => {
  show({ models: [] }, null);
  screen.getByText("No models are installed.");
});
