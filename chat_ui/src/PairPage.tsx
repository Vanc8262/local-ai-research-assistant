import { type FormEvent, type RefObject, useEffect, useId, useRef, useState } from "react";
import { ApiError, pairDevice } from "./api";
import { deviceName, isInstalled } from "./outside";
import { keepKey } from "./pageKey";

const CODE_LENGTH = 8;

type Props = { why: string | null; onPaired: () => void };

/** All that a phone or laptop shows before it is paired. */
export function PairPage({ why, onPaired }: Props) {
  const [code, setCode] = useState("");
  const [name, setName] = useState(deviceName);
  const [problem, setProblem] = useState<{ about: "code" | "name"; text: string } | null>(null);
  const [sending, setSending] = useState(false);
  const busy = useRef(false); // set at once: a second press would use up a try
  const heading = useRef<HTMLHeadingElement>(null);
  const codeBox = useRef<HTMLInputElement>(null);
  const nameBox = useRef<HTMLInputElement>(null);
  const id = useId();

  useEffect(() => {
    if (location.hash) history.replaceState(null, "", location.pathname); // which chat was open
    heading.current?.focus(); // what had the keyboard's place may be gone
  }, []);

  function refuse(about: "code" | "name", text: string) {
    setProblem({ about, text });
    const box: RefObject<HTMLInputElement | null> = about === "code" ? codeBox : nameBox;
    box.current?.focus();
    box.current?.select();
  }

  async function pair(event: FormEvent) {
    event.preventDefault();
    if (busy.current) return;
    const letters = code.replace(/[^a-z\d]/gi, "").toUpperCase();
    if (letters.length !== CODE_LENGTH) return refuse("code", `A code has ${CODE_LENGTH} letters and numbers.`);
    if (!name.trim()) return refuse("name", "Give this device a name.");
    busy.current = true;
    setSending(true);
    setProblem(null);
    try {
      const { page_key } = await pairDevice(letters, name.trim());
      onPaired();
      keepKey(page_key); // which opens the chat in this page's place
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      refuse("code", error.message);
    }
    busy.current = false;
    setSending(false);
  }

  const about = (box: "code" | "name") => (problem?.about === box ? { "aria-invalid": true, "aria-describedby": `${id}-problem` } : {});
  return (
    <main className="pair-page">
      <form className="pair" onSubmit={pair} noValidate>
        <h1 className="pair-heading" ref={heading} tabIndex={-1}>Pair this device</h1>
        {why && <p className="problem" role="status">{why}</p>}
        {!isInstalled() && <p>First add this page to your home screen or install it, then open it from there and pair it.</p>}
        <p className="muted">On your desktop, open Phone and laptop in the chat and choose Add a device. It shows a code.</p>
        <label className="details-field">
          <span>Code</span>
          <input className="field pair-code-field" ref={codeBox} value={code} autoComplete="off" autoCorrect="off"
            autoCapitalize="characters" {...about("code")} onChange={(event) => { setCode(event.target.value); setProblem(null); }} />
        </label>
        <label className="details-field">
          <span>Name of this device</span>
          <input className="field" ref={nameBox} value={name} maxLength={60} autoComplete="off" {...about("name")}
            onChange={(event) => { setName(event.target.value); setProblem(null); }} />
        </label>
        {problem && <p className="problem" role="alert" id={`${id}-problem`}>{problem.text}</p>}
        <button type="submit" className="button is-main" aria-disabled={sending || undefined}>Pair</button>
      </form>
    </main>
  );
}
