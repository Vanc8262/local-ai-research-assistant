/* The two sets of colours in theme.css: they are complete, readable, and the only colours there are. */
import { expect, test } from "vitest";
import styles from "./theme.css?raw";

const css = styles.replace(/\/\*[\s\S]*?\*\//g, "");
const SETS = { light: /^:root \{([^}]*)\}/m, dark: /^:root\[data-look="dark"\] \{([^}]*)\}/m };
const set = (look: keyof typeof SETS) => SETS[look].exec(css)![1];
const colours = (look: keyof typeof SETS) =>
  Object.fromEntries([...set(look).matchAll(/--([\w-]+): (#\w{6});/g)].map(([, name, value]) => [name, value]));

function light(colour: string): number {
  const [red, green, blue] = [1, 3, 5].map((at) => parseInt(colour.slice(at, at + 2), 16) / 255)
    .map((part) => (part <= 0.04045 ? part / 12.92 : ((part + 0.055) / 1.055) ** 2.4));
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}
function contrast(one: string, other: string): number {
  const [low, high] = [light(one), light(other)].sort((a, b) => a - b);
  return (high + 0.05) / (low + 0.05);
}

const TEXT: [string, string[]][] = [
  ["text", ["bg", "panel", "field", "code", "line"]], // line: a chat's row under the pointer
  ["muted", ["bg", "panel", "field", "code", "line"]],
  ["accent", ["bg", "panel", "field", "line"]],
  ["good", ["bg"]],
  ["warn", ["bg", "panel"]],
  ["on-accent", ["accent"]],
];
const EDGES: [string, string[]][] = [
  ["edge", ["bg", "panel", "field"]], // of fields, on what is around them and what is in them
  ["accent", ["bg", "panel", "field", "line"]], // the focus ring, a chosen button, and the meter on its track
  ["warn", ["bg", "panel"]], // beside a problem
];

test.each(["light", "dark"] as const)("the %s look can be read", (look) => {
  const all = colours(look);
  for (const [pairs, least] of [[TEXT, 4.5], [EDGES, 3]] as const) {
    for (const [front, backs] of pairs) {
      for (const back of backs) expect(contrast(all[front], all[back]), `${front} on ${back}`).toBeGreaterThanOrEqual(least);
    }
  }
});

test("both looks have the same names, and say which they are to the browser", () => {
  const names = (look: keyof typeof SETS) => [...set(look).matchAll(/--[\w-]+(?=:)/g)].map(([name]) => name);
  expect(names("dark")).toEqual(names("light"));
  expect(set("light")).toContain("color-scheme: light;");
  expect(set("dark")).toContain("color-scheme: dark;");
});

// Every colour that CSS knows by name. The system's colours, transparent and currentColor are not among them.
const NAMED = `aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown burlywood
  cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen
  darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen darkslateblue
  darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite
  forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory
  khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen
  lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime
  limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue
  mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive
  olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum
  powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue
  slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke
  yellow yellowgreen`.split(/\s+/);

test("no colour is written outside the two sets, and every name that is used is in them", () => {
  const rest = css.replace(SETS.light, "").replace(SETS.dark, "");
  expect(rest.match(/#[\da-f]{3,8}\b|\b(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(/gi)).toBeNull();
  // Names are looked for in values only, so a class or a property may have one in it, as white-space does.
  const values = [...rest.matchAll(/[\w-]+\s*:\s*([^;{}]+)(?=[;}])/g)].map(([, value]) => value.replace(/"[^"]*"|var\([\w-]+/g, ""));
  expect(values.join(" ; ").match(new RegExp(`(?<![\\w-])(${NAMED.join("|")})(?![\\w-])`, "gi"))).toBeNull();
  const known = [...set("light").matchAll(/(--[\w-]+):/g), ...rest.matchAll(/@property (--[\w-]+)/g)].map(([, name]) => name);
  expect([...new Set([...rest.matchAll(/var\((--[\w-]+)/g)].map(([, name]) => name))].filter((name) => !known.includes(name))).toEqual([]);
});
