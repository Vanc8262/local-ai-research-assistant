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

const MINUTE = 60_000;
const DAY = 24 * 60 * MINUTE;

/** "December 30", with the year when it is another one. */
export function dayOf(time: string): string {
  const day = new Date(time);
  const year = day.getFullYear() === new Date().getFullYear() ? {} : { year: "numeric" as const };
  return day.toLocaleDateString("en-US", { month: "long", day: "numeric", ...year });
}

/** "4:05 PM" */
export const timeOf = (time: string) => new Date(time).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });

/** "3:40 PM" today, "Tuesday, 3:40 PM" within the last week, and before that the date. */
export function sinceWhen(time: string): string {
  const day = (of: Date) => new Date(of.getFullYear(), of.getMonth(), of.getDate()).getTime();
  const ago = Math.round((day(new Date()) - day(new Date(time))) / DAY); // rounded: a day can have 23 or 25 hours
  if (ago <= 0) return timeOf(time);
  return ago < 7 ? `${new Date(time).toLocaleDateString("en-US", { weekday: "long" })}, ${timeOf(time)}` : dayOf(time);
}

/** When a device was last used. The app notes that once a minute. */
export function lastUsed(time: string | null): string {
  if (time === null) return "Not used yet";
  const ago = Date.now() - Date.parse(time);
  if (ago < 2 * MINUTE) return "Used just now";
  if (ago < 60 * MINUTE) return `Used ${count(ago / MINUTE, "minute")} ago`;
  return ago < DAY ? `Used ${count(ago / 60 / MINUTE, "hour")} ago` : `Used on ${dayOf(time)}`;
}

/** "4:32" */
export function timeLeft(ms: number): string {
  const seconds = Math.max(0, Math.ceil(ms / 1_000));
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

/** The name of a model, also of one that has been removed since. */
export function labelOf(id: string | null, status: Status | null): string {
  const known = [...(status?.models ?? []), ...(status?.cloud ?? []), ...(status?.missing ?? [])].find((model) => model.id === id);
  return known?.label ?? id ?? "Unknown model";
}

/** "1 file", "4,120 files": exact, also 0. */
export const number = (amount: number, unit: string) => `${amount.toLocaleString("en-US")} ${unit}${amount === 1 ? "" : "s"}`;

/** "app, docs and notes" */
export const inWords = (names: string[]) => [names.slice(0, -1).join(", "), names.at(-1)].filter(Boolean).join(" and ");

/** "120 of 4,000 read" */
export const readSoFar = (done: number, of: number) => `${done.toLocaleString("en-US")} of ${of.toLocaleString("en-US")} read`;
