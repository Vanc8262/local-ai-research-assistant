/** How far something is, from 0 to 100. */
export function Meter({ label, percent }: { label: string; percent: number }) {
  return (
    <div className="meter is-thin" role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={percent}>
      <div className="meter-fill" style={{ width: `${percent}%` }} />
    </div>
  );
}
