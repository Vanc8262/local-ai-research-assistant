/* The desktop's dialog for phone and laptop. */
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import * as api from "./api";
import { ADDRESS, device, fakeDialogs, remote } from "./fixtures";
import { RemoteDialog } from "./Remote";
import type { Device, Remote } from "./types";

vi.mock("./api", async (original) => {
  const { ApiError, isConnection } = await original<typeof api>();
  return { ApiError, isConnection, getRemote: vi.fn(), turnRemote: vi.fn(), newCode: vi.fn(), startWithWindows: vi.fn(),
    listDevices: vi.fn(), removeDevice: vi.fn() };
});

const NOW = new Date("2026-12-31T12:00:00Z");
const browser = device("pc", "Browser on this PC", { kind: "desktop", this_device: true, last_seen: "2026-12-31T11:59:30+00:00" });
let now: Remote;
let devices: Device[];

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(NOW);
  fakeDialogs();
  now = remote();
  devices = [browser];
  vi.mocked(api.getRemote).mockImplementation(async () => ({ ...now }));
  vi.mocked(api.listDevices).mockImplementation(async () => [...devices]);
  vi.mocked(api.newCode).mockImplementation(async () => {
    now.code = { code: "ABCD-2345", expires_at: "2026-12-31T12:05:00+00:00" };
    return now.code;
  });
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.resetAllMocks();
});

const wait = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));
const press = async (name: string | RegExp, role = "button") => { fireEvent.click(screen.getByRole(role, { name })); await wait(); };
const access = () => screen.getByRole("switch", { name: "Open the chat on phone and laptop" });
const rows = () => screen.getAllByRole("listitem");
const failure = (message: string) => new api.ApiError("failed", message, 500);

async function open(onClosed = () => {}) {
  render(<RemoteDialog onClosed={onClosed} />);
  await wait();
}

test("off: only the switch, the devices and the start with Windows", async () => {
  now = remote({ state: "off", wanted: false, address: null, key_expires: null });
  await open();
  expect(access().getAttribute("aria-checked")).toBe("false");
  screen.getByText("Off. The chat opens only on this PC.");
  expect(screen.queryByRole("img")).toBeNull();
  expect(screen.queryByRole("button", { name: "Add a device" })).toBeNull();
  screen.getByRole("switch", { name: "Start with Windows" });
});

test("from off over starting to on, then a problem, then on again, all while it is open", async () => {
  now = remote({ state: "off", wanted: false, address: null });
  await open();
  vi.mocked(api.turnRemote).mockImplementation(async () => { now = remote({ state: "starting", address: null }); return null; });
  access().focus();
  await press("Open the chat on phone and laptop", "switch");
  expect(vi.mocked(api.turnRemote).mock.calls).toEqual([[true]]);
  expect(access().getAttribute("aria-checked")).toBe("true");
  expect(document.activeElement).toBe(access());
  screen.getByText("Turning on.");
  expect(screen.queryByRole("img")).toBeNull();
  now = remote();
  await wait(2_000);
  screen.getByText("On. Your paired devices can open the chat.");
  screen.getByText(ADDRESS);
  screen.getByRole("img", { name: "QR code of the address" });
  now = remote({ state: "problem", message: "Tailscale is not running. Start it.", address: null });
  await wait(2_000);
  expect(screen.getByRole("alert").textContent).toContain("Tailscale is not running. Start it.");
  expect(screen.queryByText(ADDRESS)).toBeNull();
  expect(access().getAttribute("aria-checked")).toBe("true");
  now = remote();
  await wait(2_000);
  expect(screen.queryByRole("alert")).toBeNull();
  screen.getByText(ADDRESS);
});

