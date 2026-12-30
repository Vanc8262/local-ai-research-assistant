/* Numbers and names as the page writes them. */
import type { Status } from "./types";

/** "1 second", "17 seconds": rounded, and never 0. */
export function count(amount: number, unit: string): string {
  const whole = Math.max(1, Math.round(amount));
  return `${whole} ${unit}${whole === 1 ? "" : "s"}`;
}

/** The name of a model, also of one that has been removed since. */
export function labelOf(id: string | null, status: Status | null): string {
  const known = [...(status?.models ?? []), ...(status?.missing ?? [])].find((model) => model.id === id);
  return known?.label ?? id ?? "Unknown model";
}
