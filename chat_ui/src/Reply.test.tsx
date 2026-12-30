import { act, cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { message } from "./fixtures";
import { Reply } from "./Reply";
import type { Message } from "./types";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

const reply = (changes: Partial<Message>, estimate: number | null = 16.6) =>
  <Reply message={message("a", "q", changes)} label="Qwen3.5 9B" estimate={estimate} />;
const show = (changes: Partial<Message>, estimate?: number | null) => render(reply(changes, estimate));
const answer = () => document.querySelector(".answer")!;

test.each(["<img src=x onerror=alert(1)>", "![a](http://e.test/x)", "[a](http://e.test)", "[![a](http://e.test/x)](http://e.test)",
  "<a href='http://e.test'>a</a>", "http://e.test", "[a](javascript:alert(1))", "<iframe src='http://e.test'></iframe>",
  "[a][1]\n\n[1]: http://e.test"])("%s renders no image, link or frame", (content) => {
  show({ content });
  expect(document.querySelectorAll("img, a, iframe, [src], [href]")).toHaveLength(0);
});

test("a link is its text and its address, once if they are the same", () => {
  show({ content: "See [the **page**](http://e.test/x) and http://e.test/y and [odd](javascript:a)." });
  expect(answer().textContent).toBe("See the page (http://e.test/x) and http://e.test/y and odd (javascript:a).");
});

test("a link whose text is another address shows both", () => {
  show({ content: "[http://good.test](http://bad.test)" });
  expect(answer().textContent).toBe("http://good.test (http://bad.test)");
});

test("an image is its description", () => {
  show({ content: "![a cat](http://e.test/x) ![](http://e.test/y)" });
  expect(answer().textContent).toBe("[image: a cat] [image: no description]");
});

test("tables and code blocks render", () => {
  show({ content: "| a | b |\n|---|---|\n| 1 | 2 |\n\n```python\nprint('<b>')\n```" });
  expect(screen.getAllByRole("cell").map((cell) => cell.textContent)).toEqual(["1", "2"]);
  expect(document.querySelector("pre code")!.textContent).toBe("print('<b>')\n");
});

test("text the parser cannot take is shown as it is", () => {
  vi.spyOn(console, "error").mockImplementation(() => {});
  const content = `${"> ".repeat(3000)}deep`;
  show({ content });
  expect(answer().textContent).toBe(content);
});

test("thinking is in a closed fold above the answer", () => {
  show({ reasoning: "Let me think." });
  const fold = screen.getByText("Let me think.").closest("details")!;
  expect(fold.open).toBe(false);
  expect(fold.compareDocumentPosition(answer())).toBe(Node.DOCUMENT_POSITION_FOLLOWING);
});

test.each<[Partial<Message>, string]>([
  [{ state: "loading" }, "Loading Qwen3.5 9B, usually about 17 seconds"],
  [{ state: "reading" }, "Reading the conversation"],
  [{ state: "writing", reasoning: "Hm" }, "Thinking before it answers"],
])("while waiting: %o", (changes, text) => {
  show({ content: "", ...changes });
  screen.getByText(text);
});

test("a load that was never timed shows no number", () => {
  show({ content: "", state: "loading" }, null);
  screen.getByText("Loading Qwen3.5 9B, not timed yet");
});

test.each<[Partial<Message>, string]>([
  [{ state: "stopped" }, "Stopped"],
  [{ state: "interrupted" }, "Interrupted when the app closed"],
  [{ finish_reason: "length" }, "Cut off at the length limit"],
  [{ state: "error", error: "The model stopped answering." }, "The model stopped answering."],
  [{ state: "error", error: null }, "Something went wrong in the app."],
])("an answer that is not whole says why: %o", (changes, text) => {
  show(changes);
  screen.getByText(text);
  screen.getByText("Text of a");
  screen.getByText("From the model's memory, unchecked");
});

test("live text is shown in steps, and the end at once", async () => {
  vi.useFakeTimers();
  const { rerender } = show({ state: "writing", content: "One" });
  const wait = (ms: number) => act(() => vi.advanceTimersByTimeAsync(ms));
  await wait(0);
  expect(answer().textContent).toBe("One");
  rerender(reply({ state: "writing", content: "One two" }));
  rerender(reply({ state: "writing", content: "One two three" }));
  expect(answer().textContent).toBe("One");
  await wait(60);
  expect(answer().textContent).toBe("One two three");
  rerender(reply({ content: "One two three four" }));
  expect(answer().textContent).toBe("One two three four");
  vi.useRealTimers();
});
