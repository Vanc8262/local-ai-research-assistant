/* The sources of an answer, as the answer shows them. */
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { message, searched, source } from "./fixtures";
import { Reply } from "./Reply";
import { sourceNumbers } from "./sourceNumbers";
import type { Message } from "./types";

afterEach(cleanup);

const MEMORY = "From the model's memory, unchecked";
const from = (content: string, changes: Partial<Message> = {}) => message("a", "q", { content, source_label: "files",
  sources: [source(1, { path: "a.md" }), source(2), source(3, { place: "docs", path: "c.md" })], searched: searched(), ...changes });
const show = (shown: Message, more: { onWithoutFiles?: () => void; busy?: boolean } = {}) =>
  render(<Reply message={shown} label="Qwen3.5 9B" estimate={null} {...more} />);
const answer = () => document.querySelector<HTMLElement>(".answer")!;
const marks = () => within(answer()).queryAllByRole("button").map(({ textContent }) => textContent);
const cited = () => within(screen.getByRole("list", { name: "From your files" })).getAllByRole("button");
const button = (name: string) => screen.getByRole("button", { name });
const passage = () => screen.queryByRole("region", { name: /^Passage/ });

test("the cited sources are buttons under the answer, the others are in a closed list", () => {
  show(from("Wet [2]."));
  screen.getByText("From your files");
  expect(cited().map(({ textContent }) => textContent)).toEqual(["2 app/README.md, lines 10 to 40"]);
  const fold = screen.getByText("Other passages it read").closest("details")!;
  expect(fold.open).toBe(false);
  expect([...fold.querySelectorAll("button")].map(({ textContent }) => textContent))
    .toEqual(["1 app/a.md, lines 10 to 40", "3 docs/c.md, lines 10 to 40"]);
  expect(screen.queryByText(MEMORY)).toBeNull();
});

test("with every passage cited there are no others", () => {
  show(from("Wet [1-3]."));
  expect(cited()).toHaveLength(3);
  expect(screen.queryByText("Other passages it read")).toBeNull();
});

test.each([
  [{ page: 3 }, "page 3"], [{ cells: true, first_line: 2, last_line: 3 }, "cells 2 to 3"], [{ cells: true, first_line: 2, last_line: 2 }, "cell 2"],
  [{ first_line: 7, last_line: 7 }, "line 7"],
])("where a passage stands: %o", (changes, where) => {
  show(from("Wet [2].", { sources: [source(2, changes)] }));
  button(`2 app/README.md, ${where}`);
});

test.each<[string, string[]]>([
  ["[2]", ["[2]"]], ["[1, 2]", ["1", "2"]], ["[1][2]", ["[1]", "[2]"]], ["[1-3]", ["1", "3"]], ["[1–3]", ["1", "3"]], ["[ 1 , 2 ]", ["1", "2"]],
  ["**Wet [2]**", ["[2]"]], ["| a |\n|---|\n| [2] |", ["[2]"]], ["- a [1]\n- b [2]", ["[1]", "[2]"]], ["[2, 9]", ["2"]], ["[9]", []], ["[0]", []], ["[2024]", []],
  ["`a[2]`", []], ["```\na[2]\n```", []], ["```\na[2]", []], ["Text.\n\n    a[2]", []], ["$x[2]$", []], ["$$\nx[2]\n$$", []],
  ["[2](http://e.test)", []], ["[[2]](http://e.test)", []], ["[see [2] there](http://e.test)", []], ["[^2]", []], ["a[^2]\n\n[^2]: b", []],
  ["[[1], [2]]", []], ["[1,234]", []], ["\\[2\\]", []], ["\\[2\\] and [2]", ["[2]"]], ["See [2].\n\n[2]: http://e.test", ["[2]"]],
  ["See [1][2].\n\n[2]: README.md", ["[1]", "[2]"]], ["me@e.test wrote it [2]", ["[2]"]], ["\uFEFFWet [2]", ["[2]"]], ["> a\n> b [2]", ["[2]"]],
  // In double brackets, the same cases as in tests/test_chat_grounding.py.
  ["[[2]]", ["[2]"]], ["[[1, 2]]", ["1", "2"]], ["[[1-3]]", ["1", "3"]], ["[ [2] ]", ["[2]"]], ["[[ 1 , 2 ] ]", ["1", "2"]],
  ["[[1]][[2]]", ["[1]", "[2]"]], ["[[1]] [[2]]", ["[1]", "[2]"]], ["[[1]], [3]", ["[1]", "[3]"]], ["[3][[1]]", ["[3]", "[1]"]],
  ["[[1]][3]", ["[1]", "[3]"]], ["[[2, 9]]", ["2"]], ["[[9]]", []],
  ["See [[1]][[2]].\n\n[1]: https://a.example\n[2]: https://b.example", ["[1]", "[2]"]],
  ["[[1][2]]", []], ["[[1, 2], [3, 1]]", []], ["[[[1]]]", []], ["[ [[1]] ]", []], ["[[[1]], [[2]], [[3]]]", []], ["[[1,234]]", []],
  ["[[2]](http://a.example)", []], ["[[2] ](http://a.example)", []], ["`[[1]]`", []], ["```\n[[1]]\n```", []],
  ["Wet [\\[2]].\n\nDry.", ["[2]"]],
])("the numbers that count in %j are %j", (content, found) => {
  const { container } = show(from(content));
  expect(marks()).toEqual(found);
  expect(container.querySelectorAll("a, [href]")).toHaveLength(0);
});

