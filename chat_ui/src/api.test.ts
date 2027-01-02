import { afterEach, expect, test, vi } from "vitest";
import * as api from "./api";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

function answer(status: number, body?: unknown) {
  const fetch = vi.fn(async (_path: string, _options?: RequestInit) =>
    new Response(body === undefined ? null : JSON.stringify(body), { status }));
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

test("a refusal keeps its code and message", async () => {
  answer(409, { code: "busy", message: "Qwen3.5 9B is still loading." });
  await expect(api.loadModel("gemma")).rejects.toMatchObject(
    { code: "busy", message: "Qwen3.5 9B is still loading.", status: 409 });
});

test("no connection says the app is not running", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => { throw new TypeError("Failed to fetch"); }));
  await expect(api.getStatus()).rejects.toMatchObject({ code: "offline", status: 0,
    message: "The app is not running. Start it on your PC, then reload this page." });
});

test("a signed-out browser says how to sign in", async () => {
  answer(401, { code: "x", message: "y" });
  await expect(api.listChats()).rejects.toMatchObject(
    { code: "signed_out", message: "Start the chat on your PC to sign in here.", status: 401 });
});

test("an error without a readable body still has a message", async () => {
  answer(500, { detail: [] });
  await expect(api.listChats()).rejects.toMatchObject({ code: "failed", status: 500,
    message: "Something went wrong in the app. Try again." });
});

test("changes are sent as JSON, and empty replies are fine", async () => {
  const fetch = answer(202);
  await api.loadModel("a/b");
  expect(fetch.mock.calls[0][0]).toBe("/api/models/a%2Fb/load");
  expect(fetch.mock.calls[0][1]).toMatchObject({ method: "POST", headers: { "Content-Type": "application/json" } });
  await api.updateChat("1", { title: "New" });
  expect(fetch.mock.calls[1][1]).toMatchObject({ method: "PATCH", body: '{"title":"New"}' });
});

test("a status request can be given a time limit", async () => {
  const fetch = answer(200, {});
  const { signal } = new AbortController();
  await api.getStatus(signal);
  expect(fetch.mock.calls[0][1]?.signal).toBe(signal);
});

test("a refused place comes with its number, also when that is 0", async () => {
  const body = { name: "Garden", topic: "", instructions: "", places: [] };
  answer(422, { code: "not_found", message: "This folder was not found.", place: 0 });
  await expect(api.createProject(body)).rejects.toMatchObject({ message: "This folder was not found.", place: 0 });
  const change = { ...body, privacy: "public" as const };
  const fetch = answer(409, { code: "changed", message: "This project was changed meanwhile. Open it again." });
  await expect(api.changeProject("a", change)).rejects.toMatchObject({ code: "changed", place: null });
  expect(fetch.mock.calls[0]).toMatchObject(["/api/projects/a", { method: "PUT", body: JSON.stringify(change) }]);
});

test("a chat is made in a project, or in none", async () => {
  const fetch = answer(201, {});
  await api.createChat("p");
  await api.createChat(null);
  expect(fetch.mock.calls.map(([, options]) => options?.body)).toEqual(['{"project_id":"p"}', undefined]);
});

test("what is public is only asked for when it is meant", async () => {
  const fetch = answer(200, {});
  await api.createChat("p", true);
  await api.makeProjectPublic("p", "94996ac4");
  await api.makeProjectPrivate("p");
  await api.makeChatPublic("c", 2);
  await api.makeChatPrivate("c");
  expect(fetch.mock.calls.map(([path, options]) => [options!.method, path, JSON.parse(options!.body as string)])).toEqual([
    ["POST", "/api/chats", { project_id: "p", public: true }],
    ["PUT", "/api/projects/p/privacy", { public: true, shown: "94996ac4" }],
    ["PUT", "/api/projects/p/privacy", { public: false }],
    ["PUT", "/api/chats/c/privacy", { public: true, seen: 2 }],
    ["PUT", "/api/chats/c/privacy", { public: false }]]);
});

