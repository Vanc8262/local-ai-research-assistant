/* The page key: the second half of being signed in. The cookie also goes to every other web server on this PC,
   because browsers do not separate cookies by port. They do separate localStorage, so the key stays with this page. */

const NAME = "local-chat-page-key";
let unsaved: string | null = null; // only when the browser gives no localStorage

/** The sign-in link leads to /#key=<key>. Call before anything is shown: the key must not stay in the address. */
export function takeKeyFromAddress(): void {
  const key = /^#key=([\w-]+)$/.exec(location.hash)?.[1];
  if (!key) return;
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
