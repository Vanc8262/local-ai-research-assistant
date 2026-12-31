import { afterEach, expect, test, vi } from "vitest";
import { deviceName, installHint, isInstalled, isOutside } from "./outside";

afterEach(() => vi.unstubAllGlobals());

test("this PC's own address is the desktop, and any other one is outside", () => {
  expect(isOutside()).toBe(false); // jsdom is at localhost
  for (const [hostname, outside] of [["127.0.0.1", false], ["desk.example.ts.net", true], ["127.0.0.1.example.net", true]] as const) {
    vi.stubGlobal("location", { hostname });
    expect(isOutside()).toBe(outside);
  }
});

test.each([
  ["iPhone", "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 Version/26.1 Mobile/15E148 Safari/604.1", 5],
  ["iPad", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/26.1 Safari/605.1.15", 5],
  ["Mac", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/26.1 Safari/605.1.15", 0],
  ["Android phone", "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 Chrome/143.0.0.0 Mobile Safari/537.36", 5],
  ["Android tablet", "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 Chrome/143.0.0.0 Safari/537.36", 5],
  ["Windows laptop", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0", 10],
  ["Linux laptop", "Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0", 0],
  ["My device", "something else", 0],
])("a first name for the device: %s", (name, agent, touches) => {
  expect(deviceName(agent, touches)).toBe(name);
});

test.each([
  ["iPhone", "First tap Share, then Add to Home Screen. Open it from there and pair it: pairing in the browser does not count there."],
  ["iPad", "First tap Share, then Add to Home Screen. Open it from there and pair it: pairing in the browser does not count there."],
  ["Android phone", "To have it as an app, choose Add to Home screen in Chrome's menu, before or after pairing."],
  ["Windows laptop", "To have it as an app, choose the install button in the address bar, before or after pairing."],
])("how to install it: %s", (name, hint) => {
  expect(installHint(name)).toBe(hint);
});

test("installed means opened from the home screen or as its own window", () => {
  vi.stubGlobal("matchMedia", (query: string) => ({ matches: query === "(display-mode: standalone)" }));
  expect(isInstalled()).toBe(true);
  vi.stubGlobal("matchMedia", () => ({ matches: false }));
  expect(isInstalled()).toBe(false);
  vi.stubGlobal("navigator", { standalone: true });
  expect(isInstalled()).toBe(true);
});
