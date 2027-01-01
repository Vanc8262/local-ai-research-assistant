/* Which files of a project a question may use, as the app takes it. */
import { inWords, number } from "./format";
import type { ProjectFile, ProjectPlace, Scope } from "./types";

type Picked = { places: string[]; files: [string, string][] };

const opened = (scope: Scope, places: ProjectPlace[]): Picked =>
  (scope.use === "picked" ? scope : { places: scope.use === "all" ? places.map(({ id }) => id) : [], files: [] });

/** Every place is the same as all files, and nothing the same as none: an empty pick would end in "no longer there". */
function closed({ places: ids, files }: Picked, places: ProjectPlace[]): Scope {
  if (places.length > 0 && places.every(({ id }) => ids.includes(id))) return { use: "all" };
  return ids.length + files.length === 0 ? { use: "none" } : { use: "picked", places: ids, files };
}

/** A whole place, so that also its later files count. */
export function togglePlace(scope: Scope, id: string, on: boolean, places: ProjectPlace[]): Scope {
  const now = opened(scope, places);
  const others = now.places.filter((other) => other !== id);
  return closed({ places: on ? [...others, id] : others, files: now.files.filter(([place]) => place !== id) }, places);
}

/** Without one file a place is no longer whole, so its others are named one by one. With all of them it is whole again. */
export function toggleFile(scope: Scope, { place_id: id, path }: ProjectFile, on: boolean, places: ProjectPlace[],
  files: ProjectFile[]): Scope {
  const now = opened(scope, places);
  const inPlace = files.filter((file) => file.place_id === id).map((file) => file.path);
  const ticked = new Set(now.places.includes(id) ? inPlace : now.files.filter(([place]) => place === id).map(([, name]) => name));
  if (on) ticked.add(path);
  else ticked.delete(path);
  if (inPlace.every((name) => ticked.has(name))) return togglePlace(scope, id, true, places);
  return closed({
    places: now.places.filter((other) => other !== id),
    files: [...now.files.filter(([place]) => place !== id), ...[...ticked].map((name): [string, string] => [id, name])],
  }, places);
}

/** Whatever the order in which it was picked. */
export function sameScope(one: Scope, other: Scope): boolean {
  if (one.use !== "picked" || other.use !== "picked") return one.use === other.use;
  const parts = ({ places, files }: Picked) => JSON.stringify([[...places].sort(), files.map((file) => JSON.stringify(file)).sort()]);
  return parts(one) === parts(other);
}

/** "All files", "3 files", "app and docs" or "No files or notes": without files the notes stay out too. */
export function scopeText(scope: Scope, places: ProjectPlace[]): string {
  if (scope.use !== "picked") return scope.use === "all" ? "All files" : "No files or notes";
  const names = places.filter(({ id }) => scope.places.includes(id)).map(({ name }) => name);
  if (names.length < scope.places.length) names.push("a removed place");
  return inWords(scope.files.length ? [...names, number(scope.files.length, "file")] : names);
}
