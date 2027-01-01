import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { AnswerActions } from "./AnswerActions";
import { SideBySide } from "./Compare";
import { gemma, message, model } from "./fixtures";
import type { Message, Model } from "./types";

afterEach(cleanup);

const press = (name: string) => fireEvent.click(screen.getByRole("button", { name }));

function actions(others: Model[], hasAnswer = false, changes: Partial<Message> = {}) {
  const calls = { onStep: vi.fn(), onRetry: vi.fn(), onCompare: vi.fn() };
  render(<AnswerActions message={message("a", "q", changes)} others={others} retryLabel="Retry" at={0} of={1} busy={false}
    hasAnswerFrom={() => hasAnswer} {...calls} />);
  return calls;
}

test("nothing runs before Run it", () => {
  const { onCompare } = actions([gemma]);
  press("Compare both answers");
  screen.getByText("Runs this question on Gemma 4 E4B. The switch takes about 14 seconds.");
  press("Cancel");
  expect(screen.queryByText(/^Runs this question/)).toBeNull();
  press("Compare both answers");
  expect(onCompare).not.toHaveBeenCalled();
  press("Run it");
  expect(onCompare.mock.calls).toEqual([[gemma]]);
});

test("the loaded model needs no switch, and one never timed says so", () => {
  actions([{ ...gemma, state: "ready" }]);
  press("Compare both answers");
  screen.getByText("Runs this question on Gemma 4 E4B.");
  cleanup();
  actions([{ ...gemma, estimate_s: null }]);
  press("Compare both answers");
  screen.getByText("Runs this question on Gemma 4 E4B. The switch has not been timed yet.");
});

test("an answer that is already there opens without asking", () => {
  const { onCompare } = actions([gemma], true);
  press("Compare both answers");
  expect(onCompare.mock.calls).toEqual([[gemma]]);
});

test("more than two models offer a list", () => {
  const phi = model("phi", "Phi 5", { estimate_s: 9 });
  const { onRetry, onCompare } = actions([gemma, phi]);
  press("Retry on another model");
  fireEvent.click(within(screen.getByRole("group", { name: "Retry on" })).getByRole("button", { name: "Phi 5" }));
  expect(onRetry.mock.calls).toEqual([[phi]]);
  press("Compare both answers");
  fireEvent.click(within(screen.getByRole("group", { name: "Compare with" })).getByRole("button", { name: "Phi 5" }));
  screen.getByText("Runs this question on Phi 5. The switch takes about 9 seconds.");
  expect(onCompare).not.toHaveBeenCalled();
});

test("one other model is named on the button, and Retry stays on its own", () => {
  const { onRetry } = actions([gemma]);
  press("Retry on Gemma 4 E4B");
  press("Retry");
  expect(onRetry.mock.calls).toEqual([[gemma], []]);
});

test("an answer that ended early offers Retry, but no comparison", () => {
  actions([gemma], false, { state: "error", content: "" });
  screen.getByRole("button", { name: "Retry" });
  expect(screen.queryByRole("button", { name: "Compare both answers" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Copy" })).toBeNull();
});

test("a side that is tried again takes the keyboard, also the first one", () => {
  const props = { labelOf: (id: string | null) => `Model ${id}`, byGoogle: () => false, retryLabel: () => "Retry", estimate: null, busy: false,
    onContinue: vi.fn(), onRetry: vi.fn(),
    onWithoutFiles: vi.fn(), read: null, below: { current: null } };
  const b = message("b", "q", { model: "gemma" });
  const { rerender } = render(<SideBySide answers={[message("a", "q"), b]} {...props} />);
  expect(document.activeElement).toBe(screen.getByRole("region", { name: "Model gemma" }));
  rerender(<SideBySide answers={[message("c", "q"), b]} {...props} />);
  expect(document.activeElement).toBe(screen.getByRole("region", { name: "Model qwen" }));
});

test.each([
  ["side by side the question stays in view", [100, 100], "question"],
  ["below each other both fit, so the question stays in view", [100, 300], "question"],
  ["below each other the new answer is too far down, so it is shown", [100, 900], "side"],
])("%s", (_name, tops, shown) => {
  const scrolled: string[] = [];
  Element.prototype.scrollIntoView = function () { scrolled.push(this.className); };
  vi.spyOn(Element.prototype, "getBoundingClientRect").mockImplementation(function (this: Element) {
    const sides = [...document.querySelectorAll(".side")];
    return { top: this.id === "box" ? 600 : tops[sides.indexOf(this)] } as DOMRect;
  });
  const box = document.createElement("div");
  box.id = "box";
  render(<><p className="question" /><SideBySide answers={[message("a", "q"), message("b", "q", { model: "gemma" })]}
    labelOf={(id) => `Model ${id}`} byGoogle={() => false} retryLabel={() => "Retry"} estimate={null} busy={false} onContinue={vi.fn()} onRetry={vi.fn()}
    onWithoutFiles={vi.fn()} read={null} below={{ current: box }} /></>);
  expect(scrolled.at(-1)).toBe(shown);
  vi.restoreAllMocks();
  delete (Element.prototype as Partial<Element>).scrollIntoView; // jsdom has none
});

test("each side can be continued, and one that failed can be tried again", () => {
  const answers = [message("a", "q"), message("b", "q", { model: "gemma", state: "error", error: "It broke.", content: "" })];
  const onContinue = vi.fn();
  const onRetry = vi.fn();
  render(<SideBySide answers={answers} labelOf={(id) => `Model ${id}`} byGoogle={() => false} retryLabel={() => "Retry"} estimate={null} busy={false} onContinue={onContinue}
    onRetry={onRetry} onWithoutFiles={vi.fn()} read={null} below={{ current: null }} />);
  const side = (name: string) => within(screen.getByRole("region", { name }));
  fireEvent.click(side("Model gemma").getByRole("button", { name: "Continue from this one" }));
  expect(onContinue.mock.calls).toEqual([[answers[1]]]);
  side("Model gemma").getByText("It broke.");
  fireEvent.click(side("Model gemma").getByRole("button", { name: "Retry" }));
  expect(onRetry.mock.calls).toEqual([[answers[1]]]);
  expect(side("Model qwen").queryByRole("button", { name: "Retry" })).toBeNull();
});
