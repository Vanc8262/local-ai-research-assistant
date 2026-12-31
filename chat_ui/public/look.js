/* Light or dark. A plain script in <head>, so the page has its look before it is first drawn. It holds all the
   rules; src/look.ts only calls it. The choice stays in this browser and is all that is stored. */
(function () {
  var KEY = "local-chat-look";
  var CHOICES = ["light", "dark", "device"];
  var BAR = { light: "#EDF2F7", dark: "#232B35" }; // the window's own bar: --panel in theme.css
  var device = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  var unsaved = null; // only when the browser refuses to store it
  var followers = [];

  function choice() {
    var kept = unsaved;
    try {
      kept = kept || localStorage.getItem(KEY);
    } catch (error) { /* nothing to read it from */ }
    return CHOICES.indexOf(kept) < 0 ? "light" : kept;
  }

  function show() {
    var look = choice();
    if (look === "device") look = device && device.matches ? "dark" : "light";
    document.documentElement.setAttribute("data-look", look);
    document.querySelector("meta[name=theme-color]").setAttribute("content", BAR[look]);
    followers.forEach(function (changed) { changed(); });
  }

  function choose(value) {
    try {
      localStorage.setItem(KEY, value);
      unsaved = null;
    } catch (error) {
      unsaved = value;
    }
    show();
  }

  function follow(changed) {
    followers.push(changed);
    return function () { followers = followers.filter(function (other) { return other !== changed; }); };
  }

  if (device) device.addEventListener("change", show);
  window.addEventListener("storage", function (event) { // another window; no key when everything was cleared
    if (event.key !== KEY && event.key !== null) return;
    unsaved = null;
    show();
  });
  window.localLook = { choice: choice, choose: choose, follow: follow };
  show();
})();
