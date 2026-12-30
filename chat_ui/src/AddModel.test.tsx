import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { AddModel } from "./AddModel";
import * as api from "./api";
import { adding, fakeDialogs, status } from "./fixtures";
import type { FoundFile, HubFile, Status } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, findModels: vi.fn(), lookForModels: vi.fn() };
});

const GB = 1024 ** 3;
const onPc = (id: string, label: string, changes: Partial<FoundFile> = {}): FoundFile =>
  ({ id, label, file: `${id}.gguf`, folder: "", bytes: 7.3 * GB, license: "", fits: true, problem: "", ...changes });
const onHub = (file: string, changes: Partial<HubFile> = {}): HubFile =>
  ({ file, bytes: 5 * GB, label: "Phi 5", fits: true, problem: "", ...changes });
const REPO = "acme/Phi-5-GGUF";
const REVISION = "a".repeat(40);

beforeEach(() => {
  fakeDialogs();
  vi.mocked(api.findModels).mockResolvedValue({ models_dir: "D:\\models", files: [onPc("g", "Gemma 3 12B", { folder: "gemma" })] });
  vi.mocked(api.lookForModels).mockResolvedValue({ repo: REPO, revision: REVISION, license: "mit", files: [onHub("phi-Q4.gguf")] });
});
afterEach(() => {
  cleanup();
  vi.resetAllMocks();
});

