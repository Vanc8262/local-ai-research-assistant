/* The look: public/look.js sets it before React runs, and the setting in the page calls that same script. */
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import page from "../index.html?raw";
import script from "../public/look.js?raw";
import { LookSetting } from "./LookSetting";
import styles from "./theme.css?raw";

const KEY = "local-chat-look";
const html = document.documentElement;
const barColour = () => document.querySelector<HTMLMetaElement>("meta[name=theme-color]")!.content;
const setting = () => screen.getByRole<HTMLSelectElement>("combobox", { name: "Look" });
const choose = (value: string) => fireEvent.change(setting(), { target: { value } });

/** The device's own setting, which a test can change. */
const device = Object.assign(new EventTarget(), { matches: false });
function deviceTurns(dark: boolean) {
  device.matches = dark;
  device.dispatchEvent(new Event("change"));
}

let listening: [string, EventListener][] = [];

/** Runs look.js as the browser does in <head>, before anything of React. */
function openPage(stored?: string) {
  if (stored !== undefined) localStorage.setItem(KEY, stored);
  const listen = vi.spyOn(window, "addEventListener");
  new Function(script)();
  listening.push(...listen.mock.calls.map(([kind, call]) => [kind, call] as [string, EventListener]));
  listen.mockRestore();
}

beforeEach(() => {
  localStorage.clear();
  device.matches = false;
  vi.stubGlobal("matchMedia", (query: string) => (query === "(prefers-color-scheme: dark)" ? device : { matches: false }));
  document.head.innerHTML = '<meta name="theme-color" content="">';
});

afterEach(() => {
  cleanup();
  for (const [kind, call] of listening) window.removeEventListener(kind, call);
  listening = [];
  delete html.dataset.look;
  delete window.localLook;
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

test("the page starts light, also on a dark device", () => {
  device.matches = true;
  openPage();
  expect(html.dataset.look).toBe("light");
  render(<LookSetting />);
  expect(setting().value).toBe("light");
  expect([...setting().options].map(({ text }) => text)).toEqual(["Light", "Dark", "Same as this device"]);
  expect(localStorage.getItem(KEY)).toBeNull();
});

test("a stored dark is there before React runs", () => {
  openPage("dark");
  expect(html.dataset.look).toBe("dark");
});

test("a choice shows at once and is kept", () => {
  openPage();
  render(<LookSetting />);
  choose("dark");
  expect(html.dataset.look).toBe("dark");
  expect(setting().value).toBe("dark");
  expect(localStorage.getItem(KEY)).toBe("dark");
});

test("Same as this device follows the device, and the other two do not", () => {
  device.matches = true;
  openPage("device");
  expect(html.dataset.look).toBe("dark");
  deviceTurns(false);
  expect(html.dataset.look).toBe("light");
  deviceTurns(true);
  expect(html.dataset.look).toBe("dark");
  render(<LookSetting />);
  expect(setting().value).toBe("device");
  choose("light");
  deviceTurns(true);
  expect(html.dataset.look).toBe("light");
});

test("anything else that is stored counts as light", () => {
  openPage("<b>pink</b>");
  expect(html.dataset.look).toBe("light");
  render(<LookSetting />);
  expect(setting().value).toBe("light");
});

test.each(["reading and writing", "only writing"])("a browser that refuses %s keeps the choice until the page closes", (what) => {
  const refuse = () => { throw new DOMException("No.", "SecurityError"); };
  if (what !== "only writing") vi.spyOn(Storage.prototype, "getItem").mockImplementation(refuse);
  vi.spyOn(Storage.prototype, "setItem").mockImplementation(refuse);
  openPage();
  render(<LookSetting />);
  choose("dark");
  expect(html.dataset.look).toBe("dark");
  expect(setting().value).toBe("dark");
  choose("device");
  deviceTurns(true);
  expect([html.dataset.look, setting().value]).toEqual(["dark", "device"]);
});

test("another window's choice shows here too", () => {
  openPage();
  render(<LookSetting />);
  localStorage.setItem(KEY, "dark");
  act(() => { window.dispatchEvent(new StorageEvent("storage", { key: KEY })); });
  expect([html.dataset.look, setting().value]).toEqual(["dark", "dark"]);
  localStorage.clear();
  act(() => { window.dispatchEvent(new StorageEvent("storage", { key: null })); }); // everything was cleared
  expect([html.dataset.look, setting().value]).toEqual(["light", "light"]);
});

test("the window's bar has the colour of the chat list in both looks", () => {
  const panels = [...styles.matchAll(/--panel: (#\w{6});/g)].map(([, colour]) => colour);
  expect(panels).toHaveLength(2);
  openPage();
  expect(barColour()).toBe(panels[0]);
  render(<LookSetting />);
  choose("dark");
  expect(barColour()).toBe(panels[1]);
});

test("the script comes before every style and script, and waits for nothing", () => {
  const head = new DOMParser().parseFromString(page, "text/html").head;
  const own = head.querySelector('script[src="/look.js"]')!;
  expect(["type", "async", "defer"].some((name) => own.hasAttribute(name))).toBe(false);
  expect(head.querySelector("script, link[rel=stylesheet]")).toBe(own);
  expect(own.compareDocumentPosition(head.querySelector("meta[name=theme-color]")!)).toBe(Node.DOCUMENT_POSITION_PRECEDING);
});

test("without the script there is no setting that does nothing", () => {
  render(<LookSetting />);
  expect(screen.queryByRole("combobox")).toBeNull();
});
