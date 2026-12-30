import { expect, test } from "vitest";
import { message, question } from "./fixtures";
import { branchTo, newestLeaf, siblings } from "./tree";

// q1 has the answers a1, a2 and a3; the talk went on under a1 (q2, b1) and then under a2 (q3, c1, and a retry c2).
const tree = [question("q1", null), message("a1", "q1"), question("q2", "a1"), message("b1", "q2"), message("a2", "q1"),
  message("a3", "q1"), question("q3", "a2"), message("c1", "q3"), message("c2", "q3")];
const ids = (messages: { id: string }[]) => messages.map(({ id }) => id);

test("a branch runs from the first question to its leaf", () => {
  expect(ids(branchTo(tree, "b1"))).toEqual(["q1", "a1", "q2", "b1"]);
  expect(ids(branchTo(tree, "a3"))).toEqual(["q1", "a3"]);
  expect(branchTo(tree, null)).toEqual([]);
  expect(branchTo(tree, "gone")).toEqual([]);
});

test("three retries of one question are siblings, in time order", () => {
  expect(ids(siblings(tree, "a2"))).toEqual(["a1", "a2", "a3"]);
  expect(ids(siblings(tree, "b1"))).toEqual(["b1"]);
  expect(siblings(tree, "gone")).toEqual([]);
});

test("an edited first question is a sibling of the first", () => {
  expect(ids(siblings([...tree, question("q9", null)], "q1"))).toEqual(["q1", "q9"]);
});

test("the newest leaf is where a branch was last continued", () => {
  expect(newestLeaf(tree, "a1")).toBe("b1");
  expect(newestLeaf(tree, "a2")).toBe("c2");
  expect(newestLeaf(tree, "a3")).toBe("a3");
  expect(newestLeaf(tree, "q1")).toBe("c2");
});