const settle = () => act(async () => {});
const press = async (name: string | RegExp) => { fireEvent.click(screen.getByRole("button", { name })); await settle(); };
const type = (label: string, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const refusal = (message: string) => new api.ApiError("refused", message, 409);

async function show(changes: Partial<Status> = {}) {
  const onAdd = vi.fn(async (_request: api.AddRequest): Promise<api.ApiError | null> => null);
  const onClosed = vi.fn();
  const dialog = (more: Partial<Status>) => <AddModel status={status(more)} onAdd={onAdd} onClosed={onClosed} />;
  const { rerender } = render(dialog(changes));
  await settle();
  return { onAdd, onClosed, again: (more: Partial<Status>) => rerender(dialog(more)) };
}

async function look(name = REPO) {
  await press("Hugging Face");
  type("Model name or address", name);
  await press("Look");
}

test("a file on this PC: its details can be changed, and are sent", async () => {
  const { onAdd, onClosed } = await show();
  screen.getByText("7.3 GB");
  screen.getByText("gemma\\g.gguf");
  await press(/^Gemma 3 12B/);
  expect(document.activeElement).toBe(screen.getByRole("heading", { name: "Add Gemma 3 12B" }));
  expect(screen.getByLabelText<HTMLInputElement>("Reason").value).toBe("Added from the chat");
  screen.getByText("Copied into your vault. The original stays where it is.");
  type("Name", " My Gemma ");
  type("Reason", "To compare");
  type("License", "gemma");
  await press("Add to vault");
  expect(onAdd.mock.calls).toEqual([[{ source: "pc", id: "g", label: "My Gemma", why: "To compare", license: "gemma" }]]);
  expect(onClosed).toHaveBeenCalledTimes(1);
});

test("nothing is added while a field is blank, or by Enter in one", async () => {
  const { onAdd } = await show();
  await press(/^Gemma 3 12B/);
  await press("Add to vault"); // the license of this file is not known
  type("License", "   ");
  await press("Add to vault");
  expect(onAdd).not.toHaveBeenCalled();
  type("License", "gemma");
  fireEvent.keyDown(screen.getByLabelText("License"), { key: "Enter" });
  expect(screen.getByLabelText("License").closest("form")!.querySelector("[type=submit]")).toBeNull(); // so a browser does nothing with Enter either
  expect(onAdd).not.toHaveBeenCalled();
});

test("a press while the first one is under way adds nothing more, and closing is possible", async () => {
  const { onAdd, onClosed } = await show();
  onAdd.mockReturnValue(new Promise(() => {}));
  await press(/^Gemma 3 12B/);
  type("License", "gemma");
  const add = screen.getByRole("button", { name: "Add to vault" });
  fireEvent.click(add);
  fireEvent.click(add);
  await settle();
  expect(onAdd).toHaveBeenCalledTimes(1);
  await press("Close");
  expect(onClosed).toHaveBeenCalledTimes(1);
});

test("a refused add says why, keeps the details and can be tried again", async () => {
  const { onAdd, onClosed } = await show();
  onAdd.mockResolvedValueOnce(refusal("There is not enough free space."));
  await press(/^Gemma 3 12B/);
  type("Name", "Mine");
  type("License", "gemma");
  await press("Add to vault");
  expect(screen.getByRole("alert").textContent).toBe("There is not enough free space.");
  expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("Mine");
  expect(onClosed).not.toHaveBeenCalled();
  await press("Add to vault");
  expect(onAdd).toHaveBeenCalledTimes(2);
});

test("while another model is added nothing can be added, and it says so", async () => {
  await show({ adding: adding() });
  await press(/^Gemma 3 12B/);
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Add to vault" }).disabled).toBe(true);
  screen.getByText("Gemma 3 12B is being added. You can add another one after that.");
});

test("a file that is too big is warned about, and can still be added", async () => {
  vi.mocked(api.findModels).mockResolvedValue({ models_dir: "D:\\models", files: [onPc("big", "Big", { fits: false, bytes: 40 * GB, license: "mit" })] });
  const { onAdd } = await show();
  await press(/^Big/);
  screen.getByText("This model may need more than your graphics card's memory (12 GB). It may run slowly, or not load at all.");
  await press("Add to vault");
  expect(onAdd).toHaveBeenCalledTimes(1);
});

test("a card of unknown size gives no promise", async () => {
  vi.mocked(api.findModels).mockResolvedValue({ models_dir: "D:\\models", files: [onPc("x", "X", { fits: null })] });
  await show({ gpu: null });
  await press(/^X/);
  screen.getByText("Your graphics card's memory is not known, so this may not fit.");
});

test("a file that cannot be added is listed with the reason, and is no button", async () => {
  vi.mocked(api.findModels).mockResolvedValue({ models_dir: "D:\\models", files: [onPc("part", "Split", { problem: "It is split in parts." })] });
  await show();
  screen.getByText("It is split in parts.");
  expect(screen.queryByRole("button", { name: /^Split/ })).toBeNull();
});

test("loading, then nothing on this PC", async () => {
  let found = (_answer: Awaited<ReturnType<typeof api.findModels>>) => {};
  vi.mocked(api.findModels).mockReturnValue(new Promise((resolve) => { found = resolve; }));
  await show();
  screen.getByText("Looking for model files on this PC.");
  await act(async () => found({ models_dir: "D:\\models", files: [] }));
  screen.getByText("No other model files were found in D:\\models.");
});

test("a list that failed can be asked for again", async () => {
  vi.mocked(api.findModels).mockRejectedValueOnce(new api.ApiError("offline", "The app is not running.", 0));
  await show();
  expect(screen.getByRole("alert").textContent).toBe("The app is not running.");
  await press("Try again");
  expect(screen.queryByRole("alert")).toBeNull();
  screen.getByRole("button", { name: /^Gemma 3 12B/ });
});

test("Hugging Face is asked only after a press, and the pinned version is what is added", async () => {
  const { onAdd } = await show();
  await press("Hugging Face");
  type("Model name or address", `  ${REPO} `);
  expect(api.lookForModels).not.toHaveBeenCalled();
  await press("Look");
  expect(vi.mocked(api.lookForModels).mock.calls).toEqual([[REPO]]);
  await press(/^Phi 5/);
  expect(screen.queryByLabelText("License")).toBeNull(); // it comes from the page there
  const summary = within(screen.getByRole("group", { name: "What will be added" }));
  for (const text of ["phi-Q4.gguf", "5 GB", "mit", "Downloaded into your vault from huggingface.co."]) summary.getByText(text);
  await press("Add to vault");
  expect(onAdd.mock.calls).toEqual([[{ source: "hub", repo: REPO, revision: REVISION, file: "phi-Q4.gguf", label: "Phi 5",
    why: "Added from the chat" }]]);
});

test("Enter in the name looks too, once at a time, and a blank name does nothing", async () => {
  vi.mocked(api.lookForModels).mockReturnValue(new Promise(() => {}));
  await show();
  await press("Hugging Face");
  const form = screen.getByLabelText("Model name or address").closest("form")!;
  fireEvent.submit(form);
  expect(api.lookForModels).not.toHaveBeenCalled();
  type("Model name or address", REPO);
  fireEvent.submit(form);
  fireEvent.submit(form);
  await settle();
  expect(api.lookForModels).toHaveBeenCalledTimes(1);
  screen.getByText("Looking on huggingface.co.");
});

test("a refused look says why in place of the old list, and an empty one too", async () => {
  await show();
  await look();
  vi.mocked(api.lookForModels).mockRejectedValueOnce(refusal("There is no such model."));
  await press("Look");
  expect(screen.getByRole("alert").textContent).toBe("There is no such model.");
  expect(screen.queryByRole("button", { name: /^Phi 5/ })).toBeNull();
  vi.mocked(api.lookForModels).mockResolvedValue({ repo: REPO, revision: REVISION, license: "", files: [] });
  await press("Look");
  screen.getByText(`No GGUF files were found in ${REPO}.`);
});

test("Back returns to the list, at the file that was picked", async () => {
  await show();
  await look();
  await press(/^Phi 5/);
  await press("Back");
  expect(document.activeElement).toBe(screen.getByRole("button", { name: /^Phi 5/ }));
  expect(screen.getByLabelText<HTMLInputElement>("Model name or address").value).toBe(REPO);
  expect(api.lookForModels).toHaveBeenCalledTimes(1);
});

test("Back keeps what was typed for that file, and for no other", async () => {
  vi.mocked(api.findModels).mockResolvedValue({ models_dir: "D:\\models", files: [onPc("g", "Gemma 3 12B"), onPc("p", "Phi 5")] });
  await show();
  const values = () => ["Name", "Reason", "License"].map((label) => screen.getByLabelText<HTMLInputElement>(label).value);
  await press(/^Gemma 3 12B/);
  type("Name", "Mine");
  type("Reason", "To compare");
  type("License", "gemma");
  await press("Back");
  await press(/^Phi 5/);
  expect(values()).toEqual(["Phi 5", "Added from the chat", ""]);
  await press("Back");
  await press(/^Gemma 3 12B/);
  expect(values()).toEqual(["Mine", "To compare", "gemma"]);
});

test("a refusal because of another add goes away once that has ended, and any other one stays", async () => {
  const { onAdd, again } = await show();
  await press(/^Gemma 3 12B/);
  type("License", "gemma");
  onAdd.mockResolvedValueOnce(new api.ApiError("adding", "Phi 5 is still being added.", 409));
  await press("Add to vault");
  again({ adding: adding({ label: "Phi 5" }) });
  expect(screen.getByRole("alert").textContent).toBe("Phi 5 is still being added.");
  again({ adding: adding({ label: "Phi 5", state: "cancelled" }) });
  expect(screen.queryByRole("alert")).toBeNull();
  onAdd.mockResolvedValueOnce(refusal("There is not enough free space."));
  await press("Add to vault");
  again({});
  screen.getByText("There is not enough free space.");
});

test("a file under 1 GB is shown in MB", async () => {
  vi.mocked(api.findModels).mockResolvedValue({ models_dir: "D:\\models", files: [onPc("s", "Small", { bytes: 45.2 * 1024 ** 2 })] });
  await show();
  screen.getByText("45 MB");
});
