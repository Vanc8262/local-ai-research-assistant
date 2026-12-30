/* A chat's messages form a tree: a retry or an edit adds a sibling. The API lists them oldest first. */
import type { Message } from "./types";

/** The messages from the first question down to `leafId`: what the page shows. */
export function branchTo(messages: Message[], leafId: string | null): Message[] {
  const byId = new Map(messages.map((message) => [message.id, message]));
  const branch: Message[] = [];
  let next = leafId === null ? undefined : byId.get(leafId);
  while (next) {
    branch.push(next);
    next = next.parent_id === null ? undefined : byId.get(next.parent_id);
  }
  return branch.reverse();
}

/** The message and the others that share its parent, oldest first. */
export function siblings(messages: Message[], id: string): Message[] {
  const message = messages.find((other) => other.id === id);
  return message ? messages.filter((other) => other.parent_id === message.parent_id) : [];
}

/** Where the conversation under this message was last continued, or the message itself. */
export function newestLeaf(messages: Message[], id: string): string {
  const below = new Set([id]);
  let newest = id;
  for (const message of messages) { // oldest first, so a parent always comes before what is under it
    if (message.parent_id !== null && below.has(message.parent_id)) {
      below.add(message.id);
      newest = message.id;
    }
  }
  return newest;
}
