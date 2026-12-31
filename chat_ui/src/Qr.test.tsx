import { cleanup, render, screen } from "@testing-library/react";
import qrcode from "qrcode-generator";
import { afterEach, expect, test } from "vitest";
import { ADDRESS } from "./fixtures";
import { Qr } from "./Qr";
import styles from "./theme.css?raw";

afterEach(cleanup);

test("the drawing has each dark module of the address in its place, inside four empty ones", () => {
  render(<Qr text={ADDRESS} label="QR code of the address" />);
  const code = qrcode(0, "M");
  code.addData(ADDRESS);
  code.make();
  const size = code.getModuleCount();
  const drawing = screen.getByRole("img", { name: "QR code of the address" });
  expect(drawing.getAttribute("viewBox")).toBe(`0 0 ${size + 8} ${size + 8}`);
  const drawn = new Set<string>();
  for (const [, x, y, width] of drawing.querySelector("path")!.getAttribute("d")!.matchAll(/M(\d+) (\d+)h(\d+)v1h-\d+z/g)) {
    for (let step = 0; step < Number(width); step += 1) drawn.add(`${Number(x) + step} ${y}`);
  }
  const dark = new Set<string>();
  for (let row = 0; row < size; row += 1) {
    for (let column = 0; column < size; column += 1) if (code.isDark(row, column)) dark.add(`${column + 4} ${row + 4}`);
  }
  expect(drawn).toEqual(dark);
});

test("it is dark on white in both looks", () => {
  for (const name of ["ink", "paper"]) {
    const values = [...styles.matchAll(new RegExp(`--${name}: (#\\w{6});`, "g"))].map(([, value]) => value);
    expect(values).toHaveLength(2);
    expect(values[0]).toBe(values[1]);
  }
  expect(styles).toContain("--paper: #FFFFFF;");
});
