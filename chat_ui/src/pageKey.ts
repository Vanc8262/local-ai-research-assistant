/* The page key: the second half of being signed in. The cookie also goes to every other web server on this PC,
   because browsers do not separate cookies by port. They do separate localStorage, so the key stays with this page. */

const NAME = "local-chat-page-key";
/* The key from before the address brought another one, kept until the app accepts the new one: anyone can plant
   a link with a key, and that must not sign the page out. */
const BEFORE = `${NAME}-before`;
let unsaved: string | null = null; // only when the browser gives no localStorage

/** The sign-in link leads to /#key=<key>. Call before anything is shown: the key must not stay in the address. */
export function takeKeyFromAddress(): void {
  const key = /^#key=([\w-]+)$/.exec(location.hash)?.[1];
  if (!key) return;
  try {
    const old = localStorage.getItem(NAME);
    if (old && old !== key && !localStorage.getItem(BEFORE)) localStorage.setItem(BEFORE, old);
  } catch {
    // nothing to keep it in
  }
  try {
    localStorage.setItem(NAME, key);
    unsaved = null;
  } catch {
    unsaved = key;
  }
  history.replaceState(null, "", location.pathname);
}

/** Read again for each request: a new sign-in in another tab replaces the key for all of them. */
export function pageKey(): string | null {
  if (unsaved) return unsaved;
  try {
    return localStorage.getItem(NAME);
  } catch {
    return null;
  }
}

const followers = new Set<() => void>();

/** Calls `changed` when the key may be another one, also through another tab. Returns what ends that. */
export function followKey(changed: () => void): () => void {
  followers.add(changed);
  window.addEventListener("storage", changed);
  return () => {
    followers.delete(changed);
    window.removeEventListener("storage", changed);
  };
}

/** The key of a device that has just been paired. It takes the place of any other one. */
export function keepKey(key: string): void {
  try {
    localStorage.removeItem(BEFORE);
    localStorage.setItem(NAME, key);
    unsaved = null;
  } catch {
    unsaved = key;
  }
  followers.forEach((changed) => changed());
}

/** Call when the desktop does not know this device any more. Nothing if another key took the place of `sent`. */
export function forgetKey(sent: string | null): void {
  if (sent === null || sent !== pageKey()) return;
  unsaved = null;
  try {
    localStorage.removeItem(NAME);
    localStorage.removeItem(BEFORE);
  } catch {
    // nothing was kept
  }
  followers.forEach((changed) => changed());
}

/** Call when the app accepted `sent`. */
export function keyAccepted(sent: string | null): void {
  if (sent !== pageKey()) return; // an older request: the new key has not been tried yet
  try {
    localStorage.removeItem(BEFORE);
  } catch {
    // nothing was kept
  }
}

/** Call when the app refused `sent`. True when another key is in its place now, worth one more try. */
export function keyRefused(sent: string | null): boolean {
  if (sent !== pageKey()) return true; // replaced meanwhile, such as by a request sent at the same time
  if (unsaved) {
    unsaved = null; // back to what storage holds
  } else {
    try {
      const old = localStorage.getItem(BEFORE);
      if (!old) return false;
      localStorage.removeItem(BEFORE); // first, so there is no way back to the refused one
      localStorage.setItem(NAME, old);
    } catch {
      return false;
    }
  }
  return sent !== pageKey();
}

/** Resolves once the key is another one than `old`, because another tab signed in, or when `signal` aborts. */
export function otherKeyThan(old: string | null, signal: AbortSignal): Promise<void> {
  return new Promise((resolve) => {
    function check() {
      if (pageKey() === old && !signal.aborted) return;
      window.removeEventListener("storage", check);
      signal.removeEventListener("abort", check);
      resolve();
    }
    window.addEventListener("storage", check);
    signal.addEventListener("abort", check);
    check();
  });
}
