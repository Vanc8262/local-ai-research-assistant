<!-- Copy of the design Van approved on 2026-12-30, with the Tailscale step Van chose the same day. The living version: https://claude.ai/artifact/Gvkp8fhJPL77BQmV21QNRf -->

# Local model chat design

Dec 30, 2026 · @Van Campbell

A chat app of your own that runs on your PC, switches between your models, and keeps each project’s files and notes separate.

## Purpose

This is a daily chat that Van owns and can grow, and a portfolio piece that shows the orchestration work. The first version covers four things, in this order: switching models, projects with their own files and memory, research with citations, then coding.

**It fails, even if it runs, when:**

- anything from a private project reaches a cloud model or a web search
- a reply doesn’t show which model wrote it and where its facts came from
- something is saved to a project’s notes without Van’s approval
- one project’s files, chats or notes show up in another

**Not in the first version:** automatic choice of model, several models working as a team, running code or shell commands from the chat, voice, sharing and plugins. Phone and laptop access comes right after phase 1.

## The screen

```
+----------------------+----------------------+----------------------+------------------+
| QWEN3.5 9B  (loaded) | GEMMA 4 E4B          | GEMINI FLASH         | Graphics memory  |
| Research, coding     | Quick chat, coord.   | Research writing     | [#######---]     |
| Loaded and ready     | About 14 s to switch | Off: project private | 7.8 of 12 GB     |
+----------------------+----------------------+----------------------+------------------+
| [lock] Local AI asst.| Why switching is slow      [lock] Private   | HOW THIS ANSWER  |
|   Why switching...   |                                             | WAS MADE         |
|   Citation checks    | Why does switching take so long?            |  Model   Qwen    |
|   Notes page         |                                             |  Ran on  This PC |
|   Files              | Loading Qwen took 16.6 seconds. [1]         |  Sent out  0     |
|                      | Reading the chat took another 9.7. [1]      |                  |
| OTHER PROJECTS       |                                             | SOURCES          |
|   RAG study          | [Retry on Gemma] [Compare both answers]     |  1. results.md   |
|   New project        |                                             |  Quote found     |
|                      | Ask Qwen3.5 9B                              |                  |
| QUICK CHATS          | [ Think ] [ Research ]             [ Send ] | [End chat+notes] |
+----------------------+---------------------------------------------+------------------+
```

Every reply carries one of three source labels: **from your files**, **from the web**, or **from the model’s memory, unchecked**. Regenerating or editing a message makes a new branch, so no earlier answer is lost.

