/* Numbers and names as the page writes them. */
import type { Status } from "./types";

/** "1 second", "17 seconds": rounded, and never 0. */
export function count(amount: number, unit: string): string {
  const whole = Math.max(1, Math.round(amount));
  return `${whole} ${unit}${whole === 1 ? "" : "s"}`;
}

/** "7.3", "12": as Windows counts them. */
export const gigabytes = (bytes: number) => String(Number((bytes / 1024 ** 3).toFixed(1)) || "under 0.1");

const GB = 1024 ** 3;
const inMB = (bytes: number) => Math.round(bytes / 1024 ** 2);

/** "7.3 GB", "45 MB": the size of a file. */
export const fileSize = (bytes: number) => (bytes < GB ? `${Math.max(1, inMB(bytes))} MB` : `${gigabytes(bytes)} GB`);

/** "3.0 of 7.3 GB", "12 of 45 MB": always one decimal, so the text does not jump while it counts. */
export const progress = (done: number, total: number) =>
  (total < GB ? `${inMB(done)} of ${Math.max(1, inMB(total))} MB` : `${(done / GB).toFixed(1)} of ${(total / GB).toFixed(1)} GB`);

/** The name of a model, also of one that has been removed since. */
export function labelOf(id: string | null, status: Status | null): string {
  const known = [...(status?.models ?? []), ...(status?.missing ?? [])].find((model) => model.id === id);
  return known?.label ?? id ?? "Unknown model";
}
