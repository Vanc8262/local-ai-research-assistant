import { act, cleanup, createEvent, fireEvent, render, screen } from "@testing-library/react";
import { type ComponentProps, useRef, useState } from "react";
import { afterEach, expect, test, vi } from "vitest";
import { Composer } from "./Composer";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

type Props = ComponentProps<typeof Composer>;

/** Keeps the text, as the page does, which also clears it once it is sent. */
function Kept(props: Omit<Props, "draft" | "onDraft" | "words" | "actions">) {
  const [draft, setDraft] = useState("");
  const field = useRef<HTMLTextAreaElement>(null);
  const [words, setWords] = useState<HTMLElement | null>(null);
  const [actions, setActions] = useState<HTMLElement | null>(null);
  return (
    <>
      <div ref={setWords} />
      <div ref={setActions} />
      <Composer {...props} words={words} actions={actions} box={field} draft={draft} onDraft={setDraft}
        onSend={async (text) => { if (await props.onSend(text)) setDraft(""); }} />
    </>
  );
}

function composer(changes: Partial<ComponentProps<typeof Kept>> = {}) {
  const calls = { onThink: vi.fn(), onSend: vi.fn(async (_text: string) => true), onStop: vi.fn() };
  const props = { label: "Qwen3.5 9B", blocked: null, think: false, answering: false, problem: null, ...calls, ...changes };
  const { rerender } = render(<Kept {...props} />);
  return { ...calls, again: (more: typeof changes) => rerender(<Kept {...props} {...more} />) };
}
const box = () => screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Ask Qwen3.5 9B" });
const type = (value: string) => fireEvent.change(box(), { target: { value } });
const enter = (more = {}) => fireEvent.keyDown(box(), { key: "Enter", ...more });
const settle = () => act(async () => {});

test("Enter sends once while a send is under way", async () => {
  let done = (_sent: boolean) => {};
  const onSend = vi.fn(() => new Promise<boolean>((resolve) => { done = resolve; }));
  composer({ onSend });
  type("Hello");
  enter();
  enter();
  fireEvent.click(screen.getByRole("button", { name: "Send" }));
  expect(onSend.mock.calls).toEqual([["Hello"]]);
  await act(async () => done(true));
  expect(box().value).toBe("");
});

test("keeps the draft when sending fails", async () => {
  const { again } = composer({ onSend: async () => false });
  type("Hello");
  enter();
  await settle();
  again({ problem: "Gemma 4 E4B is still loading." });
  expect(box().value).toBe("Hello");
  expect(screen.getByRole("alert").textContent).toBe("Gemma 4 E4B is still loading.");
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Send" }).disabled).toBe(false);
});

test("Shift+Enter, and Enter while a word is being composed, do not send", () => {
  const { onSend } = composer();
  type("にほん");
  enter({ shiftKey: true });
  enter({ isComposing: true });
  enter({ keyCode: 229 });
  expect(onSend).not.toHaveBeenCalled();
  const newLine = createEvent.keyDown(box(), { key: "Enter", shiftKey: true });
  fireEvent(box(), newLine);
  expect(newLine.defaultPrevented).toBe(false); // the browser makes the new line
});

test("blank text does not send", () => {
  const { onSend } = composer();
  type("  \n ");
  enter();
  expect(onSend).not.toHaveBeenCalled();
});

test("Stop takes the place of Send, and Enter keeps the draft", () => {
  const { onSend, onStop } = composer({ answering: true });
  type("Next question");
  enter();
  expect(onSend).not.toHaveBeenCalled();
  expect(box().value).toBe("Next question");
  expect(screen.queryByRole("button", { name: "Send" })).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "Stop" }));
  expect(onStop).toHaveBeenCalledTimes(1);
});

test("a double click on Send does not stop the answer it started", async () => {
  const { onStop, again } = composer();
  const now = vi.spyOn(performance, "now").mockReturnValue(1_000);
  type("Hello");
  fireEvent.click(screen.getByRole("button", { name: "Send" }));
  await settle();
  again({ answering: true });
  now.mockReturnValue(1_200);
  fireEvent.click(screen.getByRole("button", { name: "Stop" }));
  expect(onStop).not.toHaveBeenCalled();
  now.mockReturnValue(1_600);
  fireEvent.click(screen.getByRole("button", { name: "Stop" }));
  expect(onStop).toHaveBeenCalledTimes(1);
});

test("Stop works at once after Enter, and after a second click has had its time", async () => {
  const { onStop, again } = composer();
  vi.spyOn(performance, "now").mockReturnValue(1_000);
  type("Hello");
  enter();
  await settle();
  again({ answering: true });
  fireEvent.click(screen.getByRole("button", { name: "Stop" }));
  expect(onStop).toHaveBeenCalledTimes(1);
});

test("Stop pressed with the keyboard moves it to the box, a click or a tap does not", () => {
  composer({ answering: true });
  const stop = screen.getByRole("button", { name: "Stop" });
  stop.focus();
  fireEvent.click(stop, { detail: 1 });
  expect(document.activeElement).toBe(stop);
  fireEvent.click(stop, { detail: 0 }); // as from Enter or Space
  expect(document.activeElement).toBe(box());
});

test("Think is a switch, and hidden for a model without it", () => {
  const { onThink, again } = composer();
  fireEvent.click(screen.getByRole("button", { name: "Think", pressed: false }));
  expect(onThink.mock.calls).toEqual([[true]]);
  again({ think: null });
  expect(screen.queryByRole("button", { name: "Think" })).toBeNull();
});

test("with nothing to ask it says why, keeps what is typed and sends nothing", async () => {
  const { onSend } = composer({ label: null, blocked: "Choose a model first." });
  const field = screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Choose a model first." });
  fireEvent.change(field, { target: { value: "Hello" } });
  fireEvent.keyDown(field, { key: "Enter" });
  await settle();
  expect(onSend).not.toHaveBeenCalled();
  expect(field.value).toBe("Hello");
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Send" }).disabled).toBe(true);
});