test("a file is released with its content, and a line with its words", async () => {
  const fetch = answer(200, {});
  await api.getLeaving("p");
  await api.releaseFiles("p", [{ place_id: "f", path: "a.md", sha: "94", why: "folder" } as api.Releasable]);
  await api.takeBackFile("p", { place_id: "f", path: "a.md" });
  await api.markNote("p", "l/1", { may_leave: true, old_text: "Plant in May" });
  expect(fetch.mock.calls.map(([path, options]) => [options!.method, path, options!.body && JSON.parse(options!.body as string)])).toEqual([
    ["GET", "/api/projects/p/leaving", undefined],
    ["POST", "/api/projects/p/release", { files: [{ place_id: "f", path: "a.md", sha: "94" }], release: true }],
    ["POST", "/api/projects/p/release", { files: [{ place_id: "f", path: "a.md" }], release: false }],
    ["PUT", "/api/projects/p/notes/l%2F1/mark", { may_leave: true, old_text: "Plant in May" }]]);
});

test("words for the notes go with what the page showed of the project", async () => {
  const fetch = answer(200, {});
  const line = { heading: "steps" as const, text: "Dig" };
  await api.addNote("p", { ...line, message_id: null, quote: "", privacy: "private" });
  await api.changeNote("p", "l", { ...line, old_text: "Di", privacy: "public" });
  await api.restoreNotes("p", 2, "public");
  await api.saveDraft("c", [{ id: "a", ...line }], "private");
  expect(fetch.mock.calls.map(([path, options]) => [options!.method, path, JSON.parse(options!.body as string)])).toEqual([
    ["POST", "/api/projects/p/notes", { ...line, message_id: null, quote: "", privacy: "private" }],
    ["PATCH", "/api/projects/p/notes/l", { ...line, old_text: "Di", privacy: "public" }],
    ["POST", "/api/projects/p/notes/versions/2/restore", { privacy: "public" }],
    ["POST", "/api/chats/c/draft/save", { lines: [{ id: "a", ...line }], privacy: "private" }]]);
});

test("the files of a project are read again on request", async () => {
  const fetch = answer(202);
  await api.refreshProject("a");
  expect(fetch.mock.calls[0]).toMatchObject(["/api/projects/a/refresh", { method: "POST" }]);
});

test("the files of a project are asked for by its id", async () => {
  const fetch = answer(200, [{ place_id: "r", path: "a.md", place: "app" }]);
  expect(await api.listFiles("a/b")).toEqual([{ place_id: "r", path: "a.md", place: "app" }]);
  expect(fetch.mock.calls[0][0]).toBe("/api/projects/a%2Fb/files");
});

// A "+" left as it is would reach the app as a space, and the draft would never be dropped.
test("a draft is thrown away by its encoded time, and a 204 is fine", async () => {
  const fetch = answer(204);
  await api.dropDraft("1", "2026-12-30T10:00:00+00:00");
  expect(fetch.mock.calls[0][0]).toBe("/api/chats/1/draft?at=2026-12-30T10%3A00%3A00%2B00%3A00");
  expect(fetch.mock.calls[0][1]).toMatchObject({ method: "DELETE" });
});

test("Catch me up asks its four routes of the project", async () => {
  const fetch = answer(200, {});
  await api.getCatchUp("a/b");
  await api.getChanges("a/b");
  await api.startRecap("a/b", "gemma");
  await api.stopRecap("a/b");
  expect(fetch.mock.calls.map(([path, options]) => [options?.method, path, options?.body])).toEqual([
    ["GET", "/api/projects/a%2Fb/catch-up", undefined], ["GET", "/api/projects/a%2Fb/changes", undefined],
    ["POST", "/api/projects/a%2Fb/recap", '{"model":"gemma"}'], ["DELETE", "/api/projects/a%2Fb/recap", undefined]]);
});

test.each([
  ["what changed", () => api.getChanges("p"), "Looking for changes took too long."],
  ["the recap, on a phone", () => api.startRecap("p", "gemma"), "The recap took too long."],
])("%s has a long time limit, and says so when it runs out", async (name, ask, message) => {
  if (name.includes("phone")) vi.stubGlobal("location", new URL("https://desk.example.ts.net/"));
  const limit = vi.spyOn(AbortSignal, "timeout")
    .mockReturnValue(AbortSignal.abort(new DOMException("", "TimeoutError")));
  vi.stubGlobal("fetch", vi.fn(async (_path: string, options: RequestInit) => {
    options.signal!.throwIfAborted();
    return new Response("{}");
  }));
  await expect(ask()).rejects.toMatchObject({ code: "timeout", message });
  expect(limit).toHaveBeenCalledWith(600_000);
});
