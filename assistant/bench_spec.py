"""The research bench spec (evals/bench_v1.toml): what is frozen, and how to check it.

The spec pins the questions, the referee model (by GGUF hash), the candidates, the fit limits and
the pass line, so a score can be traced to one bench version. A frozen spec must carry the
referee's sha256 and its prompt hash, otherwise "frozen" would not mean the same referee next time.

Hashes are compared in lower case without surrounding spaces: PowerShell's Get-FileHash prints
upper case. The pin hashes the file the shell's environment variable names; check_served_model
also asks llama-swap which file it actually serves (GET <root>/upstream/<model>/props).
"""
from __future__ import annotations

import hashlib
import json
import os
import tomllib
from collections.abc import Mapping
from dataclasses import MISSING, dataclass, fields
from pathlib import Path, PureWindowsPath

import httpx

from .config import Tier
from .detail_check import DETAIL_CHECK_VERSION
from .manifest import sha256_file, unfilled_macros
from .matcher import MATCHER_VERSIONS
from .remarks import REMARK_RULE_VERSION
from .scoring import REMARK_RULE_V2, SCORING_VERSIONS, SPLITTER_VERSION

REFEREE_CAVEAT = "A referee pass means the referee accepted the report, not that every sentence is true."
SPLITS = ("dev", "test")


class BenchSpecError(ValueError):
    pass


@dataclass
class RefereePin:
    tier: str
    gguf_env: str
    sha256: str
    prompt_version: int
    min_supported_recall: float
    min_not_supported_recall: float
    prompt_hash: str = ""              # referee.PROMPT_HASH; may stay empty while frozen = false
    max_referee_failed: float = 0.02   # share of a card's statements the referee could not judge
    kind: str = "chat"                 # "chat": a chat model gives a verdict and a quote; "checker": a grounding
    checker_format: str = ""           # checker's P(supported) >= threshold, plus the detail check
    threshold: float = 0.5             # (formats: referee.CHECKER_FORMATS)
    checker_context: str = ""          # checker only: how the question goes with the claim (CHECKER_CONTEXTS)
    measured_supported_recall: float = 0.0      # the referee's measured error rates, printed on every scorecard
    measured_not_supported_recall: float = 0.0
    measured_on: str = ""              # where and how the rates were measured; empty means not measured


@dataclass
class CandidateRef:
    tier: str
    gguf_env: str


@dataclass
class FitLimits:
    min_free_ram_mb: int
    max_report_minutes: float
    max_error_share: float
    context: int


@dataclass
class PassLine:
    min_facts_right: float
    max_errors_through: float


@dataclass
class Pins:
    """[pins]: what a run must match, on top of the referee pin. A frozen spec from version 2 needs it."""
    llama_cpp_build: str
    seed: int
    question_files: dict[str, str]   # path (from the repo root) -> question_file_hash
    commands: dict[str, str]         # model -> llama-swap command, as the manifest's commands_resolved
    detail_check: int
    remark_rule: int
    splitter: int


@dataclass
class BenchSpec:
    version: int
    frozen: bool
    frozen_on: str
    questions: dict[str, list[str]]  # split -> question file paths
    referee: RefereePin
    candidates: dict[str, CandidateRef]
    fit: FitLimits
    pass_line: PassLine
    runs: int
    search: str
    tavily_fallback: bool
    matcher_version: int = 1   # assistant/matcher.py; bench v1 stays on 1
    scoring: int = 1           # assistant/scoring.py, the referee's sentence rules; bench v1 stays on 1
    gaps_section: bool = False   # [research] gaps_section for the run; bench v1 stays off
    pins: Pins | None = None


def _section(data: Mapping, name: str) -> Mapping:
    value = data.get(name)
    if not isinstance(value, Mapping):
        raise BenchSpecError(f"bench spec: missing section [{name}]")
    return value


