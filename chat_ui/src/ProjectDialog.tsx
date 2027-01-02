import { useEffect, useId, useRef, useState } from "react";
import { ApiError, getProject, pickFolder, type ProjectBody } from "./api";
import { DOUBLE_CLICK_MS, PublicMark } from "./GoPublic";
import { madeMeanwhile } from "./google";
import type { OpenProject, Privacy, ProjectPlace } from "./types";

const MAX_INSTRUCTIONS = 4_000; // characters, and the others as in api.py too
const MAX_PLACES = 20;
const MANY_RULES = 10;

type Props = {
  id: string | null; // of the project to edit; null makes a new one
  onSave: (body: ProjectBody & { privacy?: Privacy }) => Promise<ApiError | null>; // why it was refused, or null
  onClosed: () => void;
};

/** A place as the dialog has it. An empty path is no place. */
type DraftPlace = Pick<ProjectPlace, "kind" | "data_files"> & { key: string; path: string; was: ProjectPlace | null };
type Draft = { name: string; topic: string; instructions: string; places: DraftPlace[] };
/** Without a key it is not about one place. */
type Trouble = { text: string; key?: string };

const emptyPlace = (kind: ProjectPlace["kind"]): DraftPlace =>
  ({ key: crypto.randomUUID(), kind, path: "", data_files: false, was: null });
const NEW = (): Draft => ({ name: "", topic: "", instructions: "", places: [emptyPlace("folder")] });

function draftOf({ name, topic, instructions = "", places }: OpenProject): Draft {
  const known = places.map((place) => ({ key: place.id, kind: place.kind, path: place.path ?? "", data_files: place.data_files, was: place }));
  return { name, topic, instructions, places: known.some(({ kind }) => kind === "folder") ? known : [emptyPlace("folder"), ...known] };
}

const MOST_SHOWN = 200; // characters of a text that was changed meanwhile

/** What is not as it was loaded, and not as it is typed here either: saving would put what is typed in its place. */
function othersChanges(loaded: OpenProject, found: OpenProject, typed: Draft): string[] {
  const placesOf = (places: { path?: string; data_files: boolean }[]) =>
    places.filter(({ path }) => path?.trim()).map(({ path, data_files }) => `${path!.trim()}${data_files ? " with data files" : ""}`).join(", ");
  const fields: [string, string, string, string][] = [
    ["Name", loaded.name, found.name, typed.name.trim()],
    ["Topic", loaded.topic, found.topic, typed.topic.trim()],
    ["Instructions", loaded.instructions ?? "", found.instructions ?? "", typed.instructions.trim()],
    ["Folders and repos", placesOf(loaded.places), placesOf(found.places), placesOf(typed.places)],
  ];
  return fields.filter(([, before, now, mine]) => now !== before && now !== mine)
    .map(([name, , now]) => (now === "" ? `${name}, now empty` : letters(now) > MOST_SHOWN ? `${name}, too long to show here` : `${name}, now: ${now}`));
}

/** An unchanged place goes back exactly as it came, so one that is gone now does not stop the rest from being saved.
    With another path it is a new place. */
function sent({ kind, path, data_files, was }: DraftPlace): ProjectBody["places"][number] {
  const typed = path.trim();
  return was && (path === was.path || typed === was.path) ? { id: was.id, kind, name: was.name, path: was.path, data_files }
    : { kind, path: typed, data_files };
}

