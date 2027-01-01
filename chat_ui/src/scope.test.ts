import { expect, test } from "vitest";
import { file } from "./fixtures";
import { sameScope, scopeText, toggleFile, togglePlace } from "./scope";
import type { ProjectPlace, Scope } from "./types";

const place = (id: string): ProjectPlace => ({ id, kind: "repo", name: id, data_files: false });
const places = [place("app"), place("docs"), place("notes")];
const [a1, a2, a3, d1] = [file("app", "1.md"), file("app", "2.md"), file("app", "3.md"), file("docs", "1.md")];
const files = [a1, a2, a3, d1];
const all: Scope = { use: "all" };
const none: Scope = { use: "none" };
const picked = (ids: string[], some: [string, string][] = []): Scope => ({ use: "picked", places: ids, files: some });

test.each<[Scope, string]>([
  [all, "All files"], [none, "No files or notes"], [picked([], [["app", "1"], ["app", "2"], ["docs", "1"]]), "3 files"],
  [picked([], [["app", "1"]]), "1 file"], [picked(["docs", "app"]), "app and docs"], [picked(["app"], [["docs", "1"]]), "app and 1 file"],
  [picked(["app", "docs"], [["notes", "1"], ["notes", "2"]]), "app, docs and 2 files"],
  [picked(["old"]), "a removed place"],
])("%j is called %s", (scope, text) => expect(scopeText(scope, places)).toBe(text));

test("one file taken from all files leaves the other places whole, and the others of its place one by one", () => {
  const scope = toggleFile(all, a2, false, places, files);
  expect(scope).toEqual(picked(["docs", "notes"], [["app", "1.md"], ["app", "3.md"]]));
  expect(toggleFile(scope, a2, true, places, files)).toEqual(all);
});

test("one file taken from a whole place sends its other files one by one", () => {
  expect(toggleFile(picked(["app"]), a1, false, places, files)).toEqual(picked([], [["app", "2.md"], ["app", "3.md"]]));
});

test("an empty pick is no files", () => {
  expect(togglePlace(picked(["app"]), "app", false, places)).toEqual(none);
  expect(toggleFile(picked([], [["app", "1.md"]]), a1, false, places, files)).toEqual(none);
});

test("a place takes the place of its files, and all places are all files", () => {
  expect(togglePlace(picked([], [["app", "1.md"], ["docs", "1.md"]]), "app", true, places)).toEqual(picked(["app"], [["docs", "1.md"]]));
  expect(togglePlace(picked(["app", "docs"]), "notes", true, places)).toEqual(all);
  expect(togglePlace(all, "app", false, places)).toEqual(picked(["docs", "notes"]));
  expect(togglePlace(none, "app", true, places)).toEqual(picked(["app"]));
});

test("two picks are the same whatever their order", () => {
  expect(sameScope(picked(["app", "docs"], [["notes", "1"], ["notes", "2"]]), picked(["docs", "app"], [["notes", "2"], ["notes", "1"]]))).toBe(true);
  expect(sameScope(picked(["app"]), picked(["docs"]))).toBe(false);
  expect(sameScope(picked([], [["app", "1"]]), picked([], [["app", "1"], ["app", "2"]]))).toBe(false);
  expect(sameScope(all, all)).toBe(true);
  expect(sameScope(all, none)).toBe(false);
});
