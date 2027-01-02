import { useEffect, useRef, useState } from "react";
import { ApiError, getLeaving } from "./api";
import type { HeldFile, Leaving } from "./types";
import { onWake } from "./wake";

export type FileName = Pick<HeldFile, "place_id" | "path">;
export const nameKey = ({ place_id, path }: FileName) => `${place_id} ${path}`;

/** What may leave the PC of one project, looked at again when anything has changed. A look can take half a minute, so
    there is one at a time, and `fresh` is false from the moment that what is shown may be old. Not before `waiting` is
    over. `revision` is the status's, and undefined while the app cannot be reached. */
export function useLeaving(projectId: string, revision: number | undefined, waiting = false) {
  const [leaving, setLeaving] = useState<Leaving | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [fresh, setFresh] = useState(false);
  const wanted = useRef(0); // the looks that were asked for
  const acted = useRef(0); // and what was released or taken back here
  const atWork = useRef(false);
  const mounted = useRef(true);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);

  function look() {
    if (document.visibilityState === "hidden") return; // onWake looks again
    wanted.current += 1;
    setFresh(false);
    setProblem(null);
    if (!atWork.current) run();
  }

  async function run() {
    atWork.current = true;
    let turn: number;
    let failed: string | null;
    do {
      turn = wanted.current;
      failed = null;
      const before = acted.current;
      try {
        const found = await getLeaving(projectId);
        if (before === acted.current) setLeaving(found); // else it would undo that on the page
      } catch (error) {
        if (!(error instanceof ApiError)) throw error;
        failed = error.message;
      }
    } while (turn !== wanted.current && mounted.current);
    atWork.current = false;
    setProblem(failed);
    setFresh(failed === null);
  }

  useEffect(() => {
    setFresh(false);
    if (revision === undefined || waiting) return;
    look();
    return onWake(look);
  }, [projectId, revision, waiting]);

  /** These were released, or taken back. */
  function mark(files: FileName[], released: boolean) {
    const names = new Set(files.map(nameKey));
    acted.current += 1;
    setLeaving((old) => {
      if (!old) return old;
      const [from, to] = released ? [old.held, old.released] : [old.released, old.held];
      const rest = from.filter((file) => !names.has(nameKey(file)));
      const moved = [...from.filter((file) => names.has(nameKey(file))).map((file) => ({ ...file, released })), ...to];
      return { ...old, ...(released ? { held: rest, released: moved } : { held: moved, released: rest }) };
    });
    look();
  }

  const offline = revision === undefined;
  return { leaving, fresh: fresh && !offline, problem: offline ? null : problem, looking: !offline && !fresh && problem === null, offline,
    look, mark };
}
