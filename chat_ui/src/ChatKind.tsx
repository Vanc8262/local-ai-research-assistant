import { thePC } from "./google";
import type { Privacy } from "./types";

type Props = {
  kind: Privacy;
  locked: boolean; // while the first question is on its way, or the chat is being changed
  onKind: (kind: Privacy) => void;
};

/** Above the message box, until the first question of a chat in a public project: what the chat will be. */
export function ChatKind({ kind, locked, onKind }: Props) {
  const choice = (value: Privacy, text: string) => (
    <label className="check">
      <input type="radio" name="chat-kind" checked={kind === value} aria-disabled={locked || undefined}
        onChange={() => { if (!locked) onKind(value); }} />
      <span>{text}</span>
    </label>
  );
  return (
    <fieldset className="chat-kind">
      <legend className="for-screen-readers">What this chat will be</legend>
      {choice("public", "Public chat: Gemini can be used, and only what may leave the PC is read")}
      {choice("private", `Private chat: reads everything, on ${thePC()} only`)}
    </fieldset>
  );
}
