# The chat on phone and laptop: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Van opens the desktop's chat from a paired phone or laptop, over Van's own Tailscale network, with a switch on the desktop that starts off.

**Architecture:** The app still listens on 127.0.0.1 only. While the switch is on, the app runs `tailscale serve` in the foreground as its own child, so Tailscale hands requests for the desktop's `*.ts.net` name to the app. The lock around the routes tells desktop requests from outside ones, and lets an outside one through only for routes named for it, with a paired device's cookie and page key.

**Tech stack:** as today, plus `qrcode-generator` 2.0.4 (MIT, no dependencies) in the page. No new Python package.

**Spec:** the plan Van approved on 2026-12-31, https://claude.ai/artifact/DEnCt2gx8yCjvBE51oecwx, and "Phone and laptop" in `docs/superpowers/specs/2026-12-30-local-model-chat-design.md`.

## Global constraints

- Off until Van turns it on, on the desktop. Never Funnel. No port on the router, no listener on another address.
- Closed by default: a route an outside device may use is named in one list. A new route is desktop-only until it is added there.
- Desktop-only: pairing codes, the device list, removing a device, the switch, starting with Windows, everything about adding models.
- Codes, tokens, page keys, the Tailscale account name and the `*.ts.net` name never go into a log, the terminal or an exception's text. Only the desktop page shows the address and the code.
- A private chat still never reaches a cloud model or a search. This changes nothing in what the app sends out. The page loads nothing from another host.
- Other Serve or Funnel settings on the PC are Van's: read, never changed or reset.
- No Python test needs Tailscale, Node, Windows or a network. Windows-only parts are small functions with a stand-in in the tests.
- Do not edit `services/llama-swap/`, `scripts/start_llama_swap.ps1`, `evals/`, `bench/`, `vault.toml`, `[tiers.*]` or `[run]`.

## Facts checked in Tailscale's source on 2026-12-31 (`ipn/ipnlocal/serve.go`)

- Serve removes incoming `Tailscale-User-*` headers, however they are spelled, and sets `Tailscale-User-Login` for a device signed in to a user account. A Funnel request gets `Tailscale-Funnel-Request: ?1` and no login. Tagged devices get no login.
- It sets `X-Forwarded-Host`, `X-Forwarded-Proto` and `X-Forwarded-For`, over what the client sent.
- Without `--bg` the Serve setting lasts as long as the command runs, and shows under `Foreground` in `tailscale serve status --json`.
- Not proven until the PC test: that an answer passes word by word, that Serve ends when the app is killed, and that all this works from a normal window.

## API contract (both builders use it)

Errors keep the app's shape `{"code","message"}`.

| Route | Who | Does |
|---|---|---|
| `GET /api/remote` | desktop | `{"state": "off"\|"starting"\|"on"\|"problem", "wanted": bool, "message": str\|null, "address": "https://desk.example.ts.net"\|null, "key_expires": iso\|null, "code": {"code": "ABCD-EFGH", "expires_at": iso}\|null, "starts_with_windows": bool\|null}`. `starts_with_windows` is null where it cannot be set |
| `POST /api/remote/on`, `/off` | desktop | 202. "off" also ends every outside connection and the code |
| `POST /api/remote/code` | desktop | 201 `{"code","expires_at"}`, replacing the one before. 409 `remote_off` when not on |
| `POST /api/remote/startup` `{"on": bool}` | desktop | 204 |
| `GET /api/devices` | desktop | as today, plus `"kind": "desktop"\|"remote"` |
| `DELETE /api/devices/{id}` | desktop | 204. Ends that device's open requests |
| `POST /api/pair` `{"code": str, "name": str}` | outside, not signed in | 201 `{"page_key"}` and the cookie. 403 `wrong_code` "That code is not right. n tries left.", 403 `no_code` "There is no code to use. Make a new one on your desktop.", 422 for an empty name or one over 60 characters |
| `GET /api/me` | both | `{"kind": "desktop"\|"remote", "name"}` |

An outside device that is not paired gets 401 `not_paired` "Pair this device with a code from your desktop." for the API. A desktop browser that is not signed in keeps today's 401 `signed_out`. An outside device asking for a desktop-only route gets 403 `desktop_only` "That can only be done on your desktop.", whether paired or not.

## Task 1: The door, pairing and devices

**Files:** change `assistant/chat/locks.py`, `store.py`, `api.py`, `run.py` where `Locks` is made; tests in `tests/test_chat_api.py`, `test_chat_store.py` and a new `tests/test_chat_remote_door.py`.

**Interfaces:** `Locks.open_door(host: str, login: str) -> None` and `Locks.close_door() -> None` (also ends outside connections and the code), `Locks.door: Door | None`, `Locks.new_code() -> Code`, `Locks.code`, `Locks.pair(code, name) -> tuple[token, page_key]`, `Locks.end_device(device_id)`.

