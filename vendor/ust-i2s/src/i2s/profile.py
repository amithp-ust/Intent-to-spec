"""Client profile loading and the `doctor` model-policy checks."""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from i2s.context import check_context

DEFAULT_PROFILE = "i2s.profile.yaml"

# Files an installed adapter must have, relative to the repo root.
ADAPTER_FILES = {
    "copilot": [".github/agents/intent-to-spec.agent.md",
                ".github/skills/i2s-discovery/SKILL.md",
                ".github/skills/i2s-interview/SKILL.md",
                ".github/skills/i2s-context/SKILL.md",
                ".github/skills/i2s-clarity-review/SKILL.md",
                ".github/skills/i2s-spec-writing/SKILL.md"],
}
SUPPORTED_HANDOFF = {"copilot-coding-agent"}


@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""


def find_profile(explicit: str | None, context_dir: str | Path | None = None) -> Path:
    """--profile, else $I2S_PROFILE, else ./i2s.profile.yaml, else the context repo's profile."""
    if explicit:
        if not Path(explicit).is_file():
            raise FileNotFoundError(f"configured client profile not found: {explicit}")
        return Path(explicit)
    candidates = [os.environ.get("I2S_PROFILE"), DEFAULT_PROFILE]
    if context_dir:
        c = Path(context_dir)
        candidates += [c / DEFAULT_PROFILE, c / "context" / DEFAULT_PROFILE]
    for cand in candidates:
        if cand and Path(cand).is_file():
            return Path(cand)
    raise FileNotFoundError("no i2s.profile.yaml found (use --profile, $I2S_PROFILE, or put one in the context repo)")


def load_profile(path: str | Path = DEFAULT_PROFILE) -> dict:
    data =yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    schema = json.loads(resources.files("i2s.schemas").joinpath("profile.schema.json")
                        .read_text(encoding="utf-8"))
    errs = [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in Draft202012Validator(schema).iter_errors(data)]
    if errs:
        raise ValueError(f"invalid profile {path}: " + "; ".join(errs))
    return data


def doctor(profile: dict, root: str | Path = ".", scope: str = "full",
           context_dir: str | Path | None = None) -> list[Check]:
    """scope='gate': model policy only. 'session': plus context repo validity (org-level agent).
    'full': plus the adapter files in this repository."""
    root = Path(root)
    j, pol = profile["judge"], profile["model_policy"]
    out: list[Check] = []

    approved = {(a["provider"], a["model"]) for a in pol["approved_judges"]}
    ok = (j["provider"], j["model"]) in approved
    out.append(Check("judge-approved", ok, f"{j['provider']}/{j['model']}"
                     + ("" if ok else " is not on the client's approved list")))

    if j["provider"] == "copilot":
        ok = j.get("allow_unpinned_model") is True and j["version"] == "service-managed"
        out.append(Check("judge-version-exception", ok,
                         "Copilot backend revision is service-managed; explicit exception required"))
        cli_version = j.get("cli_version", "")
        out.append(Check("judge-cli-version-pinned", bool(re.fullmatch(r"\d+\.\d+\.\d+", cli_version)),
                         cli_version or "missing"))
    else:
        ok = j["version"].strip().lower() not in ("", "latest", "service-managed")
        out.append(Check("judge-version-pinned", ok, j["version"] or "missing"))
    out.append(Check("judge-model-explicit", bool(j["model"].strip())
                     and j["model"].strip().lower() not in ("auto", "latest"),
                     j["model"] or "missing"))

    if j["provider"] == "mock":
        ok = bool(j.get("allow_mock"))
        out.append(Check("judge-mock-permitted", ok,
                         "mock judge is for offline tests only; set judge.allow_mock to use it"
                         if not ok else "allowed (offline test profile)"))
    else:
        cred = j.get("credentials")
        out.append(Check("judge-credentials-client-issued", cred == "client-issued",
                         f"credentials: {cred or 'unspecified'}"))

    for surface in profile["surfaces"]:
        model = profile.get("session_models", {}).get(surface)
        ok = model in pol["approved_session_models"]
        out.append(Check(f"session-model-{surface}", ok,
                         f"{model or 'not set'}" + ("" if ok else " is not in approved_session_models")))
        registered = surface in profile.get("tool_register", [])
        out.append(Check(f"provider-terms-{surface}", registered,
                         "recorded" if registered else "no entry in tool_register"))
        if surface == "copilot":
            on = bool(profile.get("copilot", {}).get("cli_policy_enabled"))
            out.append(Check("copilot-cli-policy", on, "enabled" if on else "disabled or not confirmed"))

    ok = profile["handoff"] in SUPPORTED_HANDOFF
    out.append(Check("handoff-supported", ok, f"{profile['handoff']}"
                     + ("" if ok else " has no adapter in this build")))

    if scope in ("session", "full"):
        cdir = Path(context_dir) if context_dir else root
        problems = check_context(cdir)
        out.append(Check("context-repo-valid", not problems,
                         "valid" if not problems else f"{len(problems)} problem(s), first: {problems[0]}"))
    if scope == "full":
        from i2s.repository import require_specs_root

        try:
            require_specs_root(root, profile["specs_repo"])
        except ValueError as exc:
            out.append(Check("canonical-specs-workspace", False, str(exc)))
        else:
            out.append(Check("canonical-specs-workspace", True, profile["specs_repo"]))
        for surface in profile["surfaces"]:
            if surface not in ADAPTER_FILES:
                out.append(Check(f"adapter-installed-{surface}", False, "no adapter in this build"))
                continue
            missing = [f for f in ADAPTER_FILES[surface] if not (root / f).exists()]
            out.append(Check(f"adapter-installed-{surface}", not missing,
                             "all files present" if not missing else "missing: " + ", ".join(missing)))
    return out


def all_ok(checks: list[Check]) -> bool:
    return all(c.ok for c in checks)
