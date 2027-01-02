/* What the page says about the models: the dropdown in the message box, the line under it, a model that is being
   added, and the panel at the side. */
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { createRef } from "react";
import { afterEach, expect, test, vi } from "vitest";
import { AddingNotice } from "./AddingNotice";
import { adding, choose, gemma, qwen, status } from "./fixtures";
import { ModelPanel } from "./ModelPanel";
import { ModelPicker } from "./ModelPicker";
import { ModelState } from "./ModelState";
import type { Status } from "./types";

afterEach(cleanup);

function show(changes: Partial<Status> = {}, selected: string | null = "qwen") {
  const calls = { onPick: vi.fn(), onFree: vi.fn(), onAdd: vi.fn(), onCancelAdding: vi.fn(), onDismissAdding: vi.fn() };
  const parts = (more: Partial<Status>, offline = false) => {
    const known = status(more);
    const now = offline ? null : known;
    return (
      <>
        {now?.adding && <AddingNotice adding={now.adding} onCancel={calls.onCancelAdding} onDismiss={calls.onDismissAdding} />}
        <ModelPicker status={known} offline={offline} selected={selected} addButton={createRef()} onPick={calls.onPick} onAdd={calls.onAdd} />
        <ModelState status={now} offline={offline} selected={selected} />
        <ModelPanel model={known.models.find(({ id }) => id === selected)} status={now} onFree={calls.onFree} />
      </>
    );
  };
  const { rerender } = render(parts(changes));
  return { ...calls, again: (more: Partial<Status>, offline?: boolean) => rerender(parts(more, offline)) };
}

const select = () => screen.getByRole<HTMLSelectElement>("combobox", { name: "Model" });
const about = () => select().getAttribute("aria-describedby")!.split(" ").map((id) => document.getElementById(id)?.textContent)
  .filter(Boolean).join(". ");
const off = { models: [gemma, { ...qwen, state: "off" as const }] };
const loading = (seconds: number | null, estimate_s: number | null = 16.6): Partial<Status> => ({
  models: [gemma, { ...qwen, state: "loading", estimate_s }], loading: "qwen", loading_for_s: seconds });
const running = { message_id: "m", chat_id: "c", model: "qwen" };

test("the dropdown lists the installed models by name, after an empty first choice", () => {
  const { onPick } = show(off, null);
  expect([...select().options].map(({ text, value }) => [text, value])).toEqual(
    [["Choose a model", ""], ["Gemma 4 E4B", "gemma"], ["Qwen3.5 9B", "qwen"]]);
  expect(select().value).toBe("");
  expect(about()).toBe("No model loads until you choose one.");
  choose("gemma");
  expect(onPick.mock.calls).toEqual([["gemma"]]);
});

test("a missing model is listed, but off and with its reason", () => {
  show({ missing: [{ id: "x", label: "Phi 5", reason: "model file not found" }] });
  const option = screen.getByRole<HTMLOptionElement>("option", { name: "Phi 5 (not available: model file not found)" });
  expect(option.disabled).toBe(true);
});

test("the chosen model's role, state and note", () => {
  show();
  screen.getByText("Leans research, coding");
  screen.getByText("Loaded and ready");
  screen.getByText("About Qwen3.5 9B");
  expect(about()).toBe("Leans research, coding. Loaded and ready");
});

test("while the app cannot be reached the choice stays, off, and nothing is said that may not be true any more", () => {
  const { again, onPick } = show();
  select().focus();
  choose("gemma");
  again({}, true);
  expect([select().disabled, select().value]).toEqual([true, "qwen"]);
  expect(about()).toBe("Leans research, coding");
  expect(screen.queryByText(/Graphics memory/)).toBeNull();
  select().blur(); // as a browser does when it is switched off
  again({});
  expect(document.activeElement).toBe(select());
  expect(onPick).toHaveBeenCalledTimes(1);
});

test("an untested role says so", () => {
  show({ models: [gemma, { ...qwen, leans: [], basis: "untested" }] });
  screen.getByText("No role yet (untested)");
});

test("a chosen model that is not loaded", () => {
  show(off);
  screen.getByText("Loads when you send");
  cleanup();
  show({}, "gemma"); // another window loaded Qwen
  screen.getByText("Qwen3.5 9B is loaded. Switching takes about 14 seconds");
  cleanup();
  show({ models: [{ ...gemma, estimate_s: null }, qwen] }, "gemma");
  screen.getByText("Qwen3.5 9B is loaded. Switching is not timed yet");
});