def _build(cls, table: Mapping, where: str):
    """Make a dataclass from a table; every field without a default is required, unknown keys are ignored."""
    values = {}
    for field in fields(cls):
        if field.name in table:
            values[field.name] = table[field.name]
        elif field.default is MISSING:
            raise BenchSpecError(f"bench spec: missing key {field.name!r} in {where}")
    return cls(**values)


REFEREE_KINDS = ("chat", "checker")
CHECKER_FORMATS = ("minicheck", "granite-guardian")
# "": the claim alone (v1); "claim_prefix": the question as a lead-in to the claim; "doc_prefix": the
# question at the top of the document. What each sends: referee.CHECKER_REQUESTS[format]["contexts"].
CHECKER_CONTEXTS = ("", "claim_prefix", "doc_prefix")


def check_referee_kind(pin: RefereePin) -> None:
    """BenchSpecError unless kind, checker_format, checker_context and threshold fit together."""
    if pin.kind not in REFEREE_KINDS:
        raise BenchSpecError(f"bench spec: [referee] kind must be one of {REFEREE_KINDS}, not {pin.kind!r}")
    if pin.kind == "checker" and pin.checker_format not in CHECKER_FORMATS:
        raise BenchSpecError(f"bench spec: [referee] kind = \"checker\" needs checker_format, one of {CHECKER_FORMATS}")
    if pin.kind == "chat" and pin.checker_format:
        raise BenchSpecError("bench spec: [referee] checker_format is only for kind = \"checker\"")
    if pin.checker_context not in CHECKER_CONTEXTS:
        raise BenchSpecError(f"bench spec: [referee] checker_context must be one of {CHECKER_CONTEXTS}, "
                             f"not {pin.checker_context!r}")
    if pin.kind == "chat" and pin.checker_context:
        raise BenchSpecError("bench spec: [referee] checker_context is only for kind = \"checker\"")
    if isinstance(pin.threshold, bool) or not isinstance(pin.threshold, (int, float)) or not 0 < pin.threshold < 1:
        raise BenchSpecError(f"bench spec: [referee] threshold must be a number between 0 and 1, not {pin.threshold!r}")


def normal_hash(value) -> str:
    """A hex digest as compared everywhere: no surrounding spaces, lower case."""
    return str(value or "").strip().lower()


def _load_pins(table: Mapping) -> Pins:
    pins = _build(Pins, table, "[pins]")
    for field in fields(Pins):
        value = getattr(pins, field.name)
        if field.name in ("question_files", "commands"):
            good = (isinstance(value, Mapping) and bool(value)
                    and all(isinstance(v, str) and v.strip() for v in value.values()))
            what = "a table of strings, not empty"
        elif field.name == "llama_cpp_build":
            good, what = isinstance(value, str) and bool(value.strip()), "a string, not empty"
        else:
            good, what = type(value) is int, "a whole number"
        if not good:
            raise BenchSpecError(f"bench spec: [pins] {field.name} must be {what}, not {value!r}")
    return pins