test("an address that Tailscale asks to open is a link, and no other one is", async () => {
  now = remote({ state: "problem", address: null, message: "Get it from https://tailscale.com/download, open https://login.tailscale.com/f/serve?node=abc. "
    + "Not https://example.com/x, https://tailscale.com.example.com/x, https://a.tailscale.com/x or http://tailscale.com/x." });
  await open();
  const links = screen.getAllByRole<HTMLAnchorElement>("link");
  expect(links.map((link) => link.getAttribute("href"))).toEqual(["https://tailscale.com/download", "https://login.tailscale.com/f/serve?node=abc"]);
  for (const { target, rel } of links) expect([target, rel]).toEqual(["_blank", "noreferrer"]);
  expect(screen.getByRole("alert").textContent).toContain("node=abc. Not https://example.com/x,");
});

test("turning off says so only once the app says so, and a second press does nothing", async () => {
  await open();
  let answer = () => {};
  vi.mocked(api.turnRemote).mockReturnValue(new Promise((resolve) => { answer = () => { now = remote({ state: "off", wanted: false }); resolve(null); }; }));
  await press("Open the chat on phone and laptop", "switch");
  await press("Open the chat on phone and laptop", "switch");
  expect(vi.mocked(api.turnRemote).mock.calls).toEqual([[false]]);
  screen.getByText("On. Your paired devices can open the chat.");
  await act(async () => answer());
  await wait();
  screen.getByText("Off. The chat opens only on this PC.");
});

test("a code is shown large, can be read aloud, and says how long it works", async () => {
  await open();
  await press("Add a device");
  expect(screen.getByText("ABCD-2345").getAttribute("aria-hidden")).toBe("true");
  expect(screen.getAllByRole("status").map((part) => part.textContent)).toContain("The code is A B C D, 2 3 4 5.");
  screen.getByText("5:00 left");
  await wait(28_000);
  screen.getByText("4:32 left");
  now.code = null;
  await press("Make a new code"); // the same button, so the keyboard keeps its place
  expect(api.newCode).toHaveBeenCalledTimes(2);
});

test("the QR code is of the address, also while a code is shown", async () => {
  await open();
  const before = screen.getByRole("img").innerHTML;
  await press("Add a device");
  expect(screen.getAllByRole("img")).toHaveLength(1);
  expect(screen.getByRole("img").innerHTML).toBe(before);
});

test("a device that pairs shows up by itself, and the code goes away", async () => {
  await open();
  await press("Add a device");
  const shown = now;
  vi.mocked(api.listDevices).mockImplementationOnce(async () => { // it pairs between the two questions
    now = { ...shown, code: null };
    devices = [browser, device("p", "iPhone", { last_seen: null })];
    return devices;
  });
  await wait(2_000);
  expect(rows()).toHaveLength(2);
  within(rows()[1]).getByText("iPhone");
  within(rows()[1]).getByText("Not used yet");
  expect(screen.getByText("iPhone is paired.").className).toBe("good");
  expect(screen.queryByText("ABCD-2345")).toBeNull();
  await wait(2_000);
  screen.getByText("iPhone is paired.");
  screen.getByRole("button", { name: "Add a device" });
});

test("a code that ran out or was tried too often says so", async () => {
  await open();
  await press("Add a device");
  now.code = null;
  await wait(2_000);
  screen.getByText("That code can't be used any more. Make a new one.");
  await press("Add a device");
  expect(screen.queryByText("That code can't be used any more. Make a new one.")).toBeNull();
});

test("each device says when it was used, and Remove asks once", async () => {
  devices = [browser, device("p", "iPhone", { last_seen: "2026-12-31T09:00:00+00:00" }), device("l", "Windows laptop")];
  await open();
  within(rows()[0]).getByText("This browser");
  within(rows()[0]).getByText("Used just now");
  within(rows()[1]).getByText("Used 3 hours ago");
  within(rows()[2]).getByText("Used on December 30");
  await press("Remove iPhone");
  expect(api.removeDevice).not.toHaveBeenCalled();
  screen.getByText("Remove iPhone? It has to be paired again to open the chat.");
  expect(document.activeElement?.textContent).toBe("Cancel");
  await press("Cancel");
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Remove iPhone" }));
  await press("Remove iPhone");
  vi.mocked(api.removeDevice).mockImplementation(async () => { devices = [browser, devices[2]]; return null; });
  await press("Remove");
  expect(vi.mocked(api.removeDevice).mock.calls).toEqual([["p"]]);
  expect(rows()).toHaveLength(2);
  expect(document.activeElement).toBe(screen.getByRole("heading", { name: "Devices" }));
});

