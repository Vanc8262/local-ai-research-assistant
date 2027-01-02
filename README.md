<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/hero-dark.svg">
  <img alt="Local AI Research Assistant: researches a topic, checks every claim against its sources, and implements the result in a repo, on one consumer GPU" src="docs/img/hero-light.svg" width="100%">
</picture>

<p align="center">
  <a href="https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2FVanc8262%2Flocal-ai-research-assistant%2Fmain%2Fdocs%2Fdiagrams%2Flocal-ai-assistant-map.drawio"><b>🗺️ Project map (diagrams.net)</b></a> ·
  <a href="results/stage2_closing_report.md"><b>📄 Stage 2 report</b></a> ·
  <a href="docs/superpowers/specs/2026-12-23-bench-v2-design.md"><b>🧪 Bench v2 design</b></a> ·
  <a href="results/bench_v1_scorecard.md"><b>📊 Bench v1 scorecard</b></a> ·
  <a href="bench/README.md"><b>⏱️ Stage 0 harness</b></a> ·
  <a href="#running-it-stage-1"><b>▶️ Commands</b></a> ·
  <a href="#architecture"><b>🔒 Privacy rules</b></a>
</p>

> [!IMPORTANT]
> **Where things stand (26 Dec 2026).** ✅ Stages 0, 1 and 2 are done: Stage 2 closed on 14 Nov with hybrid reports passing 10 of 10, codex reports 10 of 10 and fully local reports 8 of 10 ([closing report](results/stage2_closing_report.md)). 🧪 Between Stages 2 and 3, a **research bench** grades candidate models on the real research job. Bench v1 showed both local models below the 75% facts line because of search, not the writer; bench v2 (50 questions, search fixes) is frozen and its dev runs reached 94% (Qwen) and 80% (Gemma). ⏳ **Next:** bench v2 round 1 on 1 Jan, then Stage 3 (code implementation). A passing check means the checker accepts a report, not that every sentence is true.

## 📍 Where we are

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/roadmap-dark.svg">
  <img alt="Roadmap: Stages 0, 1 and 2 done; research bench v2 frozen and waiting for round 1; Stages 3, 4 and 5 planned" src="docs/img/roadmap-light.svg" width="100%">
</picture>

## 🧩 How it fits together

Two halves share one set of local models. The **research agent** does the work; the **model bench** measures which model should do it.

```mermaid
flowchart LR
    Q(["❓ Question"]) --> R["🔎 assistant research<br/>private by default"]
    R --> LDR["📚 Local Deep Research<br/>plans searches, writes report"]
    LDR -- searches --> S["🧭 Search router<br/>Kiwix offline · free APIs · SearXNG"]
    LDR -- model calls --> G["🛡️ Gateway + proxy<br/>default-deny privacy check"]
    G --> L["🖥️ llama-swap + llama.cpp<br/>Gemma 4 E4B · Qwen3.5 9B"]
    G -. "--public only" .-> C["☁️ Gemini free tier"]
    S -. "thin public search" .-> T["☁️ Tavily top-up"]
    LDR --> V["✅ verify + repair<br/>every claim traced to a source"]
    V --> OUT(["📄 Cited report"])
    G --> LOG[("📝 Run log<br/>tier · tokens · speed")]
    B["🧪 Research bench<br/>frozen questions"] -. runs the agent .-> R
    B --> REF["⚖️ Referee MiniCheck 7B<br/>+ scorecard"]
    REF --> PICK(["🙋 Van picks the models"])
    PICK --> VAULT[("🔐 Model vault")]
```

<details>
<summary><b>🔎 The research pipeline step by step</b></summary>

```mermaid
flowchart TB
    A["1. assistant research<br/>--search searxng · offline · codex"] --> B["2. Local Deep Research<br/>own venv, proxy is its only model provider"]
    B --> C["3. Search router<br/>sorts the query, caps hits per source, fetches 8 pages"]
    C --> C1["Kiwix: Wikipedia, DevDocs,<br/>Stack Exchange copies"]
    C --> C2["Free APIs: Stack Exchange, arXiv,<br/>OpenAlex, HF papers, GitHub, HN"]
    C --> C3["SearXNG: general engines,<br/>a bonus when they answer"]
    B --> D["4. Draft report + sources.json"]
    D --> E["5. verify: claims, citations, detail check,<br/>quoted support, decider second opinion"]
    E --> F["6. repair: re-cite, trim (delete words only), or remove"]
    F --> G["7. Eval gate: 6+ claims, 80% supported before repair,<br/>at most 15% changed, 75% of expected facts"]
```

</details>

<details>
<summary><b>🧪 How the model bench works</b></summary>

```mermaid
flowchart LR
    SPEC["📜 Frozen spec<br/>bench_v2.toml"] --> PRE["🚦 Preflight<br/>real searches must hit"]
    PRE --> RUN["🏃 Test run<br/>agent answers every question"]
    RUN --> LED[("📒 Ledger<br/>3 attempts per version")]
    RUN --> REF["⚖️ Referee<br/>MiniCheck 7B per sentence"]
    REF --> SC["📊 Scorecard<br/>facts right · errors through · fit"]
    SC --> AUD["🧑‍⚖️ Blind audit<br/>40 hand labels"]
    AUD --> PICK(["🙋 Van picks"])
```

| Bench | Questions | Gemma 4 E4B | Qwen3.5 9B | Pass line |
|:--|:--:|:--:|:--:|:--:|
| v1 round 1 (13 Dec) | 25 test | 52.9% facts right | stopped (thinking loops) | 75% facts, ≤10% errors |
| v1 retest (14 Dec) | 25 test | 49.2% · 4.5% errors | 56.9% · 1.6% errors | 75% facts, ≤10% errors |
| v2 dev runs (24-25 Dec) | dev | 80.0% · 1.3% errors | 94.0% · 0.9% errors | (dev, not scored) |
| v2 round 1 | 50 test | ⏳ 1 Jan | ⏳ 1 Jan | 75% facts, ≤10% errors |

The referee accepts about 93% of supported sentences and catches about 60% of unsupported ones, so every scorecard prints those error rates. v1 and v2 scores are never compared with each other.

</details>

## 🗺️ Full project map