test("a number that was not sent stays as it was written", () => {
  show(from("Wet [2, 9] and [7]."));
  expect(answer().textContent).toBe("Wet [2, 9] and [7].");
});

test.each([
  ["Wet [[2]].", "Wet [2]."], ["Wet [ [2] ].", "Wet [2]."], ["Wet [[1, 2]].", "Wet [1, 2]."], ["Wet [[2, 9]].", "Wet [2, 9]."],
  ["Wet [[1]][[2]].", "Wet [1][2]."], ["Wet [[9]].", "Wet [[9]]."], ["Wet [[1], [2]].", "Wet [[1], [2]]."],
  ["Wet [[1]] [[2]].\n\n[1]: https://a.example", "Wet [1] [2]."], // with an address, the parser makes [1] a link
  ["Wet [[1]][2].\n\n[2]: https://a.example", "Wet [1][2]."], // and here all of it
])("of %j the page shows %j", (content, shown) => {
  show(from(content));
  expect(answer().textContent!.trim()).toBe(shown);
});

test.each([["[[1]]", ""], ["[[1]", ""], ["[[[1]] ", ""], ["[[1]]", "\n\n[1]: https://a.example"]])(
  "a long run of %j%s is marked quickly", (group, after) => {
    const text = group.repeat(20_000) + after;
    const ref = after && { type: "linkReference" };
    const part = (from: number, to: number, more: object = {}) =>
      ({ type: "text", value: text.slice(from, to), position: { start: { offset: from }, end: { offset: to } }, ...more });
    const children = ref ? Array.from({ length: 20_000 }, (_, n) => [part(n * 5, n * 5 + 1), part(n * 5 + 1, n * 5 + 4, ref), part(n * 5 + 4, n * 5 + 5)]).flat()
      : [part(0, text.length)];
    const start = performance.now();
    sourceNumbers({ text, sent: [1], onFound: () => {} })({ type: "root", children });
    expect(performance.now() - start).toBeLessThan(1000);
  });

test("many short paragraphs with a number each are marked quickly", () => {
  const text = "Wet [1].\n\n".repeat(20_000);
  const children = Array.from({ length: 20_000 }, (_, n) => ({ type: "paragraph", children: [
    { type: "text", value: "Wet [1].", position: { start: { offset: n * 10 }, end: { offset: n * 10 + 8 } } }] }));
  const start = performance.now();
  sourceNumbers({ text, sent: [1], onFound: () => {} })({ type: "root", children });
  const took = performance.now() - start;
  expect(took).toBeLessThan(1000);
});

