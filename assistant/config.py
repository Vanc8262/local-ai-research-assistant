"""Load assistant.toml into plain dataclasses."""
from __future__ import annotations

import os
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from .sources import LIVE_SOURCES

KINDS = ("local", "cloud")
MODEL_SERVERS = ("lmstudio", "llama-swap")
LOOPBACK = ("127.0.0.1", "localhost", "::1")   # hosts that are this PC
STEPS = ("research", "check", "repair", "decide")   # pipeline steps a tier can be profiled for
STEP_KEYS = ("temperature", "max_tokens", "extra_body", "thinking")
# What check and repair used before profiles existed, so a tier nobody profiled behaves as it did.
STEP_DEFAULTS = {"check": {"temperature": 0.0, "max_tokens": 1500},
                 "repair": {"temperature": 0.0, "max_tokens": 1000}}


def is_loopback(url: str) -> bool:
    return urlparse(url).hostname in LOOPBACK


@dataclass
class Tier:
    name: str
    kind: str                 # "local" (this PC) or "cloud" (leaves the PC)
    base_url: str
    model: str
    label: str = ""
    api_key_env: str = ""     # environment variable holding the key; empty for local servers
    temperature: float = 0.0
    max_tokens: int = 4000
    extra_body: dict = field(default_factory=dict)
    lms_key: str = ""         # LM Studio model key for `lms load`, when it differs from `model`
    steps: dict[str, dict] = field(default_factory=dict)   # [tiers.<name>.steps.<step>] overrides

    def __post_init__(self) -> None:
        for step, table in self.steps.items():
            if step not in STEPS:
                raise ValueError(f"tier {self.name!r}: unknown step {step!r}; known: {STEPS}")
            bad = set(table) - set(STEP_KEYS)
            if bad:
                raise ValueError(f"tier {self.name!r}: step {step!r} has unknown keys {sorted(bad)}; "
                                 f"allowed: {STEP_KEYS}")
            if "thinking" in table and not isinstance(table["thinking"], bool):
                raise ValueError(f"tier {self.name!r}: step {step!r} thinking must be true or false, "
                                 f"not {table['thinking']!r}")
        if self.kind not in KINDS:
            raise ValueError(f"tier {self.name!r}: kind must be one of {KINDS}, not {self.kind!r}")
        # Private prompts go to any "local" tier, so a local tier must really be on this PC:
        # a copied block or a typo with a remote URL would otherwise send them off it.
        if self.kind == "local" and not is_loopback(self.base_url):
            raise ValueError(f"tier {self.name!r}: a local tier's base_url must be on this PC "
                             f"({', '.join(LOOPBACK)}), not {self.base_url!r}")
        self.label = self.label or self.name
        self.base_url = self.base_url.rstrip("/")

    def for_step(self, step: str) -> tuple[float, int, dict]:
        """(temperature, max_tokens, extra_body) for a step: tier's own, then the defaults, then its table."""
        if step not in STEPS:
            raise ValueError(f"unknown step {step!r}; known: {STEPS}")
        merged = {"temperature": self.temperature, "max_tokens": self.max_tokens,
                  **STEP_DEFAULTS.get(step, {}), **self.steps.get(step, {})}
        extra = {**self.extra_body, **merged.get("extra_body", {})}
        if "thinking" in merged:
            extra["chat_template_kwargs"] = {**extra.get("chat_template_kwargs", {}),
                                              "enable_thinking": merged["thinking"]}
        return merged["temperature"], merged["max_tokens"], extra

    @property
    def api_key(self) -> str:
        return os.environ.get(self.api_key_env, "") if self.api_key_env else "lm-studio"

    @property
    def ready(self) -> bool:
        """False when the tier needs a key that is not set."""
        return bool(self.api_key)


@dataclass
class ResearchSettings:
    ldr_python: Path = Path("")          # LDR's own venv; empty means ~/.venvs/ldr
    context_window: int = 32768
    iterations: int = 3
    timeout_s: int = 3600
    embed_model: str = "text-embedding-nomic-embed-text-v1.5"   # served by llama-swap, for the codex index
    embed_url: str = ""                  # empty means the default tier's server
    codex_k: int = 8                     # codex chunks per search
    codex_min_sources: int = 10          # distinct codex chunks the write-up sees at least (ldr_runner.top_up)
    tavily_fallback: bool = True         # public searxng research tops up a thin search with Tavily
    web_min_sources: int = 8             # distinct web results the write-up sees at least (ldr_runner.top_up)
    web_pages: int = 6                   # searxng results per search, each with page passages; 0 = snippets only
    gaps_section: bool = False           # local writers list what the sources don't cover in a last section

    def __post_init__(self) -> None:
        if not str(self.ldr_python) or str(self.ldr_python) == ".":
            scripts = "Scripts/python.exe" if sys.platform == "win32" else "bin/python"
            self.ldr_python = Path("~/.venvs/ldr") / scripts
        self.ldr_python = Path(self.ldr_python).expanduser()