test("a loading model fills its bar over the estimate, and holds at 95%", () => {
  const { again } = show(loading(8.3));
  screen.getByText("Loading, usually about 17 seconds");
  const bar = screen.getByRole("progressbar", { name: "Loading Qwen3.5 9B" });
  expect(bar.getAttribute("aria-valuenow")).toBe("50");
  again(loading(60));
  expect(bar.getAttribute("aria-valuenow")).toBe("95");
});

test("a model that was never timed shows no made-up number", () => {
  show(loading(5, null));
  screen.getByText("Loading, not timed yet");
  expect(screen.queryByRole("progressbar")).toBeNull();
});

test.each<[string, Partial<Status>, string | null, string]>([
  ["its own load", loading(5), "qwen", "Loading, usually about 17 seconds"],
  ["another load", loading(5), "gemma", "Off until Qwen3.5 9B has loaded"],
  ["its own answer", { running }, "qwen", "Answering. You can switch when it ends"],
  ["another model's answer", { running }, "gemma", "Qwen3.5 9B is answering. You can switch when it ends"],
  ["an answer that is still loading", { ...loading(5), running }, "qwen", "Loading, usually about 17 seconds"],
  ["an answer that has not begun", { ...off, running }, "qwen", "Answering. You can switch when it ends"],
  ["a new model being put in the list", { ...off, adding: adding({ state: "starting" }) }, null,
    "Off until Gemma 3 12B is in the list"],
])("the dropdown is off during %s, still shows the choice, and says why", (_name, changes, selected, why) => {
  show(changes, selected);
  expect(select().disabled).toBe(true);
  expect(select().value).toBe(selected ?? "");
  screen.getByText(why);
});

test("a list that is open closes when the dropdown goes off, and stays open until then", () => {
  const { again } = show(off, null);
  const before = select();
  again({ ...off, revision: 9 });
  expect(select()).toBe(before);
  again(loading(1)); // from another window. No browser can be told to close the list: only a new dropdown has it closed
  expect(before.isConnected).toBe(false);
  expect(select().disabled).toBe(true);
});

test("the dropdown is on while a model downloads", () => {
  show({ adding: adding() });
  expect(select().disabled).toBe(false);
});

/** What a browser would do with a key on the dropdown, and whether the page opened the list for it. */
function key(name: string, more = {}) {
  const showPicker = vi.fn();
  select().showPicker = showPicker;
  const left = fireEvent.keyDown(select(), { key: name, ...more });
  return { opened: showPicker.mock.calls.length === 1, left };
}

test.each(["ArrowDown", "ArrowUp", "ArrowLeft", "ArrowRight", "Home", "End", "PageUp", "PageDown", "g", "3"])(
  "%s on the closed dropdown opens the list and chooses nothing", (name) => {
    const { onPick } = show(off, null);
    expect(key(name)).toEqual({ opened: true, left: false });
    expect(onPick).not.toHaveBeenCalled();
  });

test.each([["Tab", {}], [" ", {}], ["Enter", {}], ["Escape", {}], ["Shift", {}], ["r", { ctrlKey: true }], ["ArrowDown", { altKey: true }]])(
  "%s %o on the dropdown is left to the browser", (name, more) => {
    show(off, null);
    expect(key(name, more)).toEqual({ opened: false, left: true });
  });

test("a key inside the open list is left to the browser", () => {
  show(off, null);
  select().showPicker = vi.fn();
  expect(fireEvent.keyDown(screen.getByRole("option", { name: "Qwen3.5 9B" }), { key: "ArrowDown" })).toBe(true);
  expect(select().showPicker).not.toHaveBeenCalled();
});

test("where the page cannot open the list, a key still chooses nothing", () => {
  const { onPick } = show(off, null);
  expect(fireEvent.keyDown(select(), { key: "ArrowDown" })).toBe(false); // jsdom has no showPicker
  select().showPicker = () => { throw new DOMException("No.", "NotAllowedError"); };
  expect(fireEvent.keyDown(select(), { key: "ArrowDown" })).toBe(false);
  expect(onPick).not.toHaveBeenCalled();
});

test("the keyboard is back at the dropdown after the load it started", () => {
  const { again } = show(off);
  select().focus();
  choose("qwen");
  again(loading(1));
  select().blur(); // as a browser does when it is switched off
  again({});
  expect(document.activeElement).toBe(select());
  again(loading(1));
  select().blur();
  again({}); // a load that was not started there
  expect(document.activeElement).toBe(document.body);
});

test("no models at all", () => {
  show({ models: [] }, null);
  screen.getByText("No models are installed. Add one to start.");
});

// -- adding