def pin_problems(spec: BenchSpec, *, server: Mapping, seed: int, question_hashes: Mapping,
                 tier_models: Mapping | None = None) -> list[str]:
    """One sentence for each thing a run differs in from spec.pins (none without [pins]). server: the
    manifest's "server" block; question_hashes: path -> hash, from pinned_question_hashes;
    tier_models: tier -> model of the run's config; when given, the models of every candidate tier and
    of the referee tier must have a pinned command."""
    pins = spec.pins
    if pins is None:
        return []
    problems = []
    build = server.get("llama_cpp_build") or ""
    if not build:
        problems.append(f"llama.cpp build: pinned {pins.llama_cpp_build}, but the server's build could not be read")
    elif build != pins.llama_cpp_build:
        problems.append(f"llama.cpp build: pinned {pins.llama_cpp_build}, found {build}")
    if seed != pins.seed:
        problems.append(f"seed: pinned {pins.seed}, found {'no seed set' if seed is None else seed}")
    pinned_files = {name.replace("\\", "/"): sha for name, sha in pins.question_files.items()}
    for name, sha in question_hashes.items():
        pinned = pinned_files.get(name.replace("\\", "/"))
        if pinned is None:
            problems.append(f"question file {name} is not pinned (found sha256 {sha})")
        elif normal_hash(pinned) != normal_hash(sha):
            problems.append(f"question file {name}: pinned sha256 {normal_hash(pinned)}, found {normal_hash(sha)}")
    commands = server.get("commands_resolved") or {}
    for model, command in pins.commands.items():
        pinned, found = " ".join(command.split()), commands.get(model)
        unfilled = unfilled_macros(found or "")
        if found is None:
            problems.append(f"llama-swap command of {model}: pinned '{pinned}', found none")
        elif unfilled:
            start = (" (start llama-swap with scripts/start_llama_swap.ps1)"
                     if any(name.startswith("${env.") for name in unfilled) else "")
            problems.append(f"llama-swap command of {model} still holds {', '.join(unfilled)}, so what runs is "
                            f"unknown{start}: pinned '{pinned}', found '{found}'")
        elif found != pinned:
            problems.append(f"llama-swap command of {model}: pinned '{pinned}', found '{found}'")
    if tier_models is not None:
        tiers = dict.fromkeys([*(c.tier for c in spec.candidates.values()), spec.referee.tier])
        problems += [f"llama-swap command: no model known for tier {tier}" for tier in tiers
                     if not tier_models.get(tier)]
        models = dict.fromkeys(tier_models[tier] for tier in tiers if tier_models.get(tier))
        problems += [f"llama-swap command of {model} is not pinned (found '{commands.get(model, 'none')}')"
                     for model in models if model not in pins.commands]
    v2 = spec.scoring == 2
    from .referee import DETAIL_CHECK_V2   # referee imports this module
    for name, found in (("detail_check", DETAIL_CHECK_V2 if v2 else DETAIL_CHECK_VERSION),
                        ("remark_rule", REMARK_RULE_V2 if v2 else REMARK_RULE_VERSION),
                        ("splitter", SPLITTER_VERSION if v2 else 1)):
        if found != getattr(pins, name):
            problems.append(f"{name} version: pinned {getattr(pins, name)}, found {found}")
    return problems


