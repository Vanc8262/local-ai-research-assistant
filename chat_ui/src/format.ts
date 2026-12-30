/* Numbers and names as the page writes them. */
import type { Status } from "./types";

/** "1 second", "17 seconds": rounded, and never 0. */
export function count(amount: number, unit: string): string {
  const whole = Math.max(1, Math.round(amount));
  return `${whole} ${unit}${whole === 1 ? "" : "s"}`;
}

/** "7.3", "12": sizes of files and memory alike, as Windows counts them. */
export const gigabytes = (bytes: number) => String(Number((bytes / 1024 ** 3).toFixed(1)) || "under 0.1");

/** The name of a model, also of one that has been removed since. */
export function labelOf(id: string | null, status: Status | null): string {
  const known = [...(status?.models ?? []), ...(status?.missing ?? [])].find((model) => model.id === id);
  return known?.label ?? id ?? "Unknown model";
}