test("Add model opens the dialog", () => {
  const { onAdd } = show();
  fireEvent.click(screen.getByRole("button", { name: "Add model" }));
  expect(onAdd).toHaveBeenCalledTimes(1);
});

test("a download shows how far it is, with Cancel", () => {
  const { onCancelAdding } = show({ adding: adding() });
  expect(screen.getByRole("status").textContent).toBe("Downloading Gemma 3 12B"); // no numbers, which would be read out each second
  screen.getByText("3.2 of 7.3 GB");
  expect(screen.getByRole("progressbar", { name: "Downloading Gemma 3 12B" }).getAttribute("aria-valuenow")).toBe("43");
  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
  expect(onCancelAdding).toHaveBeenCalledTimes(1);
});

test.each([
  [{ state: "copying" }, "Copying Gemma 3 12B"],
  [{ state: "checking" }, "Checking Gemma 3 12B"],
  [{ state: "copying", message: "Stopping." }, "Copying Gemma 3 12B. Stopping."],
  [{ state: "starting" }, "Putting Gemma 3 12B in the list"],
  [{ state: "starting", message: "Waiting for the answer or the loading model to finish." },
    "Putting Gemma 3 12B in the list. Waiting for the answer or the loading model to finish."],
  [{ state: "starting", can_cancel: false, message: "Starting the model server with the new model." },
    "Putting Gemma 3 12B in the list. Starting the model server with the new model. This step cannot be cancelled."],
  [{ state: "done", model_id: "g" }, "Gemma 3 12B is ready to choose."],
  [{ state: "failed", message: "The download of Gemma 3 12B stopped early. Try again." }, "The download of Gemma 3 12B stopped early. Try again."],
  [{ state: "failed", stored: true, message: "Gemma 3 12B is in your vault, but the model server did not start with it." },
    "Gemma 3 12B is in your vault, but the model server did not start with it."],
  [{ state: "cancelled", message: "Gemma 3 12B was cancelled. Nothing was added." }, "Gemma 3 12B was cancelled. Nothing was added."],
] as const)("the state of an add: %o", (changes, text) => {
  show({ adding: adding(changes) });
  expect(screen.getByRole("status").textContent).toBe(text);
});

test("Cancel is there while the app can still cancel, also while the add waits for an answer", () => {
  const waiting = adding({ state: "starting", message: "Waiting for the answer or the loading model to finish." });
  const { again, onCancelAdding } = show({ running, adding: waiting });
  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
  expect(onCancelAdding).toHaveBeenCalledTimes(1);
  again({ adding: { ...waiting, can_cancel: false, message: "Starting the model server with the new model." } });
  expect(screen.queryByRole("button", { name: /Cancel|Dismiss/ })).toBeNull();
  again({ adding: { ...waiting, can_cancel: false, stored: true, state: "failed", message: "It did not start." } });
  screen.getByRole("button", { name: "Dismiss" });
});

test("a model under 1 GB is counted in MB", () => {
  show({ adding: adding({ done_bytes: 12.4 * 1024 ** 2, total_bytes: 45 * 1024 ** 2 }) });
  screen.getByText("12 of 45 MB");
});

test("an add of unknown size has no made-up bar, and one that has ended can be dismissed", () => {
  const { onDismissAdding } = show({ adding: adding({ total_bytes: 0, done_bytes: 0 }) });
  expect(screen.queryByRole("progressbar")).toBeNull();
  cleanup();
  const { onDismissAdding: dismissed } = show({ adding: adding({ state: "failed", message: "No." }) });
  expect(screen.queryByRole("progressbar")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "Dismiss" }));
  expect(dismissed).toHaveBeenCalledTimes(1);
  expect(onDismissAdding).not.toHaveBeenCalled();
});

// -- memory

test("the memory block", () => {
  const { onFree } = show();
  screen.getByText("Graphics memory: 7.8 of 12 GB");
  screen.getByRole("img", { name: "65 percent used" });
  screen.getByText("Unloads after 15 idle minutes");
  fireEvent.click(screen.getByRole("button", { name: "Free the graphics card" }));
  expect(onFree).toHaveBeenCalledTimes(1);
});

test("nothing to free while nothing is loaded or an answer runs", () => {
  const free = () => screen.getByRole<HTMLButtonElement>("button", { name: "Free the graphics card" });
  show(off);
  expect(free().disabled).toBe(true);
  cleanup();
  show({ running });
  expect(free().disabled).toBe(true);
});

test("no GPU numbers", () => {
  show({ gpu: null });
  screen.getByText("Graphics memory: not available");
  expect(screen.queryByRole("img")).toBeNull();
});