- [ ] A request is a **desktop** request only if its Host is `127.0.0.1:<port>` and it has no `Tailscale-*`, `X-Forwarded-*` or `Forwarded` header. It is an **outside** request only if the door is open, its one Host is the door's, it has exactly one `Tailscale-User-Login` equal to the door's, `X-Forwarded-Proto` is `https`, there is no `Tailscale-Funnel-Request`, and an Origin, if any, is `https://<host>`. Anything else is refused as today, in the same words, so a stranger learns nothing.
- [ ] Outside, before pairing: the page's files and `POST /api/pair`, nothing else. The page's files hold no data. After pairing: the status, chats, messages and their events, choosing and loading a model, freeing the graphics card, `/api/me`.
- [ ] The outside cookie is `__Host-local_chat`, Secure, HttpOnly, SameSite=Strict, Path=/. Devices have a kind, and a cookie of one kind is not accepted at the other door.
- [ ] Codes: 8 characters from `ABCDEFGHJKMNPQRSTUVWXYZ23456789`, shown as two groups, read without case, spaces or dashes; five minutes; one use; the fifth wrong try ends it. Tries count over all devices. Compare in constant time. One code at a time.
- [ ] Removing a device, closing the door and closing the app each end the open requests they concern at once, a quiet event stream included. The reply itself goes on: the desktop finishes it.
- [ ] The store goes to version 2: `devices.kind` ('desktop' for the rows there are) and a small `settings` table (`name`, `value`). An existing version 1 file is changed in one transaction and keeps everything. A version 1 app refuses it, as it does today.
- [ ] One test walks every route of the app: each is in the outside list or refused with `desktop_only`; unpaired, removed, paired and desktop callers each get what the table says. It fails when a route is added and not decided.

## Task 2: The switch, staying awake, starting with Windows

**Files:** create `assistant/chat/remote.py`; change `api.py`, `run.py`, `assistant/__main__.py`, `scripts/make_shortcut.ps1` if its parts can be shared, `README.md`; tests in `tests/test_chat_remote.py`.

- [ ] `Remote(chat, store, locks, run=...)` with `state()`, `turn_on()`, `turn_off()`, `close()`. It finds `tailscale` on PATH or in `C:\Program Files\Tailscale`, reads `tailscale status --json` (`BackendState`, `Self.DNSName`, `Self.KeyExpiry`, `CertDomains`, the login of `Self.UserID` in `User`) and `tailscale serve status --json`.
- [ ] Each way it can fail has its own message that says what to do: not installed, not running, signed out, a tagged device, HTTPS certificates off, port 443 of this name already served by another setting, Funnel on for this name, Serve refused, Serve ended by itself. Text from the CLI is not passed on, except an `https://login.tailscale.com/...` address that Tailscale asks to open.
- [ ] Turning on starts `tailscale serve --https=443 http://127.0.0.1:<port>` in the foreground with no window, in the same Windows job as the model server's (see `server.py`), then opens the door once the serve status shows it. If the child ends, the door closes at once and the state is `problem`. It tries again after 10, 30 and then every 60 seconds while the switch is on, so a laptop lid or a Tailscale update does not need Van.
- [ ] While on, checks the serve and account state every 30 seconds: another account, name or Funnel closes the door.
- [ ] The wish is kept in the store's settings, so the app turns it on again at its next start. A start never waits for Tailscale.
- [ ] While `on`, the PC does not go to sleep by itself (`SetThreadExecutionState`, from one thread that lives as long). The screen may turn off.
- [ ] Start with Windows: a third shortcut "Local chat" in the Startup folder, made and removed by the app, which starts it minimised with `--from-shortcut --no-page`; the last keeps the browser closed. Only on Windows.
- [ ] Closing the app ends Serve before the web server stops. Nothing of it is left after a crash, because the job ends the child.

## Task 3: The page

**Files:** create `chat_ui/src/{Remote,PairPage,useRemote,Qr}.tsx|ts` as needed; change `App.tsx`, `api.ts`, `pageKey.ts`, `theme.css`, `types.ts` and tests.

- [ ] Desktop: a "Phone and laptop" button under the chat list, above "Look". It opens a dialog like Add model's: the switch with its state and message; when on, the address, a QR code of the address (never of the code) and "Add a device", which shows the code in large letters with the time left; the devices, each with its name, when it was last used, "This browser" and Remove (asked once); the date when Tailscale asks the desktop to sign in again; "Start with Windows".
- [ ] A device that pairs while the dialog is open shows up by itself and the code goes away.
- [ ] Outside and not paired: only the pairing page, which says in one line to install the page to the home screen first, with a field for the code and one for the name, prefilled with something like "iPhone" or "Windows laptop". After pairing the chat opens in place.
- [ ] Outside: no Add model, no "Phone and laptop"; "Private, stays on this PC" reads "Private, stays on your PC", and "Ran on: This PC" reads "Your desktop". A lost connection says "Can't reach your desktop. It may be off or asleep, or Tailscale may be off on this device.", and the page picks up again by itself.
- [ ] A removed device goes to the pairing page, keeps nothing of the chats on screen, and its page key is forgotten.
- [ ] The installed page has room for the notch and the home bar (`viewport-fit=cover`, `env(safe-area-inset-*)`), and the box stays above the on-screen keyboard.
- [ ] The QR code is an SVG drawn from its modules, dark on white in both looks, with its quiet zone.

## Task 4: The checks on the PC (needs Tailscale signed in)

- [ ] Serve passes an answer word by word; ends with the app, also when the app is killed; works from a normal window.
- [ ] From the laptop or the phone: unpaired, paired and removed; a lost connection during an answer; the switch off during an answer.
- [ ] With NordVPN on and off, on the desktop, if Van uses it.

## Review focus

- A program on the PC, or a website open on the desktop, that pretends to be the outside door or the desktop.
- Two devices pairing at the same moment with one code.
- A request that began before a removal or before "off" and is still running, uploads included.
- The desktop's own browser opening the `*.ts.net` address: it is an outside device there and needs pairing.
- An app that is closed while Serve is starting.