def question_file_hash(path: str | Path) -> str:
    """The hash [pins] question_files holds: sha256 with CRLF read as LF, so a Windows and a Linux
    checkout of one question file match. Manifests keep the raw sha256_file."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def pinned_question_hashes(spec: BenchSpec, root: Path, run_files=()) -> dict[str, str]:
    """path from the repo root -> question_file_hash now ("missing" when gone) of each question file
    that both spec.pins and the spec list, whether or not a run reads it, and of each of run_files
    (the names a run recorded)."""
    root = Path(root)
    pinned = {name.replace("\\", "/") for name in spec.pins.question_files} if spec.pins else set()
    names = []
    for listed in (path for paths in spec.questions.values() for path in paths):
        path = root / listed
        name = (path.relative_to(root) if path.is_relative_to(root) else path).as_posix()
        if name in pinned:
            names.append(name)
    hashes = {}
    for name in [*names, *run_files]:
        path = root / name
        hashes[name] = question_file_hash(path) if path.is_file() else "missing"
    return hashes


def load_bench(path: str | Path) -> BenchSpec:
    with Path(path).open("rb") as handle:
        data = tomllib.load(handle)
    questions = _section(data, "questions")
    for split in questions:
        if split not in SPLITS:
            raise BenchSpecError(f"bench spec: unknown split {split!r} in [questions] (only {', '.join(SPLITS)})")
    candidates = _section(data, "candidates")
    top = {}
    for key in ("version", "frozen", "frozen_on", "runs", "search", "tavily_fallback"):
        if key not in data:
            raise BenchSpecError(f"bench spec: missing key {key!r}")
        top[key] = data[key]
    if "matcher_version" in data:
        version = data["matcher_version"]
        if type(version) is not int or version not in MATCHER_VERSIONS:
            raise BenchSpecError(f"bench spec: matcher_version must be one of {MATCHER_VERSIONS}, not {version!r}")
        top["matcher_version"] = version
    if "scoring" in data:
        scoring = data["scoring"]
        if type(scoring) is not int or scoring not in SCORING_VERSIONS:
            raise BenchSpecError(f"bench spec: scoring must be one of {SCORING_VERSIONS}, not {scoring!r}")
        top["scoring"] = scoring
    if "gaps_section" in data:
        if type(data["gaps_section"]) is not bool:
            raise BenchSpecError(f"bench spec: gaps_section must be true or false, not {data['gaps_section']!r}")
        top["gaps_section"] = data["gaps_section"]
    if "pins" in data:
        top["pins"] = _load_pins(_section(data, "pins"))
    spec = BenchSpec(
        questions={split: list(paths) for split, paths in questions.items()},
        referee=_build(RefereePin, _section(data, "referee"), "[referee]"),
        candidates={name: _build(CandidateRef, table, f"[candidates.{name}]")
                    for name, table in candidates.items()},
        fit=_build(FitLimits, _section(data, "fit"), "[fit]"),
        pass_line=_build(PassLine, _section(data, "pass_line"), "[pass_line]"),
        **top,
    )
    check_referee_kind(spec.referee)
    for key in ("measured_supported_recall", "measured_not_supported_recall"):
        rate = getattr(spec.referee, key)
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not 0 <= rate <= 1:
            raise BenchSpecError(f"bench spec: [referee] {key} must be a number between 0 and 1, not {rate!r}")
    if not isinstance(spec.referee.measured_on, str):
        raise BenchSpecError(f"bench spec: [referee] measured_on must be a string, not {spec.referee.measured_on!r}")
    if spec.referee.measured_on.strip() and not (spec.referee.measured_supported_recall > 0
                                                 and spec.referee.measured_not_supported_recall > 0):
        raise BenchSpecError("bench spec: [referee] measured_on is set but a measured rate is 0; "
                             "give both measured_supported_recall and measured_not_supported_recall")
    spec.referee.sha256 = normal_hash(spec.referee.sha256)
    spec.referee.prompt_hash = normal_hash(spec.referee.prompt_hash)
    if spec.frozen and not spec.referee.sha256:
        raise BenchSpecError("bench spec: frozen = true needs the referee's sha256 in [referee]")
    if spec.frozen and not spec.referee.prompt_hash:
        raise BenchSpecError("bench spec: frozen = true needs the referee's prompt_hash in [referee] "
                             "(assistant.referee.prompt_hash_for(scoring))")
    if spec.frozen and not str(spec.referee.measured_on).strip():
        raise BenchSpecError("bench spec: frozen = true needs the referee's measured error rates in [referee]")
    if spec.frozen and spec.version >= 2 and spec.pins is None:
        raise BenchSpecError("bench spec: frozen = true needs a [pins] section from version 2 on")
    return spec


def check_referee_pin(spec: BenchSpec, env: Mapping[str, str], hasher=sha256_file) -> None:
    """Fail unless the referee GGUF is the pinned one (or, with no pin yet, at least exists)."""
    var = spec.referee.gguf_env
    value = env.get(var, "")
    if not value:
        raise BenchSpecError(f"referee GGUF: environment variable {var} is not set")
    gguf = Path(value)
    if not gguf.is_file():
        raise BenchSpecError(f"referee GGUF: file from {var} does not exist: {gguf}")
    pinned = normal_hash(spec.referee.sha256)
    if pinned and normal_hash(hasher(gguf)) != pinned:
        raise BenchSpecError(f"referee GGUF: hash of {gguf} differs from the pinned sha256")


def served_model_path(base_url: str, model: str, get=httpx.get) -> str:
    """The model file llama-swap serves for `model`: model_path from llama-server's /props, reached
    through llama-swap at <root>/upstream/<model>/props (root is base_url without /v1). The request
    starts the model if it isn't running. BenchSpecError when it can't be read."""
    url = f"{base_url.removesuffix('/').removesuffix('/v1')}/upstream/{model}/props"
    try:
        response = get(url, timeout=300)   # llama-swap's healthCheckTimeout: a cold load can take minutes
        if response.status_code != 200:
            raise BenchSpecError(f"could not read the served model file from {url}: HTTP {response.status_code}")
        data = response.json()
    except BenchSpecError:
        raise
    except Exception as exc:   # noqa: BLE001 - unreachable, timed out, or not JSON: all "can't tell"
        raise BenchSpecError(f"could not read the served model file from {url}: {type(exc).__name__}: {exc}") from None
    path = data.get("model_path") if isinstance(data, dict) else None
    if not path:
        raise BenchSpecError(f"could not read the served model file from {url}: no model_path in the reply")
    return str(path)


def same_model_file(served: str, expected: str) -> bool:
    """Whether llama-swap's model_path is the file `expected` names: the same file after resolving
    links and case (Windows), or else, both being files here, the same name (any case) and size.
    A served path that is no file on this PC is never the same."""
    try:
        if not (Path(served).is_file() and Path(expected).is_file()):
            return False
        norm = lambda p: os.path.normcase(os.path.realpath(p))
        if norm(served) == norm(expected) or os.path.samefile(served, expected):
            return True
        return (PureWindowsPath(served).name.lower() == PureWindowsPath(expected).name.lower()
                and os.path.getsize(served) == os.path.getsize(expected))
    except OSError:
        return False


def check_served_model(tier: Tier, expected: str, what: str, *, strict: bool, fetch=None) -> str | None:
    """Check that llama-swap serves `expected` for the tier. strict (the referee, and the candidate
    on the test split): raise BenchSpecError when the file differs or can't be read, with no way
    around it. Otherwise return a warning to print (None when it matches). fetch(base_url, model)
    returns the served path (default served_model_path)."""
    fetch = fetch or served_model_path
    try:
        served = fetch(tier.base_url, tier.model)
    except BenchSpecError as exc:
        if strict:
            raise BenchSpecError(f"{what}: {exc}; the bench checks the file llama-swap serves, so it needs "
                                 "llama-swap running (model_server = \"llama-swap\")") from None
        return f"Warning: {what}: {exc}; the served file is not checked"
    if same_model_file(served, expected):
        return None
    message = f"{what}: llama-swap serves {served}, not {expected or '(no file named)'}"
    if strict:
        raise BenchSpecError(message + "; restart llama-swap with the right file")
    return f"Warning: {message}"


def question_file_problems(bench: Mapping, root: Path) -> list[str]:
    """Each question file the eval ran with (manifest bench.question_files, path -> sha256) that is
    gone or changed since. Relative paths are taken from the repo root."""
    recorded = bench.get("question_files")
    if not isinstance(recorded, Mapping) or not recorded:
        return ["no question_files in its manifest's bench block, so its questions can't be checked"]
    problems = []
    for name, sha in recorded.items():
        path = Path(name) if Path(name).is_absolute() else Path(root) / name
        if not path.is_file():
            problems.append(f"question file {name} is gone")
        elif normal_hash(sha256_file(path)) != normal_hash(sha):
            problems.append(f"question file {name} changed after the run (sha256 differs from the manifest)")
    return problems


def tier_settings_hash(tier: Tier) -> str:
    settings = {"model": tier.model, "temperature": tier.temperature,
                "max_tokens": tier.max_tokens, "extra_body": tier.extra_body}
    if tier.steps:   # only when profiled, so tiers without steps keep their old hash
        settings["steps"] = tier.steps
    return hashlib.sha256(json.dumps(settings, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def candidate_key(gguf_sha256: str, git_commit: str, tier: Tier) -> str:
    """GGUF + pipeline commit + tier settings: the identity the test-split retest cap counts."""
    return f"{gguf_sha256[:12]}-{git_commit[:9]}-{tier_settings_hash(tier)}"
