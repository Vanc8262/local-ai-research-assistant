/* Where this page is open: on the desktop itself, or on a phone or laptop that reaches it from outside. */

/** The desktop opens the page at its own address only, and every other device at the desktop's name. This decides words and
    buttons; what a device may do is decided by the app. */
export const isOutside = () => !["127.0.0.1", "localhost"].includes(location.hostname);

/** A first name for this device in the desktop's list, which Van can change. */
export function deviceName(agent = navigator.userAgent, touchPoints = navigator.maxTouchPoints): string {
  if (/iPhone/.test(agent)) return "iPhone";
  if (/iPad/.test(agent)) return "iPad";
  if (/Macintosh/.test(agent)) return touchPoints > 1 ? "iPad" : "Mac"; // an iPad says it is a Mac
  if (/Android/.test(agent)) return /Mobile/.test(agent) ? "Android phone" : "Android tablet";
  if (/Windows/.test(agent)) return "Windows laptop";
  return /Linux/.test(agent) ? "Linux laptop" : "My device";
}

/** How to have the page as an app. On an iPhone or iPad the app starts with storage of its own, so it has to be paired itself;
 * Chrome's apps share the browser's. */
export function installHint(device: string): string {
  if (/^iP(hone|ad)$/.test(device)) {
    return "First tap Share, then Add to Home Screen. Open it from there and pair it: pairing in the browser does not count there.";
  }
  const how = device.startsWith("Android") ? "choose Add to Home screen in Chrome's menu" : "choose the install button in the address bar";
  return `To have it as an app, ${how}, before or after pairing.`;
}

/** Opened from the home screen, or as a window of its own. On an iPhone that has other storage than Safari. */
export const isInstalled = () => (window.matchMedia?.("(display-mode: standalone)").matches ?? false)
  || (navigator as { standalone?: boolean }).standalone === true;