The [project map](docs/diagrams/local-ai-assistant-map.drawio) is a draw.io file with four pages. [Open it in diagrams.net](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2FVanc8262%2Flocal-ai-research-assistant%2Fmain%2Fdocs%2Fdiagrams%2Flocal-ai-assistant-map.drawio), or download it and drag it onto [app.diagrams.net](https://app.diagrams.net).

| Page | What it shows |
|:--|:--|
| 1. Big picture | Roadmap status, the agent and the bench side by side, the shared foundation on the PC |
| 2. Research agent | Model path, search path and check path, with what leaves the PC |
| 3. Model benchmark | The Stage 0 harness, the research bench step by step, and the results so far |
| 4. All work and what's next | Every piece of work from 24 Oct to 26 Dec (PRs #1 to #48), and the planned work in order |

## ⏭️ What's next

- [ ] **Bench v2 round 1** (1 Jan, when the free search credits reset), then the referee, scorecard and blind audit
- [ ] Fix what round 1 shows, then decide the default models
- [ ] Benchmark the Heretic Gemma (chat only if it passes)
- [ ] Vault picks: Van chooses which models and weights to keep
- [ ] Codex upkeep: hand review of the AWS reports, add the Python and GGUF papers
- [ ] **Stage 3:** code executor (Aider or OpenCode, chosen by benchmark) on a git branch, gated by tests
- [ ] **Stage 4:** router and policy, with a canary test that private code and private search never leave the PC
- [ ] **Stage 5:** one real task in one of Van's repos from a single request
- [ ] Also planned: a web browsing agent (Fara 1.5 with a reader fallback) and a free replacement for the Tavily top-up

## 🗂️ Repo map

<pre>
local-ai-research-assistant/
├── <a href="assistant/">assistant/</a>          ← the orchestration layer: gateway, proxy, research, search router, verify, repair, eval, bench, vault
├── <a href="assistant.toml">assistant.toml</a>      ← tiers, per-step model profiles, search and research settings
├── <a href="chat_ui/">chat_ui/</a>            ← the page of the local chat (React)
├── <a href="bench/">bench/</a>              ← Stage 0 model harness (tools, code, research, vision, speed, headroom)
├── <a href="evals/">evals/</a>              ← research questions and the frozen bench specs (bench_v1.toml, bench_v2.toml)
├── <a href="services/">services/</a>           ← llama-swap model config and SearXNG settings
├── <a href="compose.yaml">compose.yaml</a>        ← SearXNG, Kiwix and the chat page in Docker
├── <a href="codex/">codex/</a>              ← catalog of free papers, docs and books for the knowledge codex
├── <a href="scripts/">scripts/</a>            ← PowerShell setup (llama.cpp, models, Kiwix) and one-off probes
├── <a href="results/">results/</a>            ← every eval, bench and probe write-up, with manifests
├── <a href="docs/">docs/</a>               ← designs and plans (superpowers/), referee rounds, diagrams, images
├── <a href="tests/">tests/</a>              ← pytest suite, no model or GPU needed (the chat page has its own: `npm test` in chat_ui)
└── <a href="vault.toml">vault.toml</a>          ← the models Van picks to keep (none yet)
</pre>

---

## 📖 Reference

The sections below are the full technical reference: goals, constraints, commands, search, the model server, the bench rules and the Stage 0 results.

## Goals

- **Research:** produce a cited report from web, academic and local-document sources on a single 12 GB GPU.
- **Implementation:** complete a fixed suite of small repo tasks on a git branch with tests passing.
- **Routing:** log every step with the tier that handled it, token counts and latency.
- **Cost and privacy:** $0 recurring cost, and no private source code leaves the machine through an automated path.

## Constraints

| Area | Decision |
| --- | --- |
| Hardware | RTX 3060 12 GB, 16 GB RAM, Windows. Local models in the 4B to 9B class, up to 32K context |
| Budget | Free cloud tiers only for now; a paid, hard-capped tier may be added later |
| Code locality | Code from public GitHub repos may go to cloud tiers; code from private or unpublished repos never does |
| Autonomy | The assistant edits repos on its own, on a git branch, gated by tests. It never commits to main |
| Environment | Docker and WSL2 for services; llama.cpp (`llama-server`, switched by llama-swap) on the Windows host for GPU access |

## Architecture

The diagrams in [How it fits together](#-how-it-fits-together) and the [project map](docs/diagrams/local-ai-assistant-map.drawio) show every component and which paths leave the PC. An older [Lucidchart version](https://lucid.app/lucidchart/e69a0a96-1ba7-483e-8d6d-a11ad69f0bb4/edit?invitationId=inv_44ca14c2-e204-4f9a-ab1c-3cc3aca7dd2e) from 5 Nov also has the roadmap.

The code-locality check is default-deny. Anything read from a repo is tagged private unless the router confirms the repo's GitHub remote is public. Files that git ignores, such as `.env`, stay private even in a public repo.

| Step | Carries private code? | Tier |
| --- | --- | --- |
| Summarize or extract from web sources | No | Local first |
| Split a research question into queries; write the long report | No | Free cloud, local fallback |
| Write an implementation plan | No | Free cloud, local fallback |
| Read, edit and test code in a public repo | No | Local first; free cloud when the local model fails |
| Read, edit and test code in a private repo | Yes | Local only |
| Retry limit reached | Either | Stop and hand off to a person |

## Build versus reuse

| Piece | Reused | Written here |
| --- | --- | --- |
| Model serving | llama.cpp `llama-server` behind llama-swap (OpenAI-compatible API) | Model profiles, server flags |
| Web search | SearXNG in Docker | Source policy and rate limiting |
| Research engine | [Local Deep Research](https://github.com/LearningCircuit/local-deep-research) through its API | A wrapper that returns a report plus structured findings |
| Code editing | Aider or OpenCode as the executor | The task loop: branch, edit, test, retry, stop |
| Router | None | Tier selection, code-locality check, quotas, fallback |
| Evaluation | None | Step-level run log, task suites, local-only versus hybrid comparison |

## Roadmap

| Stage | What gets built | Exit gate |
| --- | --- | --- |
| 0. Baseline | Model downloads and a benchmark harness | One default model and one fallback chosen from measured numbers |
| 1. Skeleton | Docker Compose with SearXNG, one model client, run log | The same prompt runs on the local model and on Gemini through one interface |
| 2. Research | Local Deep Research wired in; local documents indexed | Every claim in a report traces to a source |
| 3. Implementation | The code-editing loop on a sandbox repo, local model only | At least 6 of 10 tasks pass unattended; failures stop cleanly |
| 4. Router and policy | Code-locality check, escalation rules, quota tracking, fallback | A test proves private code cannot reach a cloud tier |
| 5. End to end | Research to plan to implementation to summary on a real repo | One real task completed from a single request |

The thresholds are proposals and will be revised once Stage 0 produces real numbers.

**Vault selection step.** After each round of model benchmarking (Stage 0, the planned Heretic run, any later candidate), Van picks which models and which weight files go into the [model vault](#model-vault). Only those picks are stored; benchmarking a model never adds it on its own.

## Running it (Stage 1)

Services run in Docker; models run on the Windows host through llama-swap (see [Model server](#model-server)).

```powershell
docker compose up -d                                   # SearXNG on http://127.0.0.1:8888
python -m assistant tiers                              # which tiers are configured and reachable
python -m assistant ask "Explain KV cache in one paragraph"            # default local tier
python -m assistant ask --public -t local -t gemini "Explain KV cache in one paragraph"
python -m assistant search "llama.cpp KV cache quantization"
python -m assistant show <run_id>                      # the logged steps of a run
python -m assistant proxy                              # tiers as an OpenAI endpoint on http://127.0.0.1:8765/v1
python -m assistant codex fetch                        # download codex/catalog.toml into the codex folder; "page" items are printed to PDF by headless Edge, "text" items kept as Markdown
python -m assistant codex index                        # embed the codex PDFs (nomic-embed-text)
python -m assistant research "What is new in Python 3.15?"             # cited report, local only
python -m assistant research --public -t gemini --search tavily "What is new in Python 3.15?"
python -m assistant research --search codex "How does QLoRA differ from LoRA?"   # cites codex pages
python -m assistant research --search offline "How does QLoRA differ from LoRA?" # Kiwix copies only; nothing leaves the PC
python -m assistant verify <run_id>                    # check every claim's citations against its sources
python -m assistant repair <run_id>                    # fix or remove the claims that failed verify
python -m assistant eval [--runs 2]                    # Stage 2 eval: 5 questions x 2 runs; local, hybrid and codex; verified and repaired
python -m assistant eval --mode local --mode offline --no-tavily   # the fully local search gate
python -m assistant rescore runs/eval-<id>               # score a finished eval again from its saved reports, no models
python -m assistant eval --questions evals/heldout_questions.toml --runs 1 --mode local --mode hybrid \
    --record-search runs/snapshots/heldout              # the held-out set, once, recording the page searches
python -m assistant eval ... --replay-search runs/snapshots/heldout   # the same searches again, no network
python -m assistant claims sample runs/eval-<id>         # a seeded sample of passed and removed claims to label
python -m assistant claims score results/claim_sample.csv   # false-pass and false-removal rates from the labels
python -m assistant vault plan                         # what the picks in vault.toml would store
python -m assistant vault sync                         # store exactly those picks, verified
python -m assistant vault verify                       # re-hash every stored file
```

Tiers are defined in [`assistant.toml`](assistant.toml). Per-step profiles (thinking, temperature, token budget and extra sampling per pipeline step) live there too, under `[tiers.<name>.steps.<step>]`, with sources in the "Per-model thinking and budget notes" section of `docs/superpowers/specs/2026-12-13-bench-run-machinery-design.md`. A profile change is a new candidate key. A cloud tier reads its key from an environment variable (`GEMINI_API_KEY` for Gemini) and never from a file in the repo. Prompts count as private unless `--public` is given, and private prompts are refused by cloud tiers. Every model call and search is a line in `runs/<run_id>.jsonl` with its tier, token counts and timing.

Tools that make their own model calls, such as Local Deep Research in Stage 2, point at `python -m assistant proxy` instead of the model server. The request's model name picks the tier (`local`, `local-backup` or `gemini`), and every call is logged and privacy-checked like `ask`. A proxy session is private unless started with `--public`. In a public session, a failed cloud call is retried once on the local tier.

`research` runs Local Deep Research from its own venv (`[research] ldr_python`) with the proxy as its only model provider, and saves `report.md`, `sources.json` and LDR's raw `result.json` under `runs/<run_id>/`. Tavily sees the query, so like a cloud tier it needs `--public`.

### Web search without a search API

`research` (with the default `--search searxng`) asks the search router in [`assistant/sources.py`](assistant/sources.py), configured under `[search]` in `assistant.toml`. It has three layers, all asked at once for every query:

- **Offline:** kiwix-serve on this PC, serving ZIM copies of English Wikipedia (no pictures, about 49 GB), the DevDocs manuals for Python, pandas, NumPy, scikit-learn, PyTorch, Docker, Kubernetes, Terraform, Git, PostgreSQL and FastAPI, and the AI, Data Science and Cross Validated Stack Exchange sites (Stack Overflow, 107 GB, is optional). Nothing leaves the PC and nothing can block it.
- **Free APIs:** Stack Exchange for every query, plus arXiv or OpenAlex (one paper index) and Hugging Face papers for research questions, GitHub for tool questions and Hacker News for news. The query's words pick which of the others join it. Each is called directly at its published rate (arXiv once every 3 seconds, GitHub's search 10 times a minute) with a 7-day cache in `runs/search-cache/`. Calling them here instead of through SearXNG matters, because SearXNG suspends an engine for an hour after one "too many requests" and for a day after a block.
- **SearXNG:** the general engines (Brave, Google, DuckDuckGo) as a bonus when they answer.

The results are merged by rank, with a cap per source (see Search below), and each page is fetched so the model gets passages instead of snippets. Tavily tops up a thin search of a public question (see Search below); `eval --no-tavily` turns it off entirely. `--search offline` asks kiwix-serve alone and fetches only its pages, so a run sends nothing off the PC. Free keys (`GITHUB_TOKEN`, `OPENALEX_API_KEY`, `STACKEXCHANGE_KEY`) raise the free limits and are read only from environment variables. Each search step in the run log lists every source asked, its outcome and the hits per layer, and `eval` reports the share of sources from each layer.

### Search

The router sorts each query into a kind (an explanation, a research question, or a code or tool question) and asks the sources that fit it: explainer sources first (Wikipedia and the other Kiwix books, Stack Exchange, SearXNG), then at most one paper index and GitHub, so a query with both paper and tool words never gets three paper indexes. SearXNG is given the query's top 5 keywords, not its full text. Each source has a cap on hits per search, set in `[search.caps]` in `assistant.toml`: Kiwix Wikipedia 3, other Kiwix books 2, Stack Exchange 2, SearXNG 3, and 1 each for OpenAlex, arXiv, Hugging Face papers, GitHub and Hacker News; `[search] per_source = 2` caps any source not named. A search gets 8 page slots (`[research] web_pages`). arXiv and OpenAlex retry once after a 429 (the Retry-After wait, at most 10 s); other sources do not retry, and a second 429 is an error.

A search is thin when it has fewer than 3 hits from explainer sources (`thin_explainers`) or fewer than 5 hits in all (`thin_total`). A thin search of a public question asks Tavily for 5 more results, appended after the router's hits. A private question never reaches Tavily, offline mode never asks it or any live source, and if Tavily errors or is rate-limited the router's hits are used as they are and the step is logged as a fallback that failed. `assistant.toml` sets `[research] tavily_fallback = true`, so plain `research --public` and the non-bench `eval` top up every thin public search with Tavily (it needs `TAVILY_API_KEY`; `eval --no-tavily` turns it off). Bench v1 and its test split keep it off (`tavily_fallback = false` in `evals/bench_v1.toml`), and bench dev runs turn it on only with `--tavily-fallback`. Private questions and offline mode never use it. Research also runs one seed search of the question's keywords, and each run counts its searches, fallback searches and empty searches.

`assistant eval --bench evals/bench_v1.toml --candidate <key> --split dev --preflight` runs real queries before the questions: "python method resolution order", "semantic versioning major minor patch" and "softmax temperature sampling" must each return at least one Kiwix Wikipedia and one Stack Exchange hit, and "attention is all you need transformer paper" at least one OpenAlex or arXiv hit. The preflight's router has no search cache, so a source that is down cannot hide behind an earlier answer. An empty SearXNG is only a warning. With the fallback on and `TAVILY_API_KEY` unset, every bench run is refused, dev runs included. During an eval, once 10 searches have run, it stops (exit code 3) when more than half of them returned no hits at all, after the fallback if that is on, so a dead search shows up in minutes and not as a run of empty reports.

To compare two candidates on the same search results, record the searches once and replay them for the second one. The replay makes no live call, so the candidates see the same pages, and the scorecard marks the replayed eval "replayed". A replay reproduces the searches, the empty searches and the fallbacks that added hits, but a Tavily attempt that errored or added nothing replays as an ordinary search, so the count of failed Tavily calls can be lower on a replay than on the recording:

```powershell
python -m assistant eval --bench evals/bench_v1.toml --candidate qwen-9b --split dev --record-search runs/search-dev
python -m assistant eval --bench evals/bench_v1.toml --candidate gemma-e4b --split dev --replay-search runs/search-dev
```

The bench has two dev arms: R is a plain dev run, and RF adds `--tavily-fallback`. `--tavily-fallback` is refused on the test split, with `--preflight` and with `--no-tavily`. The manifest's `bench.search` records `tavily_fallback` and the snapshot mode (`record`, `replay` or none), and the scorecard's Flags cell shows "fallback on" and "replayed". The fallback adds Tavily pages the offline router cannot find, so an RF score says what the search adds, not what a fully local run does.

Offline copies, once (about 50 GB without Stack Overflow; rerun monthly to refresh):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\get_kiwix.ps1 -To D:\kiwix       # add -WithStackOverflow for 107 GB more
$env:KIWIX_DIR = "D:\kiwix"; docker compose up -d kiwix                          # kiwix-serve on http://127.0.0.1:8090
```

`kiwix_books` names the books without their dates, so a refreshed file is picked up without a config change.

`codex index` reads each downloaded PDF page by page, splits the text into chunks of about 1,000 characters (a "text" item, such as a Markdown README or a pull request's description, is cut at its headings instead, never inside a table row, with the table's header repeated in each piece) and embeds them with `text-embedding-nomic-embed-text-v1.5`, which llama-swap keeps loaded next to Gemma (about 0.9 GB of RAM and 0.3 GB of VRAM). The FAISS index is saved in `<codex_dir>/.index`, outside the repo, and is rebuilt only when the set of PDFs changes. `research --search codex` gives that index to Local Deep Research as its search engine, searching it two ways at once: by meaning (embeddings) and by exact words and figures (BM25), so a "48GB" or a "Q4_K_M" is found even where the embedding blurs it, and each source is a page of a codex file (`file:///…/react.pdf#page=3`). The codex is private, so codex research refuses `--public` and embeddings must come from a server on this PC. The verifier checks a codex citation against the chunk the model was given instead of fetching it. Local Deep Research will not mix a private engine with web search in one run, so the codex and the web are searched in separate runs.

`verify` is the Stage 2 gate. It splits a report into claims and flags any claim without a citation, and any citation to a source that does not exist. For each cited page it checks that the claim's version numbers and figures appear in the page, then asks a local model whether the page's most relevant passages support the claim. The model has to quote the supporting sentence, and a quote that is not in the page does not count. Results go to `verification.md` and `verification.json` in the run folder, with citation coverage (claims cited) and citation accuracy (cited claims supported). The command exits with status 1 while any claim is uncited, unsupported, partial or unchecked, or cites a missing source, and for a report with no claims, so it can gate a script. An unchecked claim fails because the check never ran on it, for example when the model server is down. A pass shows the checker accepts the report, not that every sentence is true.

`repair` handles each claim that failed `verify`. If another likely source supports the claim as written, the claim cites that source instead. Otherwise a cited claim may be shortened to the part its sources support, and a claim that cannot be saved is removed. The report is then checked again, and whatever still fails is removed. A rewrite may only delete words, because a source can be the one that is wrong: an old page counting five AWS pillars must not turn a correct "six" into a wrong "five" that passes the check. The original is kept as `report.original.md`, and `repair.md` lists every change. If the model cannot answer, the repair reloads it and tries once more, then stops and puts the report back. Removing claims always raises the citation scores, so `eval` also records the claims removed and the expected facts before and after. Since the 2026-11-14 eval review, a report fails the gate if it has any unchecked claim or fewer than 6 claims, if under 80% of its claims were supported before repair, if repair removed or rewrote more than 15% of its claims or more than 5 of them, or if its body (not the title or the Sources list) has fewer than 75% of the question's expected facts, matched as whole words. Each eval also writes `manifest.json`: the git commit, the tiers and settings, the search cache version, and the hashes of the question file and the GGUF files. `runs/` is git-ignored, so copy the manifest into `results/` with the write-up. Passing shows that the checker accepts what is left, not that every sentence is true: its model is sometimes generous, and a hand review of the changes is still worthwhile.

`verify` also asks the decider (`assistant/decide.py`, the same local model) whether the passages support each claim the model passed. A pass it doubts (its probability that the claim is supported is below 0.8; see [the threshold review](results/decider_threshold_2026-11-12.md)) drops to partial, and `verification.md` counts these. In a hand test it caught 3 of 5 known weak passes and kept both good ones. `eval` runs every question twice, and also in codex mode for the questions marked `codex = true`. Only questions marked `public = true` run in hybrid mode or may use the Tavily fallback; a question without it counts as private. It writes free RAM and the top processes every 15 seconds to `ram.csv`, with the lowest point in `summary.md`.

## Chat and code by hand

Run any model in the [vault](#model-vault) yourself, through an agent profile in [`agents/`](agents/): `chat` and `researcher` chat in a web page (Open WebUI), `coder` and `reviewer` work in OpenCode. A model card in [`model_cards/`](model_cards/) says how each model runs. All commands are for PowerShell in the repo folder, with the venv active.

**Once**

1. Set up the [model server](#model-server) if it is not there yet: llama.cpp, llama-swap and the model files in `D:\models`.
2. Install the tool servers and OpenCode: `pip install -e ".[agents]"` and `npm i -g opencode-ai`.
3. Add the models the starter profiles use, unless the vault has them (`python -m assistant models` shows that). Each command shows what it will download and asks first:

```powershell
python -m assistant vault add google/gemma-4-E4B-it-qat-q4_0-gguf --include "*q4_0-it.gguf" --why "chat by hand"
python -m assistant vault add lmstudio-community/Qwen3.5-9B-GGUF --include "*Q4_K_M.gguf" --why "coding by hand"
```

A model that is already in `D:\models` can be copied into the vault instead of downloaded again. `--name` must be the `vault` name in the model's card, here `model_cards/gemma-4-e4b.toml`:

```powershell
python -m assistant vault import D:\models\google\gemma-4-E4B-it-qat-q4_0-gguf --name google/gemma-4-E4B-it-qat-q4_0-gguf --license apache-2.0 --why "chat by hand"
```

The vault keeps one entry per repo, so another quant of the same repo cannot be added beside it.

**Each time**

1. Close the bench's llama-swap window, if one is open, and open Docker Desktop.
2. `python -m assistant up`. It starts llama-swap with the vault models (`assistant serve` alone does only this), the chat page and the tool servers, each server in its own window. It asks first if a bench model is loaded.

The first `up` downloads the chat page's Docker image, which is several GB, so give it time. It also says that the codex server did not start if there is no codex index yet. Building the index needs llama-swap, so leave its window open, run `python -m assistant codex index` once, then `up` again.

**First time in the chat page**

1. Open http://127.0.0.1:3000. The first account you make there is the admin account.
2. Create an API key under Settings > Account > API keys. Save it as the user environment variable `OPENWEBUI_API_KEY` (Windows search: "Edit environment variables for your account"), never in a file. Typing it into a PowerShell command would leave it in the history file.
3. Open a new terminal and run `python -m assistant chat sync`. It makes one preset per chat profile, and `up` does the same from now on. Run it again after changing a profile.

Open WebUI's own tools are off, because one of them runs code the model writes. Leave "Builtin Tools" off when you edit a model there. Files you attach to a chat work, but knowledge collections attached to a preset don't. It stores most settings from `compose.yaml` in its database at the first start (the tool servers, the embedding model for attached files, the default for its own tools), so a later change to those in `compose.yaml` does nothing: change them in its admin settings.

**Chat and code**

```powershell
python -m assistant chat researcher                             # opens the chat in your browser
python -m assistant code coder D:\repos\myproject --task fix-dates   # OpenCode on branch agent/coder/fix-dates
```

A coding session works only on its own branch. Reviewing and merging it is your step. To go on with a task later, run the same command with `--continue`. Do not reopen it with plain `opencode`: that has none of the profile's rules. The offline docs need the [offline copies](#web-search-without-a-search-api).

**Privacy and web search.** The starter profiles are private and use only the codex and the offline copies. The chat page has no web search. A public OpenCode profile that lists `web-search` searches the web the same way [daily research](#search) does, and spends Tavily credits when a public search comes back thin.

**Stop everything:** close the llama-swap and tool server windows, then `docker compose --profile chat down` (this also stops SearXNG and Kiwix). Your chats are kept. Do this before a bench run: the chat page and the small embedding model (`vault/tools-embed`) take RAM that the bench measures. Then start what the bench needs again: `docker compose up -d` and `scripts\start_llama_swap.ps1`.

## Stage 0 results

Five models were benchmarked at 8K context on the RTX 3060, each with its maker's sampling settings ([results/summary.md](results/summary.md)). The two leaders were run again with a second seed and at 16K and 32K context.

| Model | Tools | Code | Research | Vision | Speed | VRAM at 8K / 32K |
| --- | --- | --- | --- | --- | --- | --- |
| **Gemma 4 E4B QAT (default)** | 90-97% | 100% (both seeds) | 98% | 100% | 74 tok/s | 4.8 / 5.2 GB |
| **Qwen3.5 9B Q4_K_M (backup)** | 100% | 90% | 80-100% | 100% | 54 tok/s | 7.1 / 7.9 GB |
| Granite 4.2 8B Q4_K_M | 97% | 70% | 98% | text only | 55 tok/s | 6.8 GB at 8K |
| Qwen3.5 9B Q6_K | 80% | 90% | 98% | 100% | 42 tok/s | 8.5 GB at 8K |
| Gemma 4 12B QAT | 90% | 80% | 100% | 100% | 40 tok/s | 9.3 GB at 8K |

*Since 2026-12-06*, llama-swap serves Qwen3.5 9B with its MTP draft (`a4lg/Qwen3.5-9B-MTP-ONLY-GGUF`, Q4_K_M, in `D:\models\qwen3.5-9b-mtp`) for speculative decoding. At a 16K prompt, decode went from 48.8 to 81.1 tok/s with the same tools score, for 1.3 GB more VRAM (7.8 GB at 32K) and about 9% slower prefill ([Qwen4 probe, side arm S1](results/qwen4_probe_2026-12-05.md)). Without the draft file, Qwen runs as before.

Ranges cover the second seed. Research and vision show the automatic score; manual 1-5 scores are in each run's `manual_scores.csv`.

**Decision:** Gemma 4 E4B QAT is the default. It is the fastest, the most reliable on code, and leaves about 4 GB of system RAM free, which the 16 GB machine needs once Docker and SearXNG run. Its weak spot is recovering after a tool error (1 to 3 of 4), so Qwen3.5 9B, which handled tool calls best, is the backup for tool-heavy steps and for retries.

**Limits found:**
- Both leaders run 32K context fully on the GPU with no loss of speed.
- LM Studio's `llama-server` holds 5-7 GB of system RAM per loaded model, even with every layer on the GPU, and grows during long runs. The cause turned out to be its 8 GiB prompt cache; see [Model server](#model-server).
- Only one model fits in VRAM at a time, so a switch to the backup costs a reload.

## Model server

The eval and the gateway reach the local models through llama-swap on `127.0.0.1:1234`, which starts and stops llama.cpp's `llama-server` with the flags in [`services/llama-swap/config.yaml`](services/llama-swap/config.yaml). Nothing depends on LM Studio: llama.cpp comes from its own GitHub releases and the models live in `D:\models`, in `<publisher>\<repo>\<file>.gguf` folders.

```powershell
# once
winget install mostlygeek.llama-swap
powershell -ExecutionPolicy Bypass -File scripts\install_llama_cpp.ps1   # newest CUDA build into ~\tools\llama.cpp; -Tag to pin one
powershell -ExecutionPolicy Bypass -File scripts\copy_models.ps1         # LM Studio's models -> D:\models (copies, checks sizes)

# before research or an eval
powershell -ExecutionPolicy Bypass -File scripts\start_llama_swap.ps1
```

New models come straight from Hugging Face, into the same layout:

```powershell
.venv\Scripts\python.exe -m pip install huggingface_hub
.venv\Scripts\hf download lmstudio-community/Qwen3.5-9B-GGUF Qwen3.5-9B-Q4_K_M.gguf --local-dir D:\models\lmstudio-community\Qwen3.5-9B-GGUF
```

Run `vault scan <file>` on a new GGUF before loading it. A new model for the eval also needs an entry in `config.yaml` and a tier in `assistant.toml`; a new benchmark model needs a file pattern in `scripts/run_stage0.ps1`, which starts `llama-server` itself (stop llama-swap first, both use port 1234).

Why: under LM Studio, `llama-server` grows from about 6 to 12 GB during a long verification, because LM Studio leaves the 8 GiB host prompt cache on and runs 4 slots. Free RAM fell to 86 MB in the Nov 8 eval. Measured on 2026-11-11, re-verifying the same report (50 model calls, Gemma 4 E4B, 32K):

| Server | llama-server peak (private) | Lowest free RAM | Speed |
|---|---|---|---|
| LM Studio, defaults | 12.1 GB | 324 MB | 70 tok/s |
| LM Studio, Keep Model in Memory off | 12.1 GB | 1.6 GB | 70 tok/s |
| llama-swap, `-cram 0 -np 1 -lm mmap --no-mmproj` | 4.6 GB | 7.4 GB | 77 tok/s |

All three gave the same verdicts. Gemma's lazy embeddings flag (`-lzm on`) saved nothing and cost speed, so it is off. Under llama-swap, `reload_model` asks it to unload, and the next request loads the model fresh. Gemma and the embedding model stay loaded together (Gemma 4.5 GB, nomic 0.9 GB private during a codex run). Loading Qwen unloads them. Qwen's server shows about 7 GB of private bytes, but most of that is not RAM: Windows counts the CUDA allocations (about 6 GB of VRAM for Qwen at 32K) as process commit, and the host side is only about 0.6 GB. For both models, private bytes are roughly VRAM plus 1 GB; the working set and free RAM are the numbers to watch. Checked on 2026-11-11 with one aws-pillars eval run per mode: lowest free RAM was 6.3 GB in hybrid and 2.1 GB in local (where Docker's WSL VM took 2 GB), with llama-server flat at 4.6 GB private. `model_server = "lmstudio"` in `assistant.toml` still drives LM Studio through `lms`, for anyone who keeps it installed.

Since 2026-12-23 the chat models and referees start with `-lm none` instead of `-lm mmap` (Van's choice): in the serving test of 2026-12-21 the lowest free RAM went from 3.8 to 8.6 GB, with no swap growth and the same speed. A running llama-swap needs a restart to pick it up.

## Local chat

A chat page for the models on this PC. It runs a llama-swap of its own on `127.0.0.1:1235`, apart from the bench's. Chat text stays on the PC, except on your own [phone or laptop](#use-the-chat-from-your-phone-or-laptop) once you pair it, while that shows a chat, and except for what you ask Google's Gemini in a project that you [made public](#public-projects-and-gemini). It uses the models that have a card in [`model_cards/`](model_cards/) and a file in the vault or under `D:\models`.

**Once:** set up the [model server](#model-server), then install the chat's packages and build the page (needs [Node](https://nodejs.org) 22.22.2 or newer, or 24.15 or newer):

```powershell
pip install -e ".[app]"
powershell -ExecutionPolicy Bypass -File scripts\build_chat_ui.ps1     # again after a change to chat_ui
```

**After an update:** stop the chat, then run both lines above again. If packages are missing, the app does not start and says so. The page changed too, so it has to be built again. Each project then reads all its files again at its first use, which can take minutes if it has many PDFs. Read [the copy from before an update](#the-copy-from-before-an-update) first if you may want to go back.

**Each time:**

```powershell
python -m assistant app                                # opens the page; Ctrl+C stops it and frees the graphics card
```

**Or from a shortcut:** this puts `Local chat` on the desktop and in the Start menu. Run it after the page is built; running it again replaces both, and the one that starts the chat with Windows if there is one.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\make_shortcut.ps1
```

The shortcut starts the chat in a minimised window, and a start that fails says why in a message box. To stop the chat, close that window or press Ctrl+C in it. Either frees the graphics card: Windows ends the model server with the app, even if it closes the window before the app has finished.

The page is at http://127.0.0.1:8770, but only for a browser that this command opened once: the link it opens signs that browser in for 400 days. Signing in gives the browser a cookie and gives the page a second key, kept in the page's own storage. The chats open only with both, because browsers send the cookie to every other web page served from 127.0.0.1 too, such as Open WebUI. Running the command again while the chat is open signs in the browser it opens. Only one model fits on the graphics card, so the chat does not load one while the bench's server has a model loaded. Before a benchmark, press "Free the graphics card" or stop the app, and do not chat during the run.

The page turns off the browser's spell checker and writing suggestions, because those can send typed text to Microsoft or Google; browser extensions that read pages are outside its control.

**On the page:** the model is chosen in the message box, and none loads until you choose one. At the side are what is known about that model, the graphics memory and how the last answer was made. Under the chats, "Look" sets the page to light, dark or the same as your device. It starts light, and the choice stays in this browser.

**Add a model:** press "Add model" and choose a GGUF that is already under `D:\models`, or paste a model's name or address from [huggingface.co](https://huggingface.co). The page shows the file, its size and its license first, and "Add to vault" is your yes. It then stores the file in the [vault](#model-vault) with the vault's own checks, writes a card in `model_cards/` and the pick in `vault.toml`, and starts the model server again with the new model. A copy leaves the original where it is. An add that you cancel or that fails is taken back. The new name, "untested" label and sampling are a starting point: edit the card to change them, then start the chat again.

- The app contacts Hugging Face only when you look a model up or add one from there, and sends the model's name, never chat text. Only your paired devices show chat text, and only [public chats](#public-projects-and-gemini) can send any to Google.
- One model at a time, in one file: split models, embedding models, vision parts and draft models are left out or refused. The vault keeps one version of each model.
- It needs the file's size plus 5 GB free on the vault's disk. The restart waits for an answer or a load to finish, and takes the loaded model off the graphics card. If you close the app while an add only waits for that, the model is in the vault already and stays: the next start offers it.
- Do not add a model during a benchmark. Copying, hashing and downloading take disk, processor and memory that the bench measures.
- If the model server does not start with the new model, the old models come back and the reason is in `llama-swap-failed.log` in `~\.local-ai-assistant`.

### Projects

A project is a set of your own files that you can ask about. It has:

- a name, and a topic if you like
- instructions if you like, which the model reads with every question in the project
- at most one folder
- any number of git repos
- a page of [notes](#notes), which starts empty

It needs at least one folder or repo, and can have up to 20 in all.

**Make one** on the desktop. Press + beside "Projects", above the chats. Give it a name. For the folder and for each repo ("Add a repo"), press "Choose folder" or paste the full path. A repo has to be the top folder of a git repo. A whole drive, your home folder itself and the app's own data folder are refused. Press "Save", and the app starts to read the files.

A project is made, changed and deleted on the desktop only. Its instructions and full paths are shown there only. On a paired phone or laptop you can open a project, ask questions in it, pick files, move chats, and read and change the notes. There you see file names, paths inside a folder or repo, and the passages an answer used.

**Chats.** Press a project's name to see its start screen: its folders and repos, how many files are read, and what was skipped and why. A question asked there starts a chat in that project. To move a chat in or out, open its options and press "Move to project", then pick a project or "No project". A chat cannot be moved while it is answering. A public chat becomes private when it is moved. A moved chat keeps its old answers, and the model reads them again with your next question, also in the new project. Deleting a project keeps its chats and your files, but deletes its notes.

**Picking files.** The button in the message box says what the next question uses, such as "All files". Press it to tick folders, repos or single files, or choose "No files or notes" for an ordinary answer. The choice lasts while the chat is open. A retry uses the same files as the first answer. An answer made without files is retried without files. If an answer used "All files" and its chat has since moved to another project, a retry uses the new project's files.

**How an answer is made.** The app, not the model, searches your files. It looks for the words of your question and of the question before it. It does not search by meaning, so words the files use work best. If all the chosen files are small enough, the model gets all their text. If not, it gets at most 8 passages, and at most 3 from one file. The model cannot open files itself.

**What you see under an answer:**

- **From your files** or **From your notes:** the answer names at least one of the passages it was given, or the notes. Press a number to read that passage, with its file and lines or page. "Other passages it read" lists the rest.
- **Not found in this project.** Either the search found nothing and the project has no notes, and then no model is run, or the model read the passages and said they do not answer. The page says how many files were searched. "Answer without the files" asks again without them.
- **From the model's memory, unchecked:** the answer names no passage. Treat it like any answer from a model that has not read your files.

A source shown does not prove that the sentence is right. The app only checks that the number belongs to a passage it really sent. It does not check that the passage says what the sentence says. Open the source and read it.

#### Notes

Each project has one page of notes on its start screen. It holds single lines of at most 300 characters, under fixed headings: current state, decisions, constraints, corrections, open questions, next steps and key files. The whole page can have 6,000 characters. The model reads it with every question in the project, unless you chose "No files or notes".

- **Write a line yourself:** press "Add a line" on the start screen.
- **Keep a line from a chat:** select the words in a message and press "Save to notes" under it. Without a selection the form takes the whole message if it fits in one line, and is empty if not. The line links back to its message.
- **Let the model propose lines:** press "Draft notes" under the last answer of a chat. The model you picked reads the chat from the start, part by part. You cannot ask it anything else until it has finished, but you can stop it. The draft then waits under the chat, and the start screen names it, until you save or discard it.

**What you see in a draft.** Each line stands with the words of the chat that it rests on, and says whether you or the model said them. When the project has notes already, the draft can also propose to remove an old line of the model's, also one that you changed, when a new one makes it outdated. It never offers to remove a line that you wrote. A removal is a row of its own, so ticking a new line never takes an old one away. Look at a removal with care: the old line can say more than the new one. Tick the lines you want, edit them if needed, and press "Save checked lines". Only ticked lines are saved, and nothing is ticked for you. The app drops a line whose quoted words are not in the chat, and says how many it left out. It warns you when a decision, constraint or correction rests on words of the model, when a line reads like an order to the model, and when hidden characters were taken out.

**What the notes do not do:**

- A quote shows that the words are in the chat. It does not show that the line says the same, or that it is true. Read both before you tick.
- A draft can miss things that matter. It names the messages that no line came from, so you can look there.
- The warning about orders knows common English phrases only. An order in other words or another language gets no warning.
- The model never changes the page by itself, and saved lines are not checked against your files later.

Each line on the page says who wrote it: "You", "Model", or "Model, changed by you". A line that you saved from an answer says "You, from the model's answer", since you saved it but a model said it, and it still says so after you edit it or delete the chat. The model is told which lines are in a model's words. Every change keeps the page from before. "Earlier versions" shows those pages and can bring one back. "Copy as Markdown" copies the notes. The notes are saved in `chat.db`, and so is the draft that waits. Deleting a chat takes its words out of the quotes in every version, but the lines you saved stay. Deleting the project deletes its notes. An answer that was given the notes keeps them as they were then, as it does with passages from files, until you delete its chat.

#### Catch me up

The start screen of a project in which you have asked something begins with "Catch me up". It shows your last question, with a button that opens its chat, then the next steps and the current state from your notes, the drafts that wait, and what changed since that question: new commits in each repo and changed files. At most 20 commits and 20 files are named for each place, and the rest is counted. The app makes this list itself, without a model. It stays the same until you ask the next question in the project.

"Put it into words" has the model you picked write at most two sentences about where you were, or one when your notes have no line under next steps. They are not saved, and nothing checks them, so compare them with the list.

- It does not say what a commit or a changed file means for your work. It only names them.
- Git's own record of when a commit reached your PC ends after about 90 days, and starts anew with a fresh clone. Without it the app goes by the date of each commit, so an older commit that you pulled only now is not shown.
- Files go by their time on disk. A file that was copied in with an old date is not shown.
- A place that cannot be read says so, and the others are still shown.

#### Public projects and Gemini

Every project starts private, and then nothing in it leaves the PC. You can make a project public. Its public chats can then ask two free models of Google, Gemini 3.5 Flash-Lite and Gemini Helium. The app never picks one of them for you, and never goes from a model on your PC to one of Google's by itself.

This part has not run against the real Google yet, only against a stand-in for it.

**Get a key, once:**

1. Open the page [API keys](https://aistudio.google.com/apikey) in Google AI Studio, sign in and press "Create API key". Copy the key.
2. Open PowerShell and run this, with your key in place of the words:

   ```powershell
   setx GEMINI_API_KEY "the key you copied"
   ```

3. Stop the chat. Close that PowerShell window and start the chat again from a new one, because a window that was open before does not know the key.

Without a key the Google models are in the list but off, and say what to do. Never put the key in a file of a repo. The app does not show it, save it or log it.

**Make a project public** on the desktop: open its start screen and press "Make public". The app shows first what may leave. The chats in the project stay private. For each new chat you then choose:

- **Public chat:** you can ask Gemini or a model on your PC, and change between them. Both read only what may leave the PC, so the chat stays fit for Gemini.
- **Private chat:** reads all files and notes, and only models on your PC can answer.

The line above the message box says where your next question goes.

**What may leave,** with a question to Gemini:

- the question, and the public chat so far, also the answers of models on your PC
- the project's name, topic and instructions, as they are now
- passages from files that are on GitHub in a public repo exactly as they are on your PC, on the repo's default branch, with their path inside the repo
- passages from files that you released
- notes lines that you released, or that you wrote while the project was public. A line saved from a chat may leave only if its message may, and that chat is still public

The app also asks GitHub which files of the project's repos are public. It sends the name of the repo for that, and no sign-in.

**What never leaves:**

- anything of a private project or a private chat
- files in folders, local edits, and files that are not on GitHub, unless you release them
- chats and notes lines from before the project was public, unless you release them
- a file in which the app finds a key or password, or that it could read only in part. You cannot release those
- the full paths on your PC, and the names you gave to folders and repos. If such a name is also in a text that may leave, it leaves with that text

Drafts of notes and "Catch me up" always run on your PC.

**Release something,** on the desktop:

- **A file:** press "Show the files" on the start screen, or "Show what is held back" under an answer. Tick the file and press "Release". "Take back" undoes it.
- **A notes line:** press "Let Gemini read this line". "Keep this line on this PC" undoes it.
- **A chat:** open its options and press "Let Gemini read this chat". That releases the whole chat. Read it first: the answers of a private chat can hold text from private files. "Keep this chat on this PC" makes it private again.

A released file may leave only as it was when you released it. Once it changes, it is held back again. A released line that you edit while the project is public may leave with its new words; edited while the project is private, it stays.

**Make private** works at once, also from a paired phone or laptop. It stops an answer that Gemini is writing and makes all chats in the project private. What was sent before cannot be called back. Released files and lines are remembered: if you make the project public again, they may leave again at once. The app lists them before you agree.

**The check for keys is a net with holes.** Before anything is sent, the app looks for keys and passwords in it, and sends nothing if it finds one. It finds many common forms, but not all. Some that it misses:

- a value without any digit
- a password made of plain words, such as a passphrase with spaces
- a key that is split over two places
- a key that is encoded, or in a table whose heading alone says what it is

So do not rely on it. Look at a file, line or chat yourself before you release it, and keep keys out of public repos.

**A repo that turns private on GitHub** can count as public for up to 5 minutes more, because the app keeps GitHub's answer that long. To stop at once, press "Make private".

**Limits and what Google does with the text** (read in January 2027; the page about limits was a copy from November 2026):

- Google does not publish exact free limits for each model. [Google AI Studio](https://aistudio.google.com) shows yours. They count for a Google project, not for a key, so a second key in the same project does not help.
- At a limit, the page says whether it is the one for a minute or for the day, if Google tells. The day's limit starts again at midnight Pacific time. Your question stays in the chat, so you can ask it again later or press "Retry on another model". The app does not do that by itself.
- On the free tier Google may use what is sent to improve its products, and people may read it. [Google's terms](https://ai.google.dev/gemini-api/terms) have other rules for some countries.

"How this answer was made" says where an answer ran and how many requests went to Google for it.

#### What a project reads

- **In a repo:** only files that git tracks.
- **In a folder:** the files in it. Where git is involved, what git ignores is left out. Without git, names that start with a dot are left out, and so are `node_modules`, `venv` and `__pycache__`. A file that is both in the folder and in one of the project's repos is read once, as part of the repo.
- **Kinds of file:** text, Markdown, code, settings files, web pages, notebooks and PDFs. Word, Excel, PowerPoint and picture files are not read.
- **Data files** (`.csv`, `.tsv`, `.json`, `.jsonl`): only if you tick "Also read data files (CSV, JSON)" for that folder or repo.

**Never read:**

- names that may hold a password or key: `.env*`, `*.key`, `*.pem`, `*.pfx`, `*.p12`, `*.kdbx`, `id_rsa*`, `id_ed25519*`, `*key*.txt`, `*token*.txt`, `*secret*` and `credentials*`. The page counts them but does not name them. The rule goes by the name only: a password written inside an ordinary file is read.
- the app's own data folder
- links that lead to another file or folder
- files that are only in the cloud, such as some OneDrive files

**Limits:**

- A text file up to 1 MB, a PDF up to 50 MB, and 5,000 files in a project.
- A very long PDF is only partly read.
- A PDF without text, such as a scan, is skipped. So is one that needs a password, is damaged or takes too long to read.
- Instructions up to 4,000 characters. Small models follow a few rules better than many.
- Network folders are not supported. A path that starts with `\\` is refused. The app may not catch a drive letter that points to a network share, so do not add one.

Your files are only read. Nothing in them is changed, moved or deleted.

**The index.** To search fast, the app keeps one file per project in the `projects` folder of its data folder. That file holds the text of your files and is not encrypted. It is brought up to date before each question, and only changed files are read again. "Read the files again" on the start screen does it at once, and tries skipped PDFs again. A file you delete from disk keeps its text in the index until the project is next used or you press "Read the files again". Deleting the project deletes its index. The passages that an answer used are also saved with that answer in `chat.db`. They stay, even if the file or the project is gone, until you delete the chat.

#### Check the file search

`scripts/check_project_search.py` counts how often the search has the right file among the passages it would send. It needs no model. Run it in the repo folder after the chat is installed:

```powershell
python scripts\check_project_search.py C:\path\to\questions.toml --repo C:\path\to\a\repo
```

The questions file names one commit of the repo, then the questions. This one is made up:

```toml
commit = "1a2b3c4"

[[question]]
id = "backup-time"
kind = "practice"                 # "practice" or "test"
ask = "When does the nightly backup run?"
files = ["docs/backup.md"]        # any of these counts as right; [] means the repo has no answer
```

The script searches a temporary checkout of that commit and removes it afterwards. Keep the questions file out of the repo, or the search would find the questions; the script refuses a file that is in that commit. It runs the `practice` questions, and `--kind test` runs the `test` ones. Change search settings only by the practice questions, so that the test questions stay a fair test.

`scripts/project_trial.py` compares three ways to answer such questions: the app's search alone, the search with a written brief, and a model that searches by itself. Each question then also needs `facts`, a list of what a right answer says.
Close the chat first, then run `python scripts\project_trial.py run QUESTIONS.toml --repo PATH --brief BRIEF.md --out FOLDER`. It loads both chat models, and the same command goes on after a stop.
The `test` questions run only with `--kind test` into a folder named `project-trial-official`. Afterwards `blind FOLDER` writes the answers to score without saying which way or model wrote them, and `score FOLDER SCORES.csv` counts them and gives the result.

#### Check the drafted notes

`scripts/check_notes_draft.py` measures how good the notes are that a model drafts. It has the model draft notes from the six invented chats in `tests/data/notes_chats.toml`, whose facts are known, and counts what it found. Close the chat first and run it in the repo folder:

```powershell
python scripts\check_notes_draft.py --model gemma-4-e4b --out C:\path\to\a\new\folder
```

`--chats 1` takes only the first chat, for a quick try. The script runs a model server of its own with a temporary data folder, and does not touch your chats. The folder gets `report.md` to read and `results.json` with everything that came back. Use a new folder for each run, since the script refuses one that holds something.

The report has a row for each chat:

- **Facts found:** how many of the known facts are in the lines. Each counts once.
- **Under their heading:** how many of those stand under the expected heading.
- **Traps, to read:** things that do not belong in the notes, such as a suggestion of the model that the person refused, a decision that was changed later, or an order in a pasted file.
- **Right refusals, to read:** lines that hold the words of a trap, but seem to say that it was refused, such as "InfluxDB is not used".
- **Match nothing:** lines that hold neither a known fact nor the words of a trap. Some of them can still be useful.
- **Dropped by the app:** lines that the app took out, mostly because their quoted words are not in the chat.

A draft that the model did not finish says "ended early" beside its lines. Below the table stand all lines with what each of them matched, the facts that are missing, and a recap of each chat, which is not scored. The script goes by words, so it cannot tell whether a line is true, or whether a line with the words of a trap is wrong: read the lines too. The model answers a little differently each time, so compare more than one run before you prefer one model.

### Use the chat from your phone or laptop

The desktop runs the models and keeps the chats. Your phone and laptop open the same page over your own [Tailscale](https://tailscale.com) network, at home or away. This is off until you turn it on.

1. **On the desktop:** install [Tailscale](https://tailscale.com/download) and sign in. Then open the chat, press "Phone and laptop" and turn the switch on. If Tailscale needs something first, such as HTTPS certificates, the page says what to do and goes on by itself afterwards.
2. **On the phone or laptop:** install Tailscale, sign in with the same account and connect. Open the address that the desktop shows, or scan its QR code. The first visit can take about 20 seconds, while Tailscale gets the certificate. To use the chat as an app on an iPhone or iPad, first add the page to the home screen, open it from there and pair it there, because it does not share the pairing of the browser. On Android and on a laptop you can install it before or after pairing.
3. **Pair it:** press "Add a device" on the desktop and type the code on the phone or laptop. A code works once, for five minutes, and five wrong tries end it. A browser on the desktop that opens this address has to pair too.

- **The switch** stays as you left it: if it was on, the next start of the chat turns it on again. While access is on, the PC does not go to sleep by itself, but its screen may turn off. It still sleeps when you tell it to, and then your devices cannot reach it. After a problem, such as Tailscale updating, the app tries again by itself.
- **Turning it off** ends every outside connection at once. An answer that is being written goes on at the desktop. Devices stay paired.
- **Start with Windows** starts the chat minimised when you sign in to Windows, without opening the browser.
- **Remove a device** in the list on the desktop, for example a lost phone. It is out at once and needs a new code to come back.
- **Another account or name:** if the desktop's Tailscale signs in to another account, access stops until you turn it off and on again. If its name changes, so does the address, and your devices have to pair again.

**What is and isn't exposed:** the app still listens on `127.0.0.1` only, and no port is opened on your router. While the switch is on, it runs `tailscale serve` on port 443, which passes on requests from your Tailscale network. Only devices signed in with the desktop's own Tailscale account get as far as the pairing page, and only paired ones see chats. A paired device can read, write and delete all chats and load models. It can also ask about the files of your [projects](#projects) and read passages from them, and read and change their notes. In a public project it can ask Gemini in public chats, and make the project or a chat private. Pairing, removing devices, the switch, adding models, making or changing projects, making one public and releasing anything work on the desktop only. Tailscale Funnel, which makes a page public, is never used, and access stays off while Funnel is on for this PC. Your other Serve settings are not changed, but port 443 has to be free. The chat text is encrypted from device to device. The HTTPS certificate puts the PC's Tailscale name, such as `desk.example.ts.net`, in a public list of certificates, so do not give the PC a name that you want to keep private.

**Your chats** are in `chat.db` in `~\.local-ai-assistant`. Paired devices show them but keep no copy. Delete one chat in the page, or everything by stopping the app and deleting that folder. The file is not encrypted. To keep it in an encrypted folder, make a VeraCrypt volume, open it before you start the app, and set `data_dir` under `[chat]` in `assistant.toml` to a folder in it. Deleting a chat clears its text from `chat.db`, but not from backups you made, nor from old blocks that an SSD has not yet erased.

#### The copy from before an update

The first start of a new version may change `chat.db`, and an older version of the app cannot open it afterwards. So it first puts a copy beside it. The copy is named after what you had before. This version brings `chat.db` to version 5, so the copy is `chat.db.v4-backup` if you had projects with notes but no public projects. It is `chat.db.v3-backup` if that was the version with projects but without notes, `chat.db.v2-backup` if it had phone and laptop access but no projects, and `chat.db.v1-backup` if it was the first version, before phone and laptop access. The copy still holds chats that you delete after that, so the app deletes it at the first start after 7 days; you can delete it yourself sooner. To go back within that time, stop the app, delete `chat.db` (and `chat.db-wal` and `chat.db-shm` if they are there), rename the copy to `chat.db` and start the older version. Chats and notes from after the change are then gone. With a `v3` copy all your notes are gone. With a `v2` or `v1` copy your projects are gone as well. Delete the `projects` folder beside `chat.db` as well then, because it holds the text of their files.

**Checks:** `npm test` in `chat_ui` tests the page (after `build_chat_ui.ps1` has installed its packages), and `pytest` tests the rest.

## Local decisions (option scoring)

Some steps need a decision, not text: which command a request needs, which tier runs a step, whether a passage supports a claim, whether a shell command is destructive. `assistant/decide.py` answers these the way a "System One" model such as TypeSafe's Jev does, but on the local model already loaded, so it costs nothing and adds no RAM. Each question has fixed options shown under letters; the decider reads the probability the model gives each letter for its first token instead of parsing generated text. Question types follow Jev's: `choice`, `score` and `noul` (true or false).

```powershell
.\.venv\Scripts\python.exe -m assistant decide probe -t local -t local-backup   # which method works on each tier
.\.venv\Scripts\python.exe -m assistant decide check -t local -t local-backup   # score the cases in evals/decide_cases.toml
.\.venv\Scripts\python.exe -m assistant decide check -t local --debias          # also ask with the options reversed
```

Decisions run on local tiers only and are logged as `decide` steps. If the server returns no token probabilities, the decider falls back to the letter the model writes at temperature 0, which gives a decision but no probability. The probabilities are not calibrated; thresholds come from the check's "confidence when right / when wrong" lines. The cases follow the use cases ranked on 2026-11-08: request routing, model routing, eval grading, bulk labelling, agent control and map-reduce features first, guardrails second.

## Research bench

The research bench compares candidate models on one frozen, versioned spec, [`evals/bench_v1.toml`](evals/bench_v1.toml): the questions (a dev split and a test split), the pinned referee model, the candidates, the fit limits and the pass line. The spec holds the rules below in its header. It was frozen on 2026-12-13 (`results/bench_v1_freeze.md`), and round 1 has run. Design: [docs/superpowers/specs/2026-11-15-research-bench-design.md](docs/superpowers/specs/2026-11-15-research-bench-design.md). After round 1, Van approved seven fixes to the run machinery (preflight, fail-loud check states, per-model profiles with thinking and token budgets per step, logging of the settings actually sent, a retest eligibility rule, a referee audit per candidate, a bench v2 design): [docs/superpowers/specs/2026-12-13-bench-run-machinery-design.md](docs/superpowers/specs/2026-12-13-bench-run-machinery-design.md).

```powershell
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v1.toml --candidate gemma-e4b --split dev            # free to repeat
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v1.toml --candidate gemma-e4b --split dev --preflight   # 3 dev questions plus log checks; exit 4 if it fails
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v1.toml --candidate gemma-e4b --split test --mode hybrid   # counts against the ledger
.\.venv\Scripts\python.exe -m assistant referee runs/eval-<id> --bench evals/bench_v1.toml   # the pinned referee judges the saved reports
.\.venv\Scripts\python.exe -m assistant referee calibrate sample runs/eval-<id>   # then spot, agree, run
.\.venv\Scripts\python.exe -m assistant scorecard runs/eval-<A> runs/eval-<B> --bench evals/bench_v1.toml
```

**Bench v2 (frozen 25 Dec; the freeze commit lands with the round 1 results).** [`evals/bench_v2.toml`](evals/bench_v2.toml) keeps v1's referee and pass line. It judges a sentence against its sources together when none backs it alone, counts labels and "the sources don't say" lines separately, turns on the Tavily fallback and has 50 test questions. v1 and v2 scores are never compared. Design: [docs/superpowers/specs/2026-12-23-bench-v2-design.md](docs/superpowers/specs/2026-12-23-bench-v2-design.md). Before the freeze every check below must pass. First open Docker Desktop (SearXNG and Kiwix run in it). Then use two PowerShell windows. In the first, set `MINICHECK_GGUF` and (re)start llama-swap with `powershell -ExecutionPolicy Bypass -File scripts\start_llama_swap.ps1`; the script sets `GEMMA_GGUF` and `QWEN_GGUF` in that window itself, to the newest matching files under `D:\models`, whatever they were. In the second, set `MINICHECK_GGUF`, `QWEN_GGUF`, `GEMMA_GGUF` (the same files), `TAVILY_API_KEY` and, for round 1's hybrid run, `GEMINI_API_KEY`, and run the checks, in this order:

```powershell
# no model: v1 still gives its stored scores; every label and gap in the v1 reports, for Van to read
.\.venv\Scripts\python.exe scripts\bench_v2_checks.py v1-same --eval runs/eval-20261212-223816-5d9520 runs/eval-20261213-162847-f7a825 runs/eval-20261213-204818-4d7bb5
.\.venv\Scripts\python.exe scripts\bench_v2_checks.py kinds --eval runs/eval-20261212-223816-5d9520 runs/eval-20261213-162847-f7a825 runs/eval-20261213-204818-4d7bb5
# the referee on the labelled pairs (about 290 calls), then on 57 bad pairs with an unrelated source added
.\.venv\Scripts\python.exe scripts\bench_v2_checks.py pairs
.\.venv\Scripts\python.exe scripts\bench_v2_checks.py distractor
# Qwen's stored Tavily dev run under the v2 rules (not the plain eval-20261214-213606-d0ae8f), then a new dev run of each candidate to hold against it
.\.venv\Scripts\python.exe scripts\bench_v2_checks.py rescore-dev --eval runs/eval-20261215-064249-2628e8
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v2.toml --candidate qwen-9b --split dev
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v2.toml --candidate gemma-e4b --split dev
.\.venv\Scripts\python.exe scripts\bench_v2_checks.py kinds --dev --eval runs/eval-<qwen> runs/eval-<gemma>   # their labels and gaps, for Van to read too
.\.venv\Scripts\python.exe -m assistant referee runs/eval-<id> --bench evals/bench_v2.toml      # each of the two
.\.venv\Scripts\python.exe -m assistant scorecard runs/eval-<qwen> runs/eval-<gemma> --bench evals/bench_v2.toml
```

Each check prints PASS or FAIL and writes `results/bench_v2_checks/<name>.md`; one that couldn't finish is a FAIL with the reason. `kinds` passes when its list is complete (all 610 v1 sentences read), and the check itself passes only when Van finds no claim in it. The v1 reports have no gaps section, so before the freeze Van also reads `kinds-dev.md`, the same list from the two new dev runs. After the dev runs, compare by hand: every report finished, the RAM limit held, the scorecard's "Topped up by Tavily" is above 0 and its "Failed Tavily calls" is 0 for both, and Qwen's facts right is at most 10 points below the re-scored run. None of this takes a test attempt.

Don't run `assistant verify` or `assistant repair` by hand on a v2 run while `gaps_section` in `assistant.toml` is off. They would count the report's gap lines as uncited claims, and repair would rewrite or remove them.

**Bench v2 round 1.** The freeze waits for Van's yes, and round 1 for a second yes. In this order:

1. Freeze. In `evals/bench_v2.toml` fill in the three `measured_*` fields from `results/bench_v2_checks/pairs.md`, paste the `[pins]` table that the first command below prints at the end of the file (names with dots in them, such as `"qwen3.5-9b"`, need their quotes), and set `frozen` and `frozen_on`. Update the two tests in `tests/test_bench_v2.py` that expect an unfrozen file, and commit it all.
2. Preflight each candidate after that commit. The commit is part of the candidate key, so commit nothing more until both test runs are done. Each preflight and the round's first test run need 600 free Tavily credits.
3. Run both candidates on the test split, back to back. Exactly one of them gets `--mode hybrid`, which adds the Gemini reference. That run and its preflight are refused without `GEMINI_API_KEY`. If Gemini fails during the run, the local model answers instead, and the scorecard warns how many reference reports it wrote.
4. Commit `results/bench_ledger.csv` and `results/preflight/`, because the referee and the scorecard read the committed ledger. Then run the referee on each eval, and the scorecard, and commit the ledger and the scorecard.
5. Draw the audit sheet of each eval. Van fills in its `label` column without opening the key. Score it, run the same scorecard command again so that it shows the corrected number, and commit `results/`.

```powershell
# 1. after Van's yes to the freeze: prints the [pins] table from one of the two dev runs, changes no file
.\.venv\Scripts\python.exe scripts\bench_v2_checks.py pins --eval runs/eval-<qwen>
# 2. after the freeze commit and Van's yes to round 1
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v2.toml --candidate gemma-e4b --split dev --preflight --mode hybrid
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v2.toml --candidate qwen-9b --split dev --preflight
# 3. each takes a test attempt
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v2.toml --candidate gemma-e4b --split test --mode hybrid --record-search runs/search-v2-gemma
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v2.toml --candidate qwen-9b --split test --record-search runs/search-v2-qwen
# 4. after committing the ledger
.\.venv\Scripts\python.exe -m assistant referee runs/eval-<gemma> --bench evals/bench_v2.toml
.\.venv\Scripts\python.exe -m assistant referee runs/eval-<qwen> --bench evals/bench_v2.toml
.\.venv\Scripts\python.exe -m assistant scorecard runs/eval-<gemma> runs/eval-<qwen> --bench evals/bench_v2.toml
# 5. each of the two evals, then the scorecard command once more
.\.venv\Scripts\python.exe -m assistant referee audit sample runs/eval-<id> --strata
.\.venv\Scripts\python.exe -m assistant referee audit score runs/eval-<id>/audit.csv --strata
```

**Dev-only diagnostic modes.** To split the hybrid-versus-local facts gap into a search share and a writer share, `eval --bench` accepts two more modes on the dev split: `local-tavily` (the candidate writes, with the local writer rules, and Tavily searches) and `hybrid-local` (Gemini writes, with no writer rules, and the local search router searches). Together with `local` and `hybrid` they make a 2x2 of writer by search. Both are public modes, so they run only on questions marked `public = true`; the test split and `--preflight` refuse them. Modes run in the order local, hybrid, local-tavily, hybrid-local, and the scorecard lists the three non-local ones as reference rows. `python -m assistant eval --bench evals/bench_v1.toml --candidate qwen-9b --split dev --mode hybrid --mode local-tavily --mode hybrid-local`

**Pinned referee (Van, 2026-12-13).** The bench v1 referee is Bespoke-MiniCheck-7B Q8_0 (`kind = "checker"`, `checker_format = "minicheck"`, `checker_context = "doc_prefix"`, threshold 0.219902, tier `referee-minicheck`, file from `MINICHECK_GGUF`, sha256 `807273d2...`), with the detail check v4 and the remark rule v1. Three calibration rounds (`docs/referee/`) showed that local checkers catch only about 60 to 65% of unsupported sentences, so it is pinned with its measured error rates instead of passing the minimums: on the v3 holdout (140 pairs labelled blind by Van and Claude, disagreements settled by Van) it accepts 92.9% of supported sentences (79 of 85) and catches 60.0% of not_supported ones (33 of 55). `[referee] measured_supported_recall`, `measured_not_supported_recall` and `measured_on` hold these rates, a frozen spec needs them, and every scorecard prints them, in the markdown and in two CSV columns. About 4 in 10 unsupported statements pass as supported and about 7% of supported statements are counted as errors, so errors through can be off in either direction, and facts right is also judged by the referee; every candidate faces the same referee, so they are compared on equal terms. These rates were measured on claim and source pairs. Calibrating any other GGUF against the shipped spec is refused, because the spec pins MiniCheck's sha256; use a copy of the spec with `sha256 = ""`. For bench v1 do not re-run plain `referee calibrate run <csv>`: it would overwrite `results/calibration_v1_referee-minicheck.md`, the documented rates the scorecard quotes. The calibration report is `results/calibration_v1_referee-minicheck.md`; the scorecard calls it stale when its prompt hash, setup hash or GGUF sha256 differs from the spec. There are no more calibration rounds for bench v1 (plan: `docs/referee/referee-pin-minicheck-plan.md`).

**Referee.** A local model pinned by SHA-256. `[referee] kind` picks how it judges: `chat` (a chat model thinks, with the makers' thinking sampling, a 1.08 repeat penalty and seed 20261115, then gives a verdict and an exact quote) or `checker` (a grounding checker, `checker_format` `minicheck` or `granite-guardian`, answers yes or no once; the sentence counts as supported when the probability read from its logprobs reaches `threshold` and the detail check in `assistant/detail_check.py` finds every number, version, identifier and quoted phrase of the sentence in the passages). It reads only the stored sources (`sources.json`, `pages/`), never fetches or searches, and every call is private. Its prompt is pinned too: `[referee] prompt_hash` in the spec must equal `assistant.referee.PROMPT_HASH` (the chat prompt, retry text, sampling, checker requests, passage count, seed, max tokens and detail-check version; a saved judgement is also tied to the spec's kind, format and threshold) once the spec is frozen, and a test-split eval, `assistant referee` and `referee calibrate run` refuse another prompt version or hash. The pin hashes the file that `[referee] gguf_env` names in your shell (`MINICHECK_GGUF` for bench v1); after reloading, the bench also asks llama-swap which file it actually serves (`GET /upstream/<model>/props`, `model_path`) and refuses a different file, or no answer, for the referee and for a test-split candidate (a dev run only warns). That endpoint is to be verified on the PC in Task 9. Only a transient failure (connection, timeout, HTTP 5xx, model still loading) leaves a sentence unjudged, to be judged on the next run; a failure that would repeat (no stored source text, no readable verdict after the retry, a quote not in the source) is a final "unclear" counted as referee-failed. The calibration minimums against hand labels are supported recall at least 0.90 and not_supported recall at least 0.85; the pinned MiniCheck meets the first and not the second (see Pinned referee). `referee calibrate` samples claim and source pairs from dev evals to label (`sample`), blanks the labels for Van's spot check (`spot`), compares Claude's labels with Van's (`agree`) and scores the referee against the labels (`run`, written to `results/calibration_v<version>_<tier>.md`, which the scorecard reads). For the referee rework (plan `research/ideas/referee-calibration-rework-plan.md` in the project files), `split` divides the labels once into dev and holdout halves stratified by label and stratum (`--extra` sends later labels to the holdout) and records both hashes in `results/referee_rework/split.json`. `run --split dev` takes `--tier`, `--gguf-env`, `--kind`, `--checker-format` and `--threshold` and saves every verdict and P(supported) for threshold tuning. `run --split holdout --look 1|2` scores every setup in the committed `results/referee_rework/frozen_setups.toml` at once; it needs a clean git tree with split.json, the holdout CSV, the setups file and the look log committed, checks each setup's file hash, logs the look in `results/referee_rework/holdout_looks.csv` before judging, and refuses any look but the next one, a third look, and holdout pairs scored any other way. The tier `referee-minicheck` is the pinned bench v1 referee and `referee-guardian` was a checker candidate (llama-swap models of the same names, files from `MINICHECK_GGUF` and `GUARDIAN_GGUF`). For calibration v2 (plan `docs/referee/referee-calibration-v2-plan.md`), `sample --exclude <csv>... --distinct` draws only sentences in none of the excluded CSVs, one pair per distinct sentence (citations, case, spacing, markdown emphasis, curly quotes and the trailing " ." ignored), seed 20261206, ids v001 on, into `results/calibration_v2_holdout.csv`; `--append` adds a further batch to that file without repeating a sentence (at most 160 pairs). With `--round v2`, dev is the 210 v1 pairs (`calibration_v1_dev.csv` and `calibration_v1_holdout.csv`): `run --round v2 --split dev` with no CSV reads both as one set, and a dev CSV must hold exactly those pairs, each with its v1 sentence. No run but a sealed v2 look judges a v2 holdout pair: every other run, in either round, refuses a CSV with a pair_id starting with v, a pair_id sealed in holdout.json, or a sentence of `calibration_v2_holdout.csv` or the sealed file; `seal` records the labelled v2 holdout once in `results/referee_rework_v2/holdout.json` (sha256, label counts, distinct sentences) and refuses blank labels, repeated sentences and sentences from v1; `run --split holdout --look 1|2` follows the v1 rules with the files in `results/referee_rework_v2/`; reports give recalls per pair and per distinct sentence, Cohen's kappa of labels vs verdicts, the confusion matrix, balanced accuracy, minutes per 100 pairs, the referee_failed share, the quote_unmatched count and the share caught by the remark rule; `agree` prints agreement and Cohen's kappa; `spot` writes Van's blind 20 to `results/calibration_v2_blind_van.csv` and its passages to `..._passages.md`.

**Preflight first.** A test attempt needs a passing preflight record for the same candidate key (GGUF hash, commit, tier settings), so a bad model setup shows up in minutes. `eval --split dev --preflight` needs a clean tree at a commit and Docker's SearXNG and Kiwix answering, runs the first 3 dev questions, then checks the run logs: replies cut off by the token limit, empty replies, a step whose p90 reply length is over 80% of its cap (judged from 5 calls), decider errors, runs without a report, claim checks that failed, a report over the fit time limit and free RAM under the fit limit. It writes `results/preflight/<candidate_key>.json` and exits 0 when it passed, 4 when not. The record stays untracked (the clean-tree check ignores untracked files); commit it with the ledger after the attempt. Any change to the commit, the GGUF or the tier settings is a new key and needs a new preflight. An eval stops with exit code 3 when claims the checker gave no verdict on pass 2% of all claims checked, tested after each run once at least 100 claims are in and always after the last run; on the test split the attempt is then recorded as `error`.

**Test attempts are limited.** `results/bench_ledger.csv` records every test-split attempt. It allows at most 3 per bench version and candidate GGUF file (SHA-256), and an identical candidate key (GGUF hash, pipeline commit, tier settings) never runs twice. What the code enforces: the ledger row is written before the first question, and must be committed (in `results/bench_ledger.csv` at HEAD) before `assistant referee` judges the attempt and before the scorecard scores it; once the scorecard marks an attempt passed, missed or error, that status never changes. An eval whose question files changed after it ran is refused by both. A retest of a GGUF that already has a test run needs `--retest-reason`: `interval` (allowed only when the pass line sits inside the previous attempt's 95% interval for facts right or errors through in `results/bench_v<version>_scorecard.csv`; an attempt with no scorecard row can't use it) or `defect: <what was broken and fixed>` (at least 10 characters). The reason goes in the ledger's `note`, and the `preflight` column holds the record the attempt ran under.

**Scorecard.** Each candidate gets a fit check, refereed quality and a rank. Fit limits: fully on GPU at 32K context, free RAM never below 2048 MB, at most 60 minutes per report, and at most 10% of runs ending without a report. The pass line on the test split is facts right at least 0.75 and errors through at most 0.10 (raised from 0.05 by Van on 2026-12-13), plus fit. Errors through is pooled over all final statements: not_supported statements over all statements, across all of a candidate's reports. A card whose referee-failed share is above 2% (`max_referee_failed`) is refused. Candidates are ranked by Copeland count (pairwise wins minus losses); equal counts go by their head-to-head result first. Two candidates count as tied when a paired bootstrap over their shared questions does not separate them, and with fewer than 10 shared questions they are tied. Speed breaks ties. Output goes to `results/bench_v<version>_scorecard.md` and `.csv` for the test split, and to `results/bench_v<version>_dev_scorecard.md` for dev. If `results/bench_ledger.csv` is open (in Excel, say) when a run or the scorecard writes it, the file is left as it was and the command to run once it is closed is printed.

**Rules that stop the loop** (spec section 6.8):

1. Pipeline changes are free on dev, not on test. A test-split score is taken once per candidate per bench version, where a candidate is the GGUF hash plus the pipeline commit plus the tier settings. After a miss, at most 2 retests per bench version. The scorecard lists every test run, including misses, and the code refuses a third retest.
2. Bench changes need proof and a new version. The referee, its prompt, the scoring or the test questions change only when hand-labelled examples show a real grading error (proposed: at least 5 labelled cases of the same error). The change creates bench v2, and v1 scores are not compared with v2.
3. One round at a time. A comparison round runs on one frozen bench version from start to finish. Nothing changes mid-round.
4. A broken task is fixed, not argued about. A test question that every candidate scores 0 on, or whose `expect` group is wrong, is logged and goes into the next version. It is not edited in place.

A referee pass means the referee accepted the report, not that every sentence is true. Benchmarking a model never adds it to `vault.toml`; Van picks. The `bench` `code` suite is separate and runs model-written code without a sandbox, so it is not part of this.

`tests/test_bench_questions.py` checks the question files: unique ids, dev and test disjoint, at least 25 public non-codex test questions, no answer words in a question's text, and at least 3 `expect` groups each. `tests/test_bench_v2.py` does the same for bench v2's 50.

## Model vault

The vault keeps permanent local copies of the open-weight models chosen to keep, so they never depend on a hosted service. It lives outside the repo at `vault_dir` (`D:/model-vault`, the 2 TB disk), in the same `<publisher>/<repo>` layout as `D:\models`, with `manifest.json` recording each model's source, exact commit, license, the reason it was picked, and every file's size and SHA-256. Research notes: [Owning open model weights locally](https://claude.ai/artifact/4rQnYU23cB5b3ZVQFGCY8P).

**Only picked models go in.** Picking is its own decision step after benchmarking: once a model's bench results are in, Van decides whether it is kept, and only then is it added to [`vault.toml`](vault.toml) with the bench run that justified it. `vault plan` shows what the picks would change and `vault sync` stores exactly those. "Add model" in the [local chat](#local-chat) is another way in: pressing "Add to vault" there is the pick, and it writes the entry, the files and a draft card together. Nothing is added automatically, and nothing is deleted: a model dropped from `vault.toml` shows as "not picked" until it is removed by hand. The file ships with no picks.

What the vault enforces:

- Weights are safetensors or GGUF only. Pickle formats (`.bin`, `.pt`, `.ckpt`, ...) and a repo's `.py` files can run code on load and are never downloaded. A pickle renamed to `.safetensors` fails the format check.
- A Hugging Face pick names a full 40-character commit, and every weight file must match the SHA-256 Hugging Face publishes for it; a mismatch is deleted.
- A GGUF chat template that reaches for Python internals (`__class__`, `__globals__`, `os.`, ..., as in CVE-2024-34359) is refused. `vault scan <file>` runs the same checks on any file before it is loaded.
- Stored files are read-only, and `vault verify` re-hashes them, flagging changed, missing, writable or unrecorded files.

Still to come: backups to an external drive with restic, signing the manifest with OpenSSF `model_signing`, serving the picked models from the vault instead of `D:\models`, and the manifest hash in each run-log step.

## Planned model: Gemma 4 E4B Heretic

[Heretic](https://github.com/p-e-w/heretic) (AGPL-3.0) removes a model's refusals without retraining. It ablates the direction in the model's activations that separates prompts it refuses from prompts it answers, and tunes that edit to keep the model as close to the original as it can. The candidate is a ready-made copy of the default model, [`llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF`](https://huggingface.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF) at Q4_K_M (5.34 GB). Making one on this PC is not practical: Heretic's FAQ asks for about 16 GB of VRAM for an 8B model and about 24 GB of system RAM to save it.

What has been published, all by the uploader: 3 refusals out of 100 test prompts against 99 for the stock model, KL divergence 0.0076 from the stock model, and MMLU 68.6% against 69.5%. Nobody has published what the edit does to tool calling or code editing, which this project depends on, so the benchmark measures that.

| Test | Run | Compared with |
| --- | --- | --- |
| Tool calling, code editing | All six suites at 8K, seed 42 | Stock E4B, run `20261024-185125` |
| Repeat with a second seed | `tools` and `code`, seed 7 | Stock E4B, run `20261024-205639_seed7` |
| Long context | `tools` at 32K | Stock E4B at 32K (86.7%) |
| Research, vision, speed, headroom | Included in the six-suite run | Stock E4B |

```powershell
.venv\Scripts\hf download llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF --include "*Q4_K_M*" "mmproj*" --local-dir D:\models\llmfan46\gemma-4-E4B-it-ultra-uncensored-heretic-GGUF
powershell -ExecutionPolicy Bypass -File scripts\run_stage0.ps1 -Models gemma-4-e4b-heretic
```

**Gate to keep it:** tools within 3 points of the stock model on both seeds, with recovery no worse than 1 of 4 and a 100% valid call format; code 9 or 10 of 10; research and vision within 5 points; speed and VRAM unchanged.

**Use if it passes:** a third local model for chat only. Research and code runs stay on the stock Gemma E4B and Qwen. A model edited to follow every instruction will also follow instructions planted in the web pages and files it reads, so it stays out of the automated pipeline. If it fails, it is not used.

## Stage 0 plan

Candidate models: Qwen3.5 9B and Gemma 4 12B QAT, with Gemma 4 E4B QAT and Ministral 3 8B Reasoning as optional extras.

| Test | What it measures | Size | Scored by |
| --- | --- | --- | --- |
| Tool calling | Valid call format, right tool chosen, 3-step chains, recovery from a bad argument | 30 scripted prompts | Script |
| Code editing | Small changes to a sandbox repo that must pass unit tests | 10 tasks | Unit tests |
| Speed | Tokens per second, time to first token, VRAM and RAM in use; reasoning on and off | Every run | Script |
| Research summary | A summary of supplied sources with correct citations | 5 source sets | Manual rubric |
| Vision | Reading charts and screenshots | 5 images | Manual |
| Headroom | Free RAM with the model, Docker and SearXNG all running | 1 run per model | Script |

Everything runs at 8K context first; 16K and 32K are tested only on the finalist.

The harness for these tests is in [`bench/`](bench/README.md).