@dataclass
class SearchSettings:
    """The local search router (assistant/sources.py), from [search] in assistant.toml."""
    router: bool = True                  # False: the old order, SearXNG then Tavily then SearXNG topic engines
    kiwix_url: str = "http://127.0.0.1:8090"
    kiwix_books: list[str] = field(default_factory=list)   # ZIM names as kiwix-serve knows them; empty: no offline layer
    live: list[str] = field(default_factory=lambda: ["arxiv", "openalex", "hf_papers", "github",
                                                     "stackexchange", "hackernews"])
    searxng_bonus: bool = True           # also ask SearXNG's general engines
    cache_days: float = 7.0
    per_source: int = 2                  # hits any source not named in caps may place in a search's results
    caps: dict[str, int] = field(default_factory=dict)   # [search.caps]: per-source hit caps
    thin_explainers: int = 3             # fewer explainer hits than this, or fewer than thin_total hits, is a thin search
    thin_total: int = 5

    def __post_init__(self) -> None:
        unknown = set(self.live) - set(LIVE_SOURCES)
        if unknown:
            raise ValueError(f"[search] live: unknown sources {sorted(unknown)}; known: {LIVE_SOURCES}")


@dataclass
class ChatSettings:
    """The chat app, from [chat] in assistant.toml. Its ports stay clear of the bench's 1234 and 10001."""
    port: int = 8770                     # the page
    server_port: int = 1235              # the chat's own llama-swap
    first_model_port: int = 10101
    idle_s: int = 900                    # seconds unused before a model is unloaded
    default_model: str = "gemma-4-e4b"   # a model card id
    models_dir: Path = Path("D:/models")             # searched for model files the vault does not hold
    data_dir: Path = Path("~/.local-ai-assistant")   # chats and the server's config and log

    def __post_init__(self) -> None:
        self.models_dir = Path(self.models_dir).expanduser()
        self.data_dir = Path(self.data_dir).expanduser()


@dataclass
class Settings:
    default_tier: str = "local"
    backup_tier: str = ""                # a label only: `tiers` marks it, and you pick it with -t.
                                         # Nothing falls back to it; the proxy falls back to default_tier.
    runs_dir: Path = Path("runs")
    searxng_url: str = "http://127.0.0.1:8888"
    proxy_port: int = 8765
    codex_dir: Path = Path("~/Desktop/local-ai-codex").expanduser()
    vault_dir: Path = Path("~/model-vault").expanduser()
    model_server: str = "lmstudio"       # "llama-swap" (the project default in assistant.toml) or "lmstudio"
    tiers: dict[str, Tier] = field(default_factory=dict)
    research: ResearchSettings = field(default_factory=ResearchSettings)
    search: SearchSettings = field(default_factory=SearchSettings)
    chat: ChatSettings = field(default_factory=ChatSettings)
    seed: int | None = None              # [run] seed: sent on every local call; None sends none

    def tier(self, name: str) -> Tier:
        try:
            return self.tiers[name]
        except KeyError:
            raise KeyError(f"unknown tier {name!r}; known: {', '.join(self.tiers)}") from None


def load_settings(path: str | Path = "assistant.toml") -> Settings:
    raw = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    main = raw.get("assistant", {})
    settings = Settings(
        default_tier=main.get("default_tier", "local"),
        backup_tier=main.get("backup_tier", ""),
        runs_dir=Path(main.get("runs_dir", "runs")),
        searxng_url=main.get("searxng_url", "http://127.0.0.1:8888").rstrip("/"),
        proxy_port=int(main.get("proxy_port", 8765)),
        codex_dir=Path(main.get("codex_dir", "~/Desktop/local-ai-codex")).expanduser(),
        vault_dir=Path(main.get("vault_dir", "~/model-vault")).expanduser(),
        model_server=main.get("model_server", "lmstudio"),
    )
    if settings.model_server not in MODEL_SERVERS:
        raise ValueError(f"model_server must be one of {MODEL_SERVERS}, not {settings.model_server!r}")
    settings.research = ResearchSettings(**raw.get("research", {}))
    settings.search = SearchSettings(**raw.get("search", {}))
    settings.chat = ChatSettings(**raw.get("chat", {}))
    seed = raw.get("run", {}).get("seed")
    settings.seed = None if seed is None else int(seed)
    for name, entry in raw.get("tiers", {}).items():
        settings.tiers[name] = Tier(name=name, **entry)
    for name in (settings.default_tier, settings.backup_tier):
        if name:
            settings.tier(name)
    return settings