test("removing this very browser says what that means", async () => {
  await open();
  await press("Remove Browser on this PC");
  screen.getByText("Remove this browser? You then have to start the chat from its shortcut again.");
});

test("when Tailscale asks to sign in again, and starting with Windows", async () => {
  await open();
  screen.getByText("Tailscale asks this PC to sign in again on March 12, 2027.");
  vi.mocked(api.startWithWindows).mockImplementation(async (on) => { now = remote({ starts_with_windows: on }); return null; });
  await press("Start with Windows", "switch");
  expect(vi.mocked(api.startWithWindows).mock.calls).toEqual([[true]]);
  expect(screen.getByRole("switch", { name: "Start with Windows" }).getAttribute("aria-checked")).toBe("true");
});

test("where it cannot start with Windows, that is not offered, and no date means no line", async () => {
  now = remote({ starts_with_windows: null, key_expires: null });
  await open();
  expect(screen.queryByRole("switch", { name: "Start with Windows" })).toBeNull();
  expect(screen.queryByText(/sign in again/)).toBeNull();
});

test("what failed is said", async () => {
  await open();
  vi.mocked(api.newCode).mockRejectedValueOnce(failure("Turn on phone and laptop access first."));
  await press("Add a device");
  expect(screen.getByRole("alert").textContent).toBe("Turn on phone and laptop access first.");
});

const offline = () => new api.ApiError("offline", "The app is not running.", 0);

test("a lost app is said after the third failure, and an open question stays all the while", async () => {
  devices = [browser, device("p", "iPhone")];
  await open();
  await press("Remove iPhone");
  vi.mocked(api.getRemote).mockRejectedValue(offline());
  await wait(4_000);
  expect(screen.queryByRole("alert")).toBeNull();
  await wait(2_000);
  expect(screen.getByRole("alert").textContent).toBe("The app is not running.");
  screen.getByText(/^Remove iPhone\?/);
  vi.mocked(api.removeDevice).mockRejectedValue(offline());
  await press("Remove");
  expect(screen.getAllByText("The app is not running.")).toHaveLength(1);
  vi.mocked(api.getRemote).mockImplementation(async () => now);
  vi.mocked(api.removeDevice).mockResolvedValue(null);
  await press("Remove iPhone");
  await press("Remove");
  expect(screen.queryByRole("alert")).toBeNull();
  vi.mocked(api.getRemote).mockRejectedValueOnce(offline());
  await wait(2_000);
  expect(screen.queryByRole("alert")).toBeNull(); // it counts from the start again
});

test("the first answer that fails is said at once, and so is being signed out, which leaves nothing", async () => {
  vi.mocked(api.getRemote).mockRejectedValueOnce(offline());
  await open();
  screen.getByText("The app is not running.");
  await wait(2_000);
  screen.getByText(ADDRESS);
  vi.mocked(api.getRemote).mockRejectedValue(new api.ApiError("signed_out", "Start the chat on your PC to sign in here.", 401));
  await wait(2_000);
  screen.getByText("Start the chat on your PC to sign in here.");
  expect(screen.queryByText(ADDRESS)).toBeNull();
});

test("what the app has to say while it is on is shown with the address, which can be slow at first", async () => {
  now = remote({ message: "This PC's name in Tailscale changed. Pair your devices again." });
  await open();
  screen.getByText("On. Your paired devices can open the chat.");
  screen.getByText("This PC's name in Tailscale changed. Pair your devices again.");
  screen.getByText("The first time can take half a minute.");
});

test("nothing is asked any more once it is closed", async () => {
  const onClosed = vi.fn();
  await open(onClosed);
  await press("Close");
  expect(onClosed).toHaveBeenCalledTimes(1);
  cleanup();
  const asked = vi.mocked(api.getRemote).mock.calls.length;
  await wait(20_000);
  expect(api.getRemote).toHaveBeenCalledTimes(asked);
});
