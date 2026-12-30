/* Follows server-sent events with fetch, because EventSource cannot send the page key. */

export type StreamEvent = { id: number; kind: string; data: string };
/** Why following ended: the last event came, the caller left, or the app answered 401 or 404. */
export type Ending = "end" | "left" | "signed_out" | "gone";

const FIRST_PAUSE_MS = 500;
const LONGEST_PAUSE_MS = 10_000;

/** Gives `take` each event once and in order, connecting again after a lost connection until the "end" event.
    `connect` gets the number of the last event taken, or null at first. */
export async function followStream(
  connect: (last: number | null) => Promise<Response>, take: (event: StreamEvent) => void, signal: AbortSignal,
): Promise<Ending> {
  let last: number | null = null;
  let pause = FIRST_PAUSE_MS;
  while (!signal.aborted) {
    const response: Response | null = await connect(last).catch(() => null);
    if (signal.aborted) return "left";
    if (!response?.ok) response?.body?.cancel().catch(() => {});
    if (response?.status === 401) return "signed_out";
    if (response?.status === 404) return "gone";
    const reader: ReadableStreamDefaultReader<Uint8Array> | undefined = response?.ok ? response.body?.getReader() : undefined;
    const parse = eventParser();
    while (reader) {
      const part = await reader.read().catch(() => null); // null: the connection was lost
      if (!part || part.done || signal.aborted) break;
      for (const event of parse(part.value)) {
        if (last !== null && event.id <= last) continue;
        last = event.id;
        pause = FIRST_PAUSE_MS;
        take(event);
        if (event.kind === "end") {
          reader.cancel().catch(() => {});
          return "end";
        }
        if (signal.aborted) return "left";
      }
    }
    // Also after a stream that closed without its end: the app could not save it yet, and is asked again.
    await sleep(pause, signal);
    pause = Math.min(pause * 2, LONGEST_PAUSE_MS);
  }
  return "left";
}

/** Takes the bytes as they arrive, cut anywhere, and returns the events that are complete by now. */
export function eventParser(): (bytes: Uint8Array) => StreamEvent[] {
  const decoder = new TextDecoder();
  let rest = "";
  let fields: Record<string, string> = {};
  return (bytes) => {
    const lines = (rest + decoder.decode(bytes, { stream: true })).split("\n");
    rest = lines.pop()!;
    const events: StreamEvent[] = [];
    for (const line of lines.map((text) => text.replace(/\r$/, ""))) {
      if (line === "") {
        if (fields.data !== undefined) events.push({ id: Number(fields.id), kind: fields.event, data: fields.data });
        fields = {};
      } else if (!line.startsWith(":")) {
        const [, name, value] = /^([^:]*):? ?(.*)$/s.exec(line)!;
        fields[name] = name === "data" && fields.data !== undefined ? `${fields.data}\n${value}` : value;
      }
    }
    return events;
  };
}

function sleep(ms: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve) => {
    function done() {
      window.clearTimeout(timer);
      signal.removeEventListener("abort", done);
      resolve();
    }
    const timer = window.setTimeout(done, ms);
    signal.addEventListener("abort", done);
    if (signal.aborted) done();
  });
}
