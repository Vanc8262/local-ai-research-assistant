import katex, { type KatexOptions } from "katex";
import { useCallback, useMemo } from "react";

/** A formula as math. What KaTeX cannot draw, or should not, is shown as the model wrote it. */
export function Formula({ raw, tex, block }: { raw: string; tex: string | null; block: boolean }) {
  const drawn = useMemo(() => (tex === null ? null : draw(tex, block)), [tex, block]);
  const put = useCallback((place: HTMLElement | null) => {
    if (drawn) place?.replaceChildren(drawn);
  }, [drawn]);
  if (!drawn) return <span className="plain">{raw}</span>;
  return <span key="drawn" className={block ? "formula-frame" : undefined} data-raw={raw} ref={put} />;
}

// Elements in each other. A real formula has up to about 60, and near 900 the browser's tab crashes.
const DEEPEST = 100;
// Links, pictures and attributes, and new commands: a few of those can stand for a formula of millions of signs.
// \verb could hide one of them.
const NOT_DRAWN = /\\(href|url|includegraphics|html[a-z]*|[gex]?def|let|futurelet|global|long|verb|(new|renew|provide)command)(?![a-z])/i;
// The page's own colours only, which can be read in both looks.
const NO_COLOURS = { "\\color": "\\@secondoftwo{#1}{}", "\\textcolor": "\\@secondoftwo{#1}{{#2}}",
  "\\colorbox": "\\@secondoftwo{#1}{\\text{#2}}", "\\fcolorbox": "\\@secondoftwo{#1#2}{\\text{#3}}" };

type Piece = { attributes?: Record<string, string>; children?: Piece[] };
// What katex.render uses itself. Its types leave it out, so the version is pinned and formulas.test.tsx watches it.
const { __renderToDomTree: plan } = katex as unknown as
  { __renderToDomTree: (tex: string, options: KatexOptions) => Piece & { toNode(): HTMLElement } };

function draw(tex: string, block: boolean): Element | null {
  if (NOT_DRAWN.test(tex.replaceAll("\\\\", " "))) return null; // \\let is a line break and "let"
  try {
    const pieces = plan(tex, { displayMode: block, throwOnError: true, strict: "ignore", trust: false,
      maxExpand: 500, maxSize: 20, errorColor: "currentColor", macros: { ...NO_COLOURS } });
    if (!prepare(pieces)) return null;
    const drawn = pieces.toNode();
    // The MathML beside it is only heard, so it needs no styles.
    for (const piece of drawn.querySelectorAll<HTMLElement | SVGElement>(".katex-html [data-style]")) {
      piece.style.cssText = piece.dataset.style!;
      delete piece.dataset.style;
    }
    return drawn;
  } catch {
    return null;
  }
}

/** Says no to what is too deep. KaTeX sets most styles one by one, which the page's security policy allows, but a few, as
    the width of the arrow of \vec, as an attribute, which it blocks. Those wait under another name. */
function prepare(top: Piece): boolean {
  let level = [top];
  for (let depth = 0; level.length > 0; depth++) {
    if (depth > DEEPEST) return false;
    for (const { attributes } of level) {
      if (!attributes?.style) continue;
      attributes["data-style"] = attributes.style;
      delete attributes.style;
    }
    level = level.flatMap((piece) => piece.children ?? []);
  }
  return true;
}
