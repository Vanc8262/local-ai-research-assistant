import { expect, test } from "vitest";
import page from "../index.html?raw";
import icon192 from "../public/icon-192.png?inline";
import icon512 from "../public/icon-512.png?inline";
import manifestText from "../public/manifest.webmanifest?raw";

/** Width and height from the first chunk of a PNG. */
function size(address: string): string {
  const bytes = Uint8Array.from(atob(address.split(",")[1]), (letter) => letter.charCodeAt(0));
  expect(String.fromCharCode(...bytes.slice(1, 4))).toBe("PNG");
  const view = new DataView(bytes.buffer);
  return `${view.getUint32(16)}x${view.getUint32(20)}`;
}

test("the manifest makes the page installable", () => {
  const manifest = JSON.parse(manifestText);
  expect(manifest).toMatchObject({ name: "Local chat", id: "/", start_url: "/", display: "standalone",
    background_color: "#FFFFFF", theme_color: "#EDF2F7" });
  const icons = manifest.icons.map((icon: { src: string; sizes: string }) => [icon.src, icon.sizes]);
  expect(icons).toEqual([["/icon-192.png", size(icon192)], ["/icon-512.png", size(icon512)]]);
  expect(icons.map((icon: string[]) => icon[1])).toEqual(["192x192", "512x512"]);
});

test("the browser's own writing tools, which can send text away, are off and no field turns them on", () => {
  const html = new DOMParser().parseFromString(page, "text/html").documentElement;
  expect(["spellcheck", "writingsuggestions", "translate"].map((name) => html.getAttribute(name))).toEqual(["false", "false", "no"]);
  const parts = Object.values(import.meta.glob<string>("./*.tsx", { query: "?raw", import: "default", eager: true }));
  expect(parts.length).toBeGreaterThan(10);
  for (const part of parts.filter((text) => !text.includes("vitest"))) {
    expect(part).not.toMatch(/spellcheck|writingsuggestions|translate=|contenteditable/i);
  }
});

test("the page has nothing its security policy blocks", () => {
  const html = new DOMParser().parseFromString(page, "text/html");
  expect(html.querySelectorAll("style, [style], script:not([src])")).toHaveLength(0);
  expect(html.querySelector("link[rel=manifest]")!.getAttribute("crossorigin")).toBe("use-credentials");
});

test("the page may use the whole screen, and gives way to the on-screen keyboard", () => {
  const html = new DOMParser().parseFromString(page, "text/html");
  const viewport = html.querySelector<HTMLMetaElement>("meta[name=viewport]")!.content.split(", ");
  expect(viewport).toEqual(["width=device-width", "initial-scale=1", "viewport-fit=cover", "interactive-widget=resizes-content"]);
});
