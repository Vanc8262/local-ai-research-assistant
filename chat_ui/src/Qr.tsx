import qrcode from "qrcode-generator";
import { useMemo } from "react";

const QUIET = 4; // empty modules around it, which cameras need

/** A QR code, drawn from its modules. */
export function Qr({ text, label }: { text: string; label: string }) {
  const { path, size } = useMemo(() => drawn(text), [text]);
  return (
    <svg className="qr" role="img" aria-label={label} viewBox={`0 0 ${size} ${size}`} shapeRendering="crispEdges">
      <rect className="qr-paper" width={size} height={size} />
      <path className="qr-ink" d={path} />
    </svg>
  );
}

/** One flat box for each run of dark modules in a row. */
function drawn(text: string): { path: string; size: number } {
  const code = qrcode(0, "M"); // 0: as small as the text allows
  code.addData(text);
  code.make();
  const count = code.getModuleCount();
  let path = "";
  for (let row = 0; row < count; row += 1) {
    for (let start = 0; start < count; start += 1) {
      let end = start;
      while (end < count && code.isDark(row, end)) end += 1;
      if (end === start) continue;
      path += `M${start + QUIET} ${row + QUIET}h${end - start}v1h-${end - start}z`;
      start = end;
    }
  }
  return { path, size: count + 2 * QUIET };
}
