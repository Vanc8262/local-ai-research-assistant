import { cleanup, render } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { message, searched } from "./fixtures";
import { HowMade } from "./HowMade";
import { isOutside } from "./outside";
import type { Message } from "./types";

vi.mock("./outside", () => ({ isOutside: vi.fn(() => false) }));
afterEach(cleanup);

function rows(changes: Partial<Message> = {}, byGoogle: boolean | null = false) {
  render(<HowMade message={message("a", "q", changes)} label="Qwen3.5 9B" byGoogle={byGoogle} />);
  return Object.fromEntries([...document.querySelectorAll("dl > div")].map((row) =>
    [row.querySelector("dt")!.textContent, row.querySelector("dd")!.textContent]));
}

test("every line of a measured answer", () => {
  expect(rows({ thinking: true })).toEqual({
    Model: "Qwen3.5 9B", "Ran on": "This PC", Thinking: "On", "Loading time": "16.6 seconds", "Reading time": "0.3 seconds",
    "Total time": "24.3 seconds", Tokens: "1,204 read, 356 written", "Requests to Google": "0",
  });
});

test("a missing number says so, never 0 or NaN", () => {
  const found = rows({ load_s: null, read_s: undefined, total_s: NaN, prompt_tokens: null, completion_tokens: null });
  for (const name of ["Loading time", "Reading time", "Total time", "Tokens"]) expect(found[name]).toBe("not measured");
  expect(rows({ completion_tokens: null }).Tokens).toBe("1,204 read, written not measured");
});

test("a running answer is not finished yet, which is not the same as not measured", () => {
  const found = rows({ state: "writing", load_s: null, read_s: null, total_s: null, prompt_tokens: null, completion_tokens: null });
  for (const name of ["Loading time", "Reading time", "Total time", "Tokens"]) expect(found[name]).toBe("Not finished yet");
});

test("no load and a very short read are not shown as 0", () => {
  expect(rows({ load_s: 0, read_s: 0.004 })).toMatchObject(
    { "Loading time": "Already loaded", "Reading time": "under 0.1 seconds" });
});

test("on a phone or laptop it ran on the desktop", () => {
  vi.mocked(isOutside).mockReturnValueOnce(true);
  expect(rows()["Ran on"]).toBe("Your desktop");
});

test("in a project it says how many files were searched", () => {
  expect(rows()).not.toHaveProperty("Files searched");
  expect(rows({ searched: searched({ files: 4_120 }) })["Files searched"]).toBe("4,120");
});

test("an answer by Google says where it ran and how many requests went out, and only what is true of it", () => {
  expect(rows({ load_s: null, sent_out: 2 }, true)).toEqual({
    Model: "Qwen3.5 9B", "Ran on": "Google's servers", Thinking: "Off", "Reading time": "0.3 seconds",
    "Total time": "24.3 seconds", Tokens: "1,204 read, 356 written", "Requests to Google": "2",
  });
  cleanup();
  expect(rows({ state: "writing" }, true)).toMatchObject({ "Ran on": "Google's servers", "Requests to Google": "Not finished yet" });
  cleanup();
  expect(rows({ sent_out: 1, content: "", state: "error" }, true)).toMatchObject({ "Ran on": "Google's servers were asked" });
  cleanup();
  expect(rows({ sent_out: 0 }, true)).toMatchObject({ "Ran on": "No model was asked", "Requests to Google": "0" });
});

test("while it is not known whether Google is asked, that is what it says", () => {
  expect(rows({}, null)).toMatchObject({ "Ran on": "Not known yet" });
});