/** The dialog that makes or edits a project: its name and topic, where it reads from, and its instructions. */
export function ProjectDialog({ id, onSave, onClosed }: Props) {
  const [draft, setDraft] = useState<Draft | null>(() => (id === null ? NEW() : null)); // null until it has arrived
  const [heading, setHeading] = useState(id === null ? "New project" : "Edit project");
  const [privacy, setPrivacy] = useState<Privacy | null>(null); // as shown here; none for a new one
  const isPublic = privacy === "public";
  const [trouble, setTrouble] = useState<Trouble | null>(null); // of the last save or load
  const [pickTrouble, setPickTrouble] = useState<Trouble | null>(null); // of the folder window
  const [changed, setChanged] = useState<{ text: string; others?: string[] } | null>(null); // meanwhile, until it is loaded again
  const [saving, setSaving] = useState(false);
  const [loading, setLoading] = useState(false);
  const [picking, setPicking] = useState<string | null>(null); // the place that the folder window is open for
  const shownAt = useRef(-Infinity); // when it was said what is different by now
  const loaded = useRef<OpenProject | null>(null); // what the typing began with
  const busy = useRef({ saving: false, loading: false, picking: false }); // set at once, so the second press of a double one finds it
  const dialog = useRef<HTMLDialogElement>(null);
  const form = useRef<HTMLFormElement>(null);
  const name = useRef<HTMLInputElement>(null);
  const instructions = useRef<HTMLTextAreaElement>(null);
  const addRepo = useRef<HTMLButtonElement>(null);
  const boxes = useRef(new Map<string, HTMLInputElement>()); // of the paths
  const toFocus = useRef<(() => HTMLElement | null | undefined) | null>(null); // once it is on the page, or can take the keyboard
  const headingId = useId();

  useEffect(() => {
    if (!dialog.current!.open) dialog.current!.showModal();
    if (id === null) name.current?.focus();
    else load(id);
  }, [id]);

  useEffect(() => {
    if (!toFocus.current || saving || loading) return;
    toFocus.current()?.focus();
    toFocus.current = null;
  });

  /** Also again, in place of what is typed. That stays until the answer is there. */
  async function load(project: string) {
    if (busy.current.loading || busy.current.saving) return;
    busy.current.loading = true;
    setLoading(true);
    setTrouble(null);
    try {
      const found = await getProject(project);
      loaded.current = found;
      setDraft(draftOf(found));
      setHeading(`Edit ${found.name}`);
      setPrivacy(found.privacy);
      setPickTrouble(null);
      setChanged(null);
      toFocus.current = () => name.current;
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setTrouble({ text: error.message });
    } finally {
      busy.current.loading = false;
      setLoading(false);
    }
  }

  /** After a refusal: what is typed stays, and only what the dialog says of the project's privacy is made new. Gives what
      to say, and what else was changed: saving again would undo that. */
  async function lookAgain(project: string, refusal: string, typed: Draft): Promise<{ text: string; others?: string[] }> {
    try {
      const found = await getProject(project);
      const others = othersChanges(loaded.current!, found, typed);
      if (others.length > 0 || found.privacy !== privacy) shownAt.current = performance.now();
      if (found.privacy === privacy) return { text: refusal, others };
      setPrivacy(found.privacy);
      return { text: madeMeanwhile(found.privacy), others };
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      return { text: refusal };
    }
  }

  function change(part: Partial<Omit<Draft, "places">>) {
    setDraft((old) => old && { ...old, ...part });
    setTrouble((old) => (old?.key ? old : null));
  }

  function changePlace(key: string, part: Partial<DraftPlace>) {
    setDraft((old) => old && { ...old, places: old.places.map((place) => (place.key === key ? { ...place, ...part } : place)) });
    setTrouble((old) => (old?.key && old.key !== key ? old : null));
    setPickTrouble((old) => (old?.key === key ? null : old));
  }

  function add() {
    const place = emptyPlace("repo");
    toFocus.current = () => boxes.current.get(place.key);
    setDraft((old) => old && { ...old, places: [...old.places, place] });
  }

  function remove(key: string) {
    toFocus.current = () => addRepo.current;
    setDraft((old) => old && { ...old, places: old.places.filter((place) => place.key !== key) });
    for (const set of [setTrouble, setPickTrouble]) set((old) => (old?.key === key ? null : old));
  }

  /** The window can stay open for minutes, so the dialog goes on meanwhile. */
  async function pick(key: string) {
    if (busy.current.picking) return;
    busy.current.picking = true;
    setPicking(key);
    setPickTrouble(null);
    try {
      const { path } = await pickFolder();
      if (path !== null && boxes.current.has(key)) changePlace(key, { path }); // the row can be gone by now
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (boxes.current.has(key)) setPickTrouble({ key, text: error.message });
    } finally {
      busy.current.picking = false;
      setPicking(null);
    }
  }

  async function save(now: Draft) {
    if (Object.values(busy.current).includes(true) || performance.now() - shownAt.current < DOUBLE_CLICK_MS || !form.current!.reportValidity()) return;
    if (letters(now.instructions) > MAX_INSTRUCTIONS) return instructions.current?.focus();
    const places = now.places.filter(({ path }) => path.trim());
    if (places.length === 0) return setTrouble({ text: "Choose a folder or add a repo." });
    busy.current.saving = true;
    setSaving(true);
    setTrouble(null);
    setPickTrouble(null);
    const refused = await onSave({ name: now.name.trim(), topic: now.topic.trim(), instructions: now.instructions, places: places.map(sent),
      ...(privacy && { privacy }) });
    const news = refused?.code === "changed" && id !== null ? await lookAgain(id, refused.message, now) : null;
    busy.current.saving = false;
    setSaving(false);
    if (refused === null) return dialog.current?.close(); // which also gives the keyboard's place back
    const key = refused.place === null ? undefined : places[refused.place]?.key;
    if (key) toFocus.current = () => boxes.current.get(key);
    if (news) return setChanged(news);
    setTrouble({ text: refused.message, key });
    if (refused.code !== "unknown_place") return;
    setChanged((old) => old ?? { text: "" }); // the other change took this place away, so saving again adds it as a new one
    setDraft((old) => old && { ...old, places: old.places.map((one) => (one.key === key ? { ...one, was: null } : one)) });
  }

  function place(one: DraftPlace, title: string, label: string) {
    const problem = [pickTrouble, trouble].find((what) => what?.key === one.key)?.text ?? null;
    const problemId = `problem-${one.key}`;
    return (
      <div key={one.key} className="project-place" role="group" aria-label={title}>
        <label className="details-field">
          <span>{label}</span>
          <input className="field" value={one.path} maxLength={1_000} autoComplete="off" autoCapitalize="none"
            aria-invalid={problem !== null || undefined} aria-describedby={problem ? problemId : undefined}
            ref={(box) => { if (box) boxes.current.set(one.key, box); else boxes.current.delete(one.key); }}
            onChange={(event) => changePlace(one.key, { path: event.target.value })} />
        </label>
        {problem && <p className="problem" role="alert" id={problemId}>{problem}</p>}
        {picking === one.key && <p className="working" role="status">Choose it in the folder window. That may be behind this one.</p>}
        <div className="actions">
          <button type="button" className="button" aria-disabled={picking !== null || undefined} onClick={() => pick(one.key)}>
            Choose folder
          </button>
          {one.kind === "repo" && (
            <button type="button" className="button" aria-label={`Remove ${title.toLowerCase()}`} onClick={() => remove(one.key)}>Remove</button>
          )}
        </div>
        <label className="check">
          <input type="checkbox" checked={one.data_files} onChange={(event) => changePlace(one.key, { data_files: event.target.checked })} />
          <span>Also read data files (CSV, JSON)</span>
        </label>
      </div>
    );
  }

  const parts = (now: Draft) => {
    const count = letters(now.instructions);
    const tooLong = count > MAX_INSTRUCTIONS;
    return (
      <form className="dialog-step" ref={form} onSubmit={(event) => event.preventDefault()}>
        {isPublic && (
          <p className="problem">This project is public. What you save here may leave this PC with the next question: the name, topic and
            instructions, and the files of its repos that are on GitHub.</p>
        )}
        <div className="dialog-step" inert={saving || loading}>
          <label className="details-field">
            <span>Name</span>
            <input className="field" ref={name} value={now.name} required pattern=".*\S.*" maxLength={80} autoComplete="off"
              onChange={(event) => change({ name: event.target.value })} />
          </label>
          <label className="details-field">
            <span>Topic (optional)</span>
            <input className="field" value={now.topic} maxLength={300} autoComplete="off"
              onChange={(event) => change({ topic: event.target.value })} />
          </label>
          {now.places.filter(({ kind }) => kind === "folder").map((one) => place(one, "Folder", "Folder (optional)"))}
          {now.places.filter(({ kind }) => kind === "repo").map((one, at) => place(one, `Repo ${at + 1}`, `Repo ${at + 1}`))}
          {now.places.length < MAX_PLACES && (
            <div className="actions"><button type="button" className="button" ref={addRepo} onClick={add}>Add a repo</button></div>
          )}
          <div className="details-field">
            <label htmlFor="project-instructions">Instructions (optional)</label>
            <textarea id="project-instructions" className="field writing" ref={instructions} value={now.instructions} rows={4}
              aria-invalid={tooLong || undefined} aria-describedby="project-count"
              onChange={(event) => change({ instructions: event.target.value })} />
            <p id="project-count" className={tooLong ? "project-count warn" : "project-count muted"}>
              {`${count.toLocaleString("en-US")} of ${MAX_INSTRUCTIONS.toLocaleString("en-US")} characters`}
            </p>
            {tooLong && <p className="problem" role="alert">Shorten the instructions to 4,000 characters.</p>}
            {rules(now.instructions) > MANY_RULES && (
              <p className="next" role="status">Over 10 rules. Small models follow a few rules better.</p>
            )}
          </div>
        </div>
        {trouble && !trouble.key && <p className="problem" role="alert">{trouble.text}</p>}
        {changed?.text && <p className="problem" role="alert">{changed.text}</p>}
        {changed && (
          <div className="confirm">
            {changed.text && !changed.others && <p className="warn">The app could not read what was changed.</p>}
            {changed.others && changed.others.length > 0 && (
              <div className="public-part" id="project-others">
                <p>Also changed meanwhile:</p>
                <ul aria-label="Changed meanwhile">{changed.others.map((text) => <li key={text} className="plain">{text}</li>)}</ul>
              </div>
            )}
            <p>Loading it again drops what you typed here. Saving again keeps yours and drops the other change{privacy && `, but the project stays ${privacy}`}.</p>
            <div className="actions">
              <button type="button" className="button" aria-disabled={saving || loading || undefined} onClick={() => load(id!)}>Load it again</button>
              {loading && <span className="working" role="status">Opening the project.</span>}
            </div>
          </div>
        )}
        {saving && <p className="working" role="status">Checking the folders. This can take a while.</p>}
        <div className="actions">
          {/* Not a submit button, as in AddDetails: Enter in a field must not save yet. */}
          <button type="button" className="button is-main" aria-disabled={saving || loading || picking !== null || undefined}
            aria-describedby={picking ? "project-wait" : changed?.others?.length ? "project-others" : undefined} onClick={() => save(now)}>Save</button>
          {picking && <span className="next" id="project-wait">Close the folder window first.</span>}
        </div>
      </form>
    );
  };
  return (
    <dialog className="dialog" ref={dialog} aria-labelledby={headingId} onClose={onClosed}>
      <div className="dialog-inside">
        <div className="dialog-head">
          <h2 className="dialog-heading" id={headingId}>{heading}<PublicMark privacy={privacy ?? undefined} /></h2>
          <button type="button" className="button" onClick={() => dialog.current?.close()}>Close</button>
        </div>
        <div className="dialog-body">
          {draft ? parts(draft) : trouble ? (
            <div className="dialog-step">
              <p className="problem" role="alert">{trouble.text}</p>
              <div className="actions"><button type="button" className="button" onClick={() => load(id!)}>Try again</button></div>
            </div>
          ) : <p className="muted" role="status">Opening the project.</p>}
        </div>
      </div>
    </dialog>
  );
}

/** As the app counts them: an emoji is one. */
const letters = (text: string) => Array.from(text).length;

/** Lines that start with a list mark. */
const rules = (text: string) => text.match(/^[ \t]*(?:[-*+•]|\d+[.)])[ \t]+\S/gm)?.length ?? 0;
