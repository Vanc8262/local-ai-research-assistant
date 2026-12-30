type Props = { kind: "Answer" | "Question"; at: number; of: number; onStep: (to: number) => void };

/** "Answer 2 of 3", with a way to the others. Nothing when there is only one. */
export function Steps({ kind, at, of, onStep }: Props) {
  if (of < 2) return null;
  const name = kind.toLowerCase();
  // Not `disabled` at the first and last one: the button just pressed would lose the keyboard's place.
  const step = (to: number) => ({ "aria-disabled": to < 0 || to >= of, onClick: () => { if (to >= 0 && to < of) onStep(to); } });
  return (
    <div className="steps">
      <button type="button" className="button steps-button" aria-label={`Previous ${name}`} {...step(at - 1)}><Arrow path="M10 3 5 8l5 5" /></button>
      <span>{kind} {at + 1} of {of}</span>
      <button type="button" className="button steps-button" aria-label={`Next ${name}`} {...step(at + 1)}><Arrow path="m6 3 5 5-5 5" /></button>
    </div>
  );
}

const Arrow = ({ path }: { path: string }) => (
  <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.8">
    <path d={path} />
  </svg>
);