test("a number in the text and its source open the same passage, and close it", () => {
  show(from("Wet [2]."));
  const mark = button("Source 2, app/README.md, lines 10 to 40");
  const below = button("2 app/README.md, lines 10 to 40");
  expect([mark, below].map((one) => one.getAttribute("aria-expanded"))).toEqual(["false", "false"]);
  fireEvent.click(mark);
  expect(passage()!.textContent).toContain("Passage 2");
  expect([mark, below].map((one) => one.getAttribute("aria-expanded"))).toEqual(["true", "true"]);
  expect(mark.getAttribute("aria-controls")).toBe(passage()!.id);
  expect(answer().compareDocumentPosition(passage()!) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  fireEvent.click(below);
  expect(passage()).toBeNull();
});

test("opening another passage closes the first", () => {
  show(from("Wet [1] and [2]."));
  fireEvent.click(button("1 app/a.md, lines 10 to 40"));
  fireEvent.click(button("2 app/README.md, lines 10 to 40"));
  expect(screen.getAllByRole("region", { name: /^Passage/ })).toHaveLength(1);
  expect(passage()!.textContent).toContain("Passage 2");
});

test("the keyboard goes to the opened passage, and Close brings it back", () => {
  show(from("Wet [2]."));
  const mark = button("Source 2, app/README.md, lines 10 to 40");
  mark.focus();
  fireEvent.click(mark);
  expect(document.activeElement).toBe(passage());
  fireEvent.click(button("Close"));
  expect(passage()).toBeNull();
  expect(document.activeElement).toBe(mark);
});

test("a passage is plain text that keeps its lines, whatever is in it", () => {
  const text = "# Title\n\n**bold** <img src=x onerror=alert(1)>\n    [a](http://e.test) `code` [1] $x$";
  show(from("Wet [2].", { sources: [source(2, { text })] }));
  fireEvent.click(button("2 app/README.md, lines 10 to 40"));
  const shown = passage()!.querySelector(".plain")!;
  expect(shown.textContent).toBe(text);
  expect(shown.children).toHaveLength(0);
});

test("another answer in the same place starts closed", () => {
  const { rerender } = show(from("Wet [2]."));
  fireEvent.click(button("2 app/README.md, lines 10 to 40"));
  rerender(<Reply message={{ ...from("Dry [2]."), id: "b" }} label="Qwen3.5 9B" estimate={null} />);
  expect(passage()).toBeNull();
});

const missing = (changes: Parameters<typeof searched>[0] = {}, more: Partial<Message> = {}) =>
  from("Not found in this project.", { source_label: "not_found", sources: [], searched: searched(changes), ...more });

test("not found says what was searched, and offers to answer without the files", () => {
  const onWithoutFiles = vi.fn();
  show(missing(), { onWithoutFiles });
  screen.getByText("Searched 412 files in app and docs.");
  expect(screen.queryByText(MEMORY)).toBeNull();
  expect(screen.queryByText("From your files")).toBeNull();
  fireEvent.click(button("Answer without the files"));
  expect(onWithoutFiles).toHaveBeenCalledTimes(1);
});

test("Answer without the files waits for a running answer", () => {
  show(missing(), { onWithoutFiles: vi.fn(), busy: true });
  expect((button("Answer without the files") as HTMLButtonElement).disabled).toBe(true);
});

test.each<[Parameters<typeof searched>[0], string]>([
  [{ files: 1, places: ["app"] }, "Searched 1 file in app."],
  [{ files: 4_120, places: ["app", "docs", "notes"] }, "Searched 4,120 files in app, docs and notes."],
  [{ places: ["app"], problems: [{ place: "notes", why: "was not found" }] }, "Searched 412 files in app. notes was not found."],
  [{ files: 0, places: [], problems: [{ place: "notes", why: "was not found" }] }, "No files were searched. notes was not found."],
  [{ files: 0, places: ["app"] }, "No files were searched."],
  [{ missing: 2 }, "Searched 412 files in app and docs. 2 of the chosen files are gone."],
])("what was searched: %o", (changes, text) => {
  show(missing(changes));
  expect(document.querySelector(".searched")!.textContent).toBe(text);
});

test("not found after reading passages lists them", () => {
  show(missing({}, { sources: [source(1)] }));
  screen.getByText("Other passages it read");
});

test("an answer from files names a place that could not be read, and says what is gone", () => {
  show(from("Wet [2].", { searched: searched({ problems: [{ place: "notes", why: "was not found" }], missing: 1 }) }));
  screen.getByText("notes was not found. 1 of the chosen files is gone.");
});

test("an answer from memory keeps its line, also in a project", () => {
  show(from("Wet.", { source_label: "memory" }));
  screen.getByText(MEMORY);
  expect(screen.queryByText("From your files")).toBeNull();
  expect(screen.queryByText("Other passages it read")).toBeNull();
});

test("with no number that counts it is from memory, and the passages are the others it read", () => {
  show(from("Take $x[2]$.")); // the app takes this for a source
  screen.getByText(MEMORY);
  expect(screen.queryByText("From your files")).toBeNull();
  expect(screen.getByRole("group").querySelectorAll("button")).toHaveLength(3);
});

test("not found that still names a passage has the heading above it", () => {
  const { rerender } = show(missing({}, { content: "Not found in this project. The closest is [2].", sources: [source(1), source(2)] }));
  screen.getByText("From your files");
  expect(cited()).toHaveLength(1);
  expect(screen.queryByText(MEMORY)).toBeNull();
  rerender(<Reply message={{ ...missing(), id: "b" }} label="Qwen3.5 9B" estimate={null} />);
  expect(screen.queryByText("From your files")).toBeNull();
});

test("where a running answer in a project comes from is not said yet", () => {
  vi.useFakeTimers();
  show(from("Wet", { state: "writing", source_label: "memory", sources: [], searched: {}, settings: { scope: { use: "all" } } }));
  expect(screen.queryByText(MEMORY)).toBeNull();
  vi.useRealTimers();
});

test("while it searches it says so, with how far that is when known", () => {
  const searching = message("a", "q", { state: "searching", content: "" });
  const { rerender, container } = show(searching);
  expect(container.querySelector(".reply-state")!.textContent).toBe("Searching the files");
  rerender(<Reply message={searching} label="Qwen3.5 9B" estimate={null} read={{ done: 120, of: 4000 }} />);
  expect(container.querySelector(".reply-state")!.textContent).toBe("Searching the files 120 of 4,000 read");
});

test("the project's notes are a source without lines", () => {
  show(from("Wet [3].", { sources: [source(3, { place_id: "notes", place: "Notes", path: "Project notes", first_line: 1, last_line: 5 })] }));
  button("3 Project notes");
  button("Source 3, Project notes");
});

const notes = (n: number) => source(n, { place_id: "notes", place: "Notes", path: "Project notes" });

test.each([
  ["Wet [3].", [notes(3)], "From your notes"],
  ["Wet [1] [3].", [source(1), notes(3)], "From your files and notes"],
  ["Wet [3].", [source(1), notes(3)], "From your notes"],
  ["Wet [1].", [source(1), notes(3)], "From your files"],
])("where an answer is from: %s", (text, sources, label) => {
  show(from(text, { sources }));
  screen.getByText(label, { selector: "p" });
  screen.getByRole("list", { name: label });
});
