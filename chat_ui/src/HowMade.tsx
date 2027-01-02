import { isOutside } from "./outside";
import { isRunning } from "./states";
import type { Message } from "./types";

const MISSING = "not measured";

type Props = { message: Message; label: string; byGoogle?: boolean | null }; // null while that is not known

/** Where an answer came from and what it took. */
export function HowMade({ message, label, byGoogle = false }: Props) {
  const measured = (text: string) => (isRunning(message) ? "Not finished yet" : text);
  const { files } = message.searched;
  const sent = message.sent_out.toLocaleString("en-US");
  const rows: [string, string][] = [
    ["Model", label],
    ["Ran on", byGoogle === null ? "Not known yet" : !byGoogle ? isOutside() ? "Your desktop" : "This PC"
      : isRunning(message) ? "Google's servers" : message.sent_out === 0 ? "No model was asked"
        : message.content ? "Google's servers" : "Google's servers were asked"],
    ["Thinking", message.thinking ? "On" : "Off"],
    ...(byGoogle ? [] : [["Loading time", measured(message.load_s === 0 ? "Already loaded" : seconds(message.load_s))] as [string, string]]),
    ["Reading time", measured(seconds(message.read_s))],
    ["Total time", measured(seconds(message.total_s))],
    ["Tokens", measured(tokens(message.prompt_tokens, message.completion_tokens))],
    ...(files === undefined ? [] : [["Files searched", files.toLocaleString("en-US")] as [string, string]]),
    ["Requests to Google", byGoogle !== false ? measured(sent) : sent],
  ];
  return (
    <dl className="how-made">
      {rows.map(([name, value]) => <div key={name}><dt className="muted">{name}</dt><dd>{value}</dd></div>)}
    </dl>
  );
}

const isNumber = (value: number | null | undefined): value is number => Number.isFinite(value);

function seconds(value: number | null): string {
  if (!isNumber(value)) return MISSING;
  return value < 0.05 ? "under 0.1 seconds" : `${value.toFixed(1)} seconds`;
}

function tokens(read: number | null, written: number | null): string {
  if (!isNumber(read) && !isNumber(written)) return MISSING;
  const part = (value: number | null, what: string) =>
    (isNumber(value) ? `${value.toLocaleString("en-US")} ${what}` : `${what} ${MISSING}`);
  return `${part(read, "read")}, ${part(written, "written")}`;
}
