import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";

type PageKey = typeof import("./pageKey");
const NAME = "local-chat-page-key";

/** A page that has just been opened at this address, as one tab. */
async function open(address: string): Promise<PageKey> {
  history.replaceState(null, "", address);
  vi.resetModules();
  const page = await import("./pageKey");
  page.takeKeyFromAddress();
  return page;
}

beforeEach(() => localStorage.clear());
afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

test("the key moves from the address into storage", async () => {
  const before = history.length;
  const page = await open("/#key=abc_-9");
  expect(page.pageKey()).toBe("abc_-9");
  expect(location.href).toBe(`${location.origin}/`);
  expect(history.length).toBe(before); // replaced, so Back does not show it either
  expect((await open("/")).pageKey()).toBe("abc_-9"); // after a reload
});

test("another address is left alone", async () => {
  localStorage.setItem(NAME, "old");
  for (const address of ["/#/chat/1", "/#key=", "/#key=a/b", "/"]) {
    expect((await open(address)).pageKey()).toBe("old");
    expect(location.href).toBe(location.origin + address);
  }
});

test("two tabs share the newest key", async () => {
  const first = await open("/#key=one");
  const second = await open("/#key=two");
  expect([first.pageKey(), second.pageKey()]).toEqual(["two", "two"]);
});

test.each(["setItem", "getItem"] as const)("without a working %s the key stays in memory", async (broken) => {
  vi.stubGlobal("localStorage", {
    getItem: () => { if (broken === "getItem") throw new Error("blocked"); return "old"; },
    setItem: () => { throw new Error("blocked"); },
  });
  expect((await open("/")).pageKey()).toBe(broken === "getItem" ? null : "old");
  expect((await open("/#key=abc")).pageKey()).toBe("abc");
  expect(location.hash).toBe("");
});

test("every request carries the key that is stored at that moment", async () => {
  const fetch = vi.fn(async (_path: string, _options?: RequestInit) => new Response(null, { status: 401 }));
  vi.stubGlobal("fetch", fetch);
  const sent = () => new Headers(fetch.mock.lastCall![1]!.headers).get("X-Local-Chat-Page");
  await api.getStatus().catch(() => {});
  expect(sent()).toBeNull();
  for (const key of ["one", "two"]) {
    localStorage.setItem(NAME, key);
    for (const call of [api.getStatus, api.createChat, () => api.deleteChat("1"),
      () => api.followMessage("1", () => {}, new AbortController().signal)]) {
      await call().catch(() => {});
      expect(sent()).toBe(key);
    }
  }
});

test("the page takes the key before it shows anything", async () => {
  history.replaceState(null, "", "/#key=abc");
  document.body.innerHTML = '<div id="root"></div>';
  const shown: string[] = [];
  vi.resetModules();
  vi.doMock("./App", () => ({ App: () => { shown.push(location.hash + localStorage.getItem(NAME)); return null; } }));
  await import("./main");
  await vi.waitFor(() => expect(shown).not.toEqual([]));
  expect(new Set(shown)).toEqual(new Set(["abc"]));
  vi.doUnmock("./App");
});