**Style: Control room**, chosen by Van on December 30 and drawn as option C in [Local chat visual options](https://claude.ai/artifact/HuWWZkmW3GWuC2jnRQ2r1c).

- The model bar across the top is the model picker. Each model shows its role label, whether it is loaded, and how long a switch takes. A loading model shows its progress there.
- With more than three models, the bar shows the loaded one and the most used, and a **More models** button lists the rest.
- The right panel shows how each answer was made, including how many requests left the PC.
- **Compare both answers** runs the question on the second model as a new branch, and shows the switch time before it starts.
- Colors are a dark indigo background, pale text, amber for what is active and light blue for links and checks. The typeface is IBM Plex Sans, stored with the app so the page never calls Google.
- On a narrow window, the side panels fold below the chat.

## How it is built

Van chose a Python API with a React page on December 30.

| Approach | For | Against |
| --- | --- | --- |
| **Python API + React page (chosen)** | Orchestration stays in Python and the page works like a modern chat app | Most work, and some React to learn |
| Python API + HTMX pages | All Python and faster to build | A live picker and side panels get clumsy |
| Streamlit or Gradio | Quickest demo | Looks like a prototype, and projects are awkward |

The orchestration is a plain Python loop with a step limit. There is no agent framework, and tools are ordinary Python functions.

| Part | Job | Status |
| --- | --- | --- |
| `chat_ui/` | React and TypeScript page, built with Vite and served by the API. It copies in shadcn/ui parts and renders replies with react-markdown and rehype-harden | New |
| `assistant/chat/` | FastAPI app: projects, chats, files, notes, replies streamed as server-sent events | New, as an optional install |
| `chat.db` | SQLite file in `~/.local-ai-assistant`, outside every repo | New |
| `assistant/gateway.py` | The only way to reach a model. Gains streaming, and checks the project and the mark on every item instead of trusting the caller | Extended |
| Model cards and `swapgen.py` | Which models exist, their settings, and their llama-swap entries | Reused from [PR #50](https://github.com/Vanc8262/local-ai-research-assistant/pull/50) and extended |
| `research.py`, `verify.py`, codex search | Research and the exact quote check | Reused |

**A reply keeps running on the server** if the page is closed or refreshed. Its events are saved, so the page picks up where it left off.

**What the database holds:** projects, files and their text index, chats, messages (each with its parent message, model, settings and sources), notes pages with every past version, note drafts, and a log of every model call and outside request.

**PR #50 should merge first.** Its Open WebUI page becomes unnecessary once this app has projects, and can be removed then.

## Switching models

A switch takes 14 to 17 seconds on Van’s desktop, plus 7 to 10 more to read a long chat. Staying on the loaded model is almost instant.

| Measured December 30, median of 3 | Load | Read a 16,000-token chat | First word, short chat | First word, long chat |
| --- | --- | --- | --- | --- |
| Switch to Qwen3.5 9B | 16.6 s | 9.7 s | 17.1 s | 26.4 s |
| Switch to Gemma 4 E4B | 13.6 s | 7.2 s | 13.9 s | 20.8 s |
| Stay on Qwen3.5 9B | none | 9.5 s | 0.1 s | 9.6 s |
| Stay on Gemma 4 E4B | none | 6.9 s | 0.1 s | 7.0 s |

The long-chat rows used new text each time. In a normal chat the server should reuse what it has already read, so staying put should be faster than shown.

**What that means for the app**

- The new model starts loading when it is picked, not when the message is sent, so typing time hides much of the wait.
- The page shows “Loading Qwen, usually about 17 seconds”, then “Reading the conversation”. The estimate comes from Van’s own past switches.
- Before a switch, the app checks that the chat fits the new model’s window. If it doesn’t, it says so before anything is sent.
- **Think** on or off must not cause a reload. PR #50 makes a separate server entry for each mode, so changing mode would cost a full switch. This app uses one entry per model and sends the mode’s settings with each message.
- Small jobs such as titles and note drafts use the loaded model and never replace it.
- File search by meaning runs its small model on the CPU. In the test it answered in 0.04 seconds beside Qwen, used about 0.5 GB of RAM and left Qwen loaded. With today’s settings, the same search unloaded Qwen.

Reloading Qwen right after that search took 6.4 seconds instead of 16.6, probably because Windows still held the file in memory. If so, more RAM would shorten switches. That is worth testing before the RAM upgrade is decided.

### Role labels

Each model shows the jobs it leans toward and what that rests on: **measured** here, **maker’s claim**, or **untested**. The labels sit in the model’s card file, and Van can change them.

| Model | Leans toward | Based on |
| --- | --- | --- |
| Gemma 4 E4B | Quick chat, Coordinator | Measured: the faster loader, about 73 tokens a second in Stage 0, and 34 of 36 quick decisions right at 0.26 s each |
| Qwen3.5 9B | Research, Coding | Measured, but weak: 56.9% of research facts right against Gemma’s 49.2%, a gap within the noise. In small coding tasks it passed 9 of 10 and Gemma 10 of 10, so Coding is a starting guess |
| Gemini Flash (public only) | Research writing | Measured: 82% to 86% of facts right when it wrote the reports |
| Any model added later | Untested | Until it has run the saved questions |

A label is advice. It never picks or blocks a model.

## Projects

A project is one main repo, one main topic and one folder, plus its own instructions, chats and notes page. The repo is optional, so a pure research project works too.

**Files.** The app reads the repo’s git-tracked files and the project folder. It skips `.env` files, keys and anything git ignores. Codex areas that match the topic can be switched on per project.

**What the model sees, in this order:** app rules, project instructions, notes page, pinned files, chat history, then passages found for this question, and the question last. Keeping the stable parts first lets the model server reuse what it has already read.

- Whole files go in when they fit in about a quarter of the window (8,000 tokens). Otherwise the app picks 5 to 8 passages.
- File search starts with SQLite keyword search. Search by meaning is added if it finds more of the right passages on Van’s own questions.
- If nothing relevant is found, the reply says “not found in this project” and lists what was searched.
- When a chat outgrows the window, the app says so and offers a new chat that starts from an approved note. It never cuts history silently.

**Notes page.** Each project has one short page with fixed headings: decisions, constraints, open questions, next steps, key files.

1. Van presses **End chat + notes**, and the model drafts changes to the page.
2. The app shows them line by line, each linked to the message it came from. Hidden characters are made visible, and lines that read like instructions are flagged.
3. Van edits, approves or discards. Only then is the page saved, and the old version is kept.

A local model always writes the draft, even after a chat with Gemini. The app uses whichever model is loaded, or loads the default one if none is, so ending a chat never replaces a loaded model. In outside tests, small models’ summaries were accurate but left out about half of the key points. Every chat therefore stays searchable, and the draft screen asks “anything missing?”

**Quick chats** sit outside projects and have no memory. They start private, and can be made public only when created.

## Research and coding

**Research** starts from a button, not from the model deciding to search. Code runs fixed steps: search, read, pull out quotes, answer with citations, then check that each quote really appears in its source. A citation that fails the check is marked, not hidden.

| Project | Where research can look |
| --- | --- |
| Private | Project files, the codex and the offline copies (Wikipedia and docs) only |
| Public | The same, plus the search router and Tavily. The app shows the Tavily credits left before it spends any |

A passed check means the quote is real. It doesn’t prove the sentence is true, and the page says so.

The quick version answers inside the chat.

**Full report** runs the existing research pipeline with its measured settings, unchanged. It is a separate job that takes over the graphics card for several minutes, so the app asks first, pauses chatting and shows a cancel button. Each report uses one source: the codex or the offline copies in a private project, and also the web in a public one. It doesn’t read project files yet. Outside access is checked when the report starts, and the finished report is added to the project.

**Coding** in the first version means asking about the repo and getting a suggested change as a diff to copy. The app cannot edit files or run commands. A **Start coding session** button shows the PR #50 command that opens OpenCode on a new branch, with its approval rules.

## Privacy and security

Privacy is enforced in code, because no prompt can reliably stop a model from being tricked by text hidden in a page or file.

**Privacy**

- Every project starts private. An unknown or missing setting counts as private.
- **Each piece of content carries its own mark:** every message, file, notes line and instruction is either “stays on this PC” or “may go to the cloud”. Anything made while a project is private stays on the PC, and so does every codex passage, as the existing code already requires.
- **A reply takes the strictest mark of anything the model read to write it.** A chat that holds even one “stays on this PC” item can’t use a cloud model. The picker says why and offers a fresh chat.
- One gate handles every outside request the chat makes: cloud models, searches and page fetches. It checks the project and every item in the request, blocks by default and logs each decision.
- The app never falls back from a local model to a cloud one.
- Making a project public needs a confirmation and a check that GitHub shows the repo as public. Older chats, files, instructions and notes lines stay on the PC until Van releases them. Chats and files are released whole, and notes line by line.
- In a public project, repo files may go to the cloud only as they stand on the pushed main branch. Local edits, other branches and folder files stay on the PC unless Van ticks them.
- A public project can go back to private at any time. That blocks new requests at once and cancels a running report. It can’t recall what was already sent.

**Untrusted text**

- Text from files, pages and tools is marked as information, never as instructions.
- Tools are read-only. No tool can save notes, change a project’s privacy or run a command.
- Replies are shown without raw HTML or remote images, and links in public projects show their full address before opening.

**On the PC**

- The app listens on 127.0.0.1 only, checks the Host and Origin of each request, and accepts changes only from its own page.
- It opens the browser with a one-time link, which signs that browser in with a cookie that page scripts can’t read. Browsers send that cookie to every other server on 127.0.0.1 too, so the page also gets a second key, kept in storage only it can read, and the API needs both. Each signed-in device is listed and can be removed.
- Cloud keys come from environment variables and never reach the page, the database or a log.

**The proof is an automated test.** It plants a secret string in a private project, runs hostile prompts and files against every route out, and fails if the string reaches the network.

### Locking the model server

The model server has no key and tells browsers that any website may use it. Current versions of Edge, and Chrome in its newer releases, ask for permission before a public site can reach a program on the PC ([Microsoft](https://learn.microsoft.com/en-us/deployedge/ms-edge-local-network-access), [Chrome](https://developer.chrome.com/docs/modern-web-guidance/guides/security/local-network-access)). That is a useful backstop, but one wrong click on Allow removes it, and it doesn’t cover browser extensions or other programs.

There are two doors to lock: llama-swap, and the llama-server it starts on a second port. A key on the first alone can be bypassed through the second.

| Option | How it works | For | Against |
| --- | --- | --- | --- |
| **1. New key at every start (chosen by Van, December 30)** | The app starts the model server itself, with a random key on both doors and only its own page allowed | Nothing to remember or leak, and the server stops with the app | Other tools need the app to hand them the key |
| 2. One fixed key | Same locks, with a key Van sets once as an environment variable | Other tools such as OpenCode can use it too | A long-lived key that any program Van runs can read |
| 3. Drop llama-swap | The app starts llama-server directly, so there is one door | Fewest parts, and its installed version is confirmed to have both locks | The app must do the switching itself, and PR #50’s server settings are reworked |

A firewall rule isn’t on the list because the requests come from the PC’s own browser. Keys are passed by environment variable or file, since llama-swap’s status page shows the full start command.

**The benchmark’s server** keeps its settings while it is frozen. Until then it should run only when needed, and permission prompts from unknown sites should be refused.

### Second security review

The December 30 review compared this design with the existing code and the OWASP 2026 list. It found these gaps, and each fix is now part of the design.

| Gap | Fix | Phase |
| --- | --- | --- |
| The existing log writes full prompts and answers to plain files in the repo’s `runs/` folder, so private chats would be copied there | Chat logs hold only model, time, size and destination. The text lives in the chat database alone | 1 |
| The React page brings in many outside packages | Few packages, exact versions locked, and install scripts switched off | 1 |
| A script that slipped into the page could still send data out | A browser rule (Content Security Policy) that lets the page talk only to the app | 1 |
| The database is not encrypted, and Windows 10 Home has no BitLocker | Keep it in Van’s user folder, offer real deletion, and document an optional VeraCrypt folder | 1 |
| A linked file or folder inside a project could point elsewhere on the PC | Resolve every path and refuse anything outside the repo or project folder | 2 |
| A hostile PDF or huge file could crash or exploit the reader | Read files in a separate process with size and time limits | 2 |
| Keys can be committed to a public repo by mistake | Scan content for keys before any cloud request, and block on a match | 2 |
| A public repo can become private later | Check again at each start and before the first cloud request of a chat | 2 |
| Page fetching follows redirects without checking where they lead, so a web page could steer it to a program on the PC | Refuse local and private addresses, and check again after every redirect | 3 |
| A link in an answer can carry private text in its address | In private projects, links show as plain text to copy | 2 |

**What this does not protect against:** malware already running under Van’s Windows account, or someone using the unlocked PC. Windows updates matter here. Windows 10 now gets them only through Microsoft’s extended program, [reported to run to October 2027](https://bleepingcomputer.com/news/microsoft/microsoft-quietly-extends-free-windows-10-esu-support-to-october-2027), so the PC should be enrolled.

## Phone and laptop

Van chose Tailscale on December 30. The desktop still runs the models and keeps the chats. The phone and laptop open the same page over Van’s private Tailscale network, at home or away, and install it as an app.

- **How it connects.** [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve) runs on the desktop and passes requests to the app. The app itself still listens on 127.0.0.1 only. Tailscale Funnel, which would make the page public, is never used.
- **Off until Van turns it on**, from the desktop only. Turning it off takes effect at once.
- **Two locks.** A device must be signed in to Van’s Tailscale account, and must also be paired once with a short code shown on the desktop. A code works once and expires after five minutes, and repeated wrong codes stop pairing.
- **Lost phone.** A device list on the desktop removes any device at once.
- **What stays on the desktop.** Pairing, removing devices and making a project public can only be done there. The phone and laptop keep no copy of the chats.
- **Private still means private.** A private chat can be read on Van’s own paired devices, and the traffic is [encrypted from device to device](https://tailscale.com/docs/concepts/tailscale-encryption). It still never goes to a cloud model or a web search.
- **Being reachable.** The desktop must be on and awake. This phase adds starting the app at sign-in and keeping the PC awake while access is on.

The Tailscale account becomes a key to the chats, so it needs two-step sign-in. The desktop’s Tailscale name may appear in public certificate records, so it should not contain anything personal.

## Build order

Each phase ends in something usable and gets its own pull request.

| Phase | What Van can do at the end | Done when |
| --- | --- | --- |
| 1. Chat and switching | Chat with any installed model, switch mid-chat, branch and retry | Switching shows progress and never loses a message, a refresh keeps the reply, and the locks on the PC pass their tests |
| 1b. Phone and laptop | Open the chat as an app on the phone and laptop, at home or away | An unpaired device, a removed device and a device outside Van’s Tailscale network are all refused, and a reply survives a dropped connection |
| 2. Projects | Create projects, ask about files, approve notes, use Gemini in public ones | The planted-secret test passes, no project sees another’s data, and nothing saves without approval |
| 3. Research | Ask with citations and start full reports | Every quote is checked in code, private research makes no outside request, and going private cancels a running report |
| 4. Coding help | Ask about the repo, get diffs, open a coding session | Answers name the right files on Van’s own questions |
| 5. Several models | See the next section | Its gate is met |

**A set of about 40 saved questions** grows with the phases. Each answer is scored right, wrong or declined, and the set is rerun when a prompt, setting or model changes. It is separate from the frozen benchmark and never counts toward it.

**Tests** run without a model, Docker or Node, as the repo’s other tests do. The page has its own small test run.

## Later stage: several models together

In the first version, coordinator, research and coding are presets: a prompt, tools and settings applied to whichever model is loaded. Published tests mostly found that a team of models did no better than one good model given the same effort. Most of those tests used larger models, so this stage checks it on Van’s own hardware and tasks.

**It starts when** two useful models can stay loaded at once with room for a 32,000-token chat each. That means about 24 GB of GPU memory on one or two cards, and 32 GB of system RAM. Both are estimates to confirm before buying anything.

**What is compared, on the same questions:**

1. One model with one prompt
2. One model with role presets
3. A coordinator that hands work to a separate research or coding model
4. The same single model given as many tokens as the team used

Arm 4 matters because a team often looks better only because it spends more.

**Measured:** right answers, wrong answers, time to finish, tokens used, and how often a hand-off loses information. Each question runs three times.

**Gate:** the team is adopted for a job only if it beats arms 2 and 4 on that job by more than run-to-run noise, and takes no more than twice as long. The margin is fixed in writing before the runs start.

**Prepared now, at little cost:** every message records its role, model, tokens and time, and a preset names a role instead of a fixed model. A later coordinator can then be added without changing saved chats.

## Calls to check

These were not asked about, and each is easy to change now.

- Quick chats start private.
- Codex passages never go to a cloud model, even in a public project. This keeps the rule already in the code.
- Going public does not release a project’s older content.
- A full report pauses chatting while it runs.
- The first version cannot edit files or run commands.
- Only one switch or reply runs at a time.
- Search credits are shared with the paused benchmark, so the app shows the balance before spending any.

**The frozen benchmark stays untouched.** The chat runs its own copy of llama-swap on a different port, with its own settings and the current llama.cpp build. The two share one graphics card, so the app refuses to load a model while the benchmark’s server has one loaded. In the other direction, a **Free the graphics card** button unloads the chat model, which also happens after 15 idle minutes. Van presses it before starting a benchmark.

**Still open:** phase 1 first tests four settings on Van’s llama-swap (v272): the key, the allowed-sites list, one entry per model, and Think set per message. If one of the first two fails, the app starts llama-server directly, whose installed version has both. The website exposure of the benchmark’s own server is left as it is while that server is frozen.

## Projects as built (31 December 2026)

This is part 1 of 3 of projects. Where it differs from the text above, this section says what the app does. Its automated tests use no model. It was also checked on Windows with Gemma 4 E4B and Qwen3.5 9B; `docs/testing/local-chat-test-cases.xlsx` lists what was tested. The README describes how to use it.

| Earlier text | As built |
| --- | --- |
| One main repo, one topic and one folder; the repo is optional | A name, an optional topic, instructions, at most one folder and any number of repos, up to 20 places. It needs at least one |
| Codex areas can be switched on per project | Not built |
| Whole files go in under about 8,000 tokens, else 5 to 8 passages | All passages of the chosen files go in if they fit in 24,000 characters, else at most 8, and 3 from one file |
| The model sees the notes page and pinned files | There are none yet. It sees the app rules, the project's name, topic and instructions, the chat so far, then the passages and the question |
| A chat that outgrows the window offers a new one from a note | The app says the chat is too long |
| `chat.db` holds the files and their text index | `chat.db` holds projects, their places and each answer's passages. The word index is a file per project in `projects/`, and goes with the project |
| Projects start private and can be made public | There is no public setting yet. Everything stays local and nothing is sent out |
| Only making a project public is kept to the desktop | Making, changing and deleting a project, its instructions and choosing folders are desktop only. A paired device never gets a place's full path |

Also built, and not in the earlier text:

- Chats can be moved into and out of a project. A moved chat takes its earlier answers with it.
- Each question can use all files, picked ones or none.
- The model has no tools. The app picks the passages, then marks the answer by the source numbers in it: from the files, not found, or from memory. It does not check that a passage supports a sentence. This is weaker than the quote check of research.
- A script, `scripts/check_project_search.py`, measures whether the word search has the right file. Search by meaning is planned only if it shows the need.
- Network folders are refused by their `\\` path. A mapped drive letter is not caught.

**Left for parts 2 and 3:** the notes page and its approval, "Catch me up", and Gemini in public projects, with the public setting and the checks that go with it. Pinned files and codex areas are not built either. The planted-secret test of phase 2 belongs with the first route out.

## Part 2 as built (January 2027)

This is part 2 of 3 of projects: the notes page and "Catch me up". Where it differs from the text above, this section says what the app does. Its automated tests use no model. It was also checked on Windows with Gemma 4 E4B and Qwen3.5 9B; `docs/testing/local-chat-test-cases.xlsx` lists what was tested. The README describes how to use it.

| Earlier text | As built |
| --- | --- |
| Five headings: decisions, constraints, open questions, next steps, key files | Seven: current state and corrections were added |
| One short page | A list of single lines of at most 300 characters, and 6,000 characters in all. Every version is kept |
| "End chat + notes" ends the chat and drafts changes | "Draft notes" under the last answer. The chat does not end and can go on afterwards. The draft then says that the chat has gone on |
| The model drafts changes to the page | The model only proposes single lines. It reads the chat in parts of about 12,000 characters, then compares its lines once with the old ones that a model wrote, also those you changed, and can propose to remove one that a new line makes outdated. It never offers to remove a line that you wrote. Each removal has its own tick, so a new line only ever adds |
| Each line is linked to the message it came from | Each line also has a quote. The app looks the quote up in the chat and drops a line whose quote is not there |
| Hidden characters are made visible | They are taken out, and the line says so |
| Lines that read like instructions are flagged | As planned, by a list of English phrases. The app also looks at the sentence around the quote. It also flags a decision, constraint or correction that only the model said |
| The draft runs on the loaded model, or on the default one | It runs on the model that is picked in the page. There is no default |
| The notes page comes early in what the model sees, before the chat | It comes last among the passages of the question, and is a source with a number like them. An answer can therefore name it, and "No files or notes" leaves it out |
| A chat that outgrows the window offers a new one from a note | Not built. The app still says that the chat is too long |

Also built, and not in the earlier text:

- "Save to notes" under each message, for the selected words or the whole message.
- Each line says who wrote it: "You", "Model" or "Model, changed by you". A line that the person saved from an answer says "You, from the model's answer". The app takes this from the message, never from the page's request. The model reads "by the model" after the date of each line that came from a model.
- "Catch me up" on a project's start screen. The app lists the last question, the next steps and current state from the notes, the drafts that wait, and the commits and files that changed since that question. This list needs no model. A model writes two sentences about it only when asked, or one when the notes have no next step, and they are not saved.
- Commits are found by git's own record of where HEAD was, so a pull shows commits that were written before the last question. When that record does not go back far enough, the dates of the commits are used.
- One model job runs at a time: an answer, a load, a draft or a recap. Each refuses while another runs.
- A paired device can do all of this. It never gets a place's full path.
- The text of chats, notes, commits and files goes into no log.
- Deleting a chat takes its quotes out of every version of the notes. The lines stay, because the person approved them.
- A script, `scripts/check_notes_draft.py`, measures drafts by a real model on invented chats with known facts.

Known limits:

- A quote proves that the words are in the chat, not that the line is true.
- The list of phrases for orders is in English. An order that is spread over two sentences can be missed.
- The script measures drafts for a project without notes, so it does not measure the comparison with old lines.
- The prompts and sizes for drafts and recaps have not been tuned on real models yet. The script is there for that.

**Left for part 3:** Gemini in public projects, with the public setting and the checks that go with it. Pinned files and codex areas are not built either.

## Part 3 as built (January 2027)

This is part 3 of 3 of projects: public projects and Gemini. Where it differs from the text above or from the plan, this section says what the app does. Its automated tests use no model and no network. It also ran in a browser with stand-ins for Google, GitHub and the local model. It has not run against the real Google yet. The README describes how to use it.

| Earlier text | As built |
| --- | --- |
| A project is private or public | In a public project each chat is private or public too. Going public leaves all older chats private. Going private, moving a chat or deleting its project makes chats private |
| A reply takes the strictest mark of what the model read | A public chat is given only what may leave, whichever model answers, so it stays usable for Gemini. Marks are kept for each message and notes line |
| Repo files may go as they are on the pushed main branch | The file's content must have the hash that GitHub shows on the default branch of a public repo. CRLF counts as LF. Otherwise it must be released |
| Files are released by a tick | A release is for the exact content that was listed. A change holds the file back again |
| Notes are released line by line | Also, a line written while the project is public may leave at once, and a line changed while it is private stays. A line saved from a message follows the message and its chat |
| Check at each start and before a chat's first request whether the repo is public | Checked when files are searched or listed. A "public" is kept for 5 minutes, anything else for 1 |
| Making public needs a confirmation and a check that GitHub shows the repo as public | The confirmation shows the project's words, and is refused if they changed meanwhile. There is no check of the repo then: one that is not public just has its files held back |
| One gate for cloud models, searches and page fetches | `assistant/chat/outside.py`, for Gemini and for the question to GitHub. Web searches and page fetches are not built |
| A cloud model for public projects | Two, Gemini 3.5 Flash-Lite and Gemini Helium, to choose between per chat. Neither is ever a fallback |

Also built, and not in the earlier text:

- The gate looks again once the connection is up, right before the first byte: project, chat, marks, files, notes lines and the project's words. Going private or taking something back stops a running answer.
- Each request is written down when it starts, without its text, so the page can say how many went to Google for an answer. One that never connected does not count.
- The names of places and the dates and authors of notes lines are left out of what a public chat is given.
- Requests that change a project, its notes or its privacy carry what the page showed. If that is out of date, the app refuses.
- The index of each project keeps the hash of every file it read. It has a new version, so all files are read once more.
- The planted-secret test of phase 2 runs the whole app against stand-ins and looks for planted words in every request. It also takes each protection out and checks that the words then arrive.

Known limits:

- The scan for keys misses some forms, such as values without a digit, passphrases and split keys. It is a second net, after the marks.
- A repo that turns private can count as public for up to 5 minutes.
- Marks and releases survive going private and public again. The dialog lists them first.
- Two windows that edit one project with the same privacy: the last save wins without a word.
- What was sent cannot be called back.

**Not built:** research with web search in public projects, pinned files and codex areas.
