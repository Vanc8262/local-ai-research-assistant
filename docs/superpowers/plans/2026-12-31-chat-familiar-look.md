# Familiar look with dark mode: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The local chat page takes the look of mockup A (Familiar) in place of C (Control room), with a dark mode that can be chosen in the page.

**Architecture:** The colours become named CSS variables with a light and a dark set, chosen by `data-look` on `<html>`. A small script in `<head>` sets it before the first paint. The model bar at the top goes away: its dropdown moves into the message box, and the graphics memory moves into the right column.

**Tech stack:** as today (React 19, TypeScript, Vite, Vitest). The font changes to `@fontsource/figtree` 6.0.1 and `@fontsource/ibm-plex-sans` goes.

**Spec:** Van, 2026-12-31: "I want to switch from the control room design to the A. Familiar design, with a Dark mode option included". Mockup A is `Main.dc.html` of the options canvas. Van's four changes of 2026-12-30 stay (dropdown empty by default, Add model, "+" beside Chats and none in the main window, shortcut).

## Global constraints

- No change to the API, the server or what the page sends. Everything the page can do and say today it still can: same words, same states, same keyboard behaviour.
- The security policy is `default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'`: no inline script or style in the page file, nothing from another host.
- The choice of look is kept in this browser (`localStorage`, key `local-chat-look`) and holds only `light`, `dark` or `device`. A browser that refuses storage still works. No chat text goes there.
- Text has a contrast of at least 4.5 to 1 and the edges of fields and the focus ring at least 3 to 1, in both looks.
- Things to press are at least 44 px high. `prefers-reduced-motion` is respected.
- Do not add what the mockup shows but the app cannot do yet: Projects, Quick chats, Research, Sources, "End chat and write notes".

## Colours

| Name | Light | Dark | For |
|---|---|---|---|
| `--bg` | #FFFFFF | #161B21 | page |
| `--panel` | #EDF2F7 | #232B35 | chat list, your question, quiet buttons, chosen rows in the dialog |
| `--field` | #FFFFFF | #1C232B | the message box, fields, the open dropdown, the chosen chat |
| `--code` | #F4F7FA | #10151A | code |
| `--text` | #17212B | #E8EDF2 | |
| `--muted` | #51606F | #A7B4C1 | |
| `--accent` | #1F5AA6 | #8DBBF2 | main button, focus ring, meter, links, "what to do next" lines |
| `--on-accent` | #FFFFFF | #0E2238 | text on the main button |
| `--good` | #17614A | #84CFB0 | private, loaded and ready |
| `--warn` | #8A4B00 | #F0B765 | problems, an answer that ended early |
| `--line` | #D5DEE7 | #36414D | dividers, quiet edges |
| `--edge` | #7B8D9F | #75879A | edges of fields |

Work under way (loading, answering, adding) uses `--accent`. The names `--amber` and `--sky` and the classes `amber` and `sky` go; classes are named for what they mean.

## Layout

```
┌───────────┬──────────────────────────────────────────┬──────────────┐
│ Chats  [+]│ Chat title          🔒 Private, stays ... │ Model        │
│ chosen    ├──────────────────────────────────────────┤  role, state │
│ other     │            ┌ your question, right, tinted ┐  note        │
│           │  answer, plain, centred column 760 px     │ Memory meter │
│           │  [Copy] [Retry] ...                       │ [Free ...]   │
│           │ ┌ box, rounded 18 px ──────────────────┐  │              │
│ Look      │ │ Ask Gemma 4 E4B                      │  │ How this     │
│ [Light ▾] │ │ [Gemma 4 E4B ▾][Add model][Think] [Send]│ answer was   │
└───────────┴──────────────────────────────────────────┴──────────────┘
```

- Radii: 12 px buttons, 10 px rows, 18 px the box and the question bubble (`18px 18px 4px 18px`). Quiet buttons have a `--line` edge, those inside the box have a `--panel` fill and no edge. Text 16 px.
- Left column: 260 px, full height, `--panel`. The "+" keeps its place beside "Chats". The look setting is at the bottom.
- The box holds, in this order: any problem, the label line, the text, then the controls: model dropdown, Add model, Think, Send. A model that is being added shows above the box, as today's `AddingNotice`.
- The state of the chosen model ("Loads when you send", "Loading, usually about 14 seconds", why switching is off) shows in one line directly under the controls, because that is where the choice is made. Its role and note are in the right column.
- Right column: Model (role, note), graphics memory with its meter, "Unloads after ..." and Free the graphics card, then "How this answer was made".
- App-wide problems and notes stay above the columns' content, across the main column.
- Below 900 px it is one column in this order: title, conversation, box (stays at the bottom of the window), right column, chats, look. The box may cover at most half of a 390 by 844 window with one line of text; on a phone the controls may take two rows. Order in the page and for the keyboard are the same.

## Task 1: The look and its setting

**Files:** create `chat_ui/public/look.js`, `chat_ui/src/look.ts`, `chat_ui/src/LookSetting.tsx`, `chat_ui/src/look.test.ts(x)`; change `index.html`, `theme.css`, `main.tsx`, `package.json` and its lock, `public/manifest.webmanifest`, `public/icon-*.png`, `scripts/local-chat.ico`, `install.test.ts`, `README.md` where it describes the page.

- [ ] Tests first: starts light when nothing is stored; a stored `dark` gives `data-look="dark"` before React runs (run the text of `look.js` in jsdom); `device` follows `prefers-color-scheme` and changes when it changes; an unknown stored value counts as light; storage that throws still lets the choice work until the page closes; `meta[name=theme-color]` follows the look; two open windows follow each other (`storage` event).
- [ ] A test reads `theme.css`, takes the two colour sets and checks the contrasts in the constraints for each pair that is used. It fails if a colour is written outside the two sets.
- [ ] `look.js` is a plain blocking script in `<head>`, before the stylesheet, so a dark page never flashes white. `look.ts` and it must not each hold their own rules: one sets, the other calls it, or a test pins that they agree.
- [ ] The setting is a labelled dropdown "Look": Light, Dark, Same as this device. It starts at Light.
- [ ] `color-scheme` follows the look, so scrollbars and native parts do too.
- [ ] Icons: same speech bubble, white on #1F5AA6. The manifest's `background_color` is #FFFFFF and `theme_color` #EDF2F7.

## Task 2: The layout

**Files:** change `App.tsx`, `ModelBar.tsx` (split: the picker for the box, the panel for the right column), `Composer.tsx`, `Conversation.tsx`, `ChatList.tsx`, `Question.tsx`, `theme.css` and their tests.

- [ ] Move the parts as above. Existing tests change only where a part moved or a class was renamed; no test is dropped, and each behaviour keeps its test: empty dropdown by default, keys open the list and load nothing, focus back after a load, Add model's focus return, notices for an add, Free, Think.
- [ ] The dropdown stays in the page when there is no chat open, when the chat could not be loaded and while the app cannot be reached, as it does today: whatever the header showed must still show.
- [ ] New tests: the order of the parts in a wide and a narrow window; the picker is inside the box; the private line is in the title row.

## Review focus

- Switching chats re-creates the conversation. An open dropdown, a running load line or a half-typed question must not be lost by the picker now living inside it.
- The Add model dialog, the comparison view, a wide table, long code and an unbroken long word in both looks and at 390 px.
- The dropdown's opened list near the bottom of the window opens upwards and is not cut off.
- Forced colours (Windows high contrast) and 200% zoom leave everything reachable.
- Long model names do not push Send out of the box.
