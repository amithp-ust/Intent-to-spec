"""Project scaffolding: feature folders, profile-driven bootstrap, context repo init, constitution."""
from __future__ import annotations

import re
import json
from datetime import datetime, timezone
from importlib import resources
from pathlib import Path

from i2s import vendoring
from i2s.adapters import copilot
from i2s.context import STD_RE
from i2s.repository import require_specs_root

ADAPTERS = {"copilot": copilot.install}

INTERVIEW_SKELETON = """# Interview: {slug}

## Intent

> (paste the owner's words here, unedited)

## Decisions

```yaml
decisions: []
```

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|

## Regulatory scope

Regions in scope:
Cited:

## Draft requirements
"""

RESEARCH_SKELETON = """# Research: {slug}

Findings from public sources. Nothing here is a requirement until the owner confirms it
through a settled decision (`confirmed_by`).

```yaml
research: []
```
"""


def new_feature(specs_dir: str | Path, slug: str, intent: str | None = None) -> Path:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("slug must be lowercase words joined by hyphens")
    if intent is not None and not intent.strip():
        raise ValueError("intent must not be empty")
    specs = Path(specs_dir)
    specs.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in specs.iterdir() if (m := re.match(r"(\d{3})-", p.name))]
    folder = specs / f"{max(nums, default=0) + 1:03d}-{slug}"
    folder.mkdir()
    interview = INTERVIEW_SKELETON.format(slug=slug)
    if intent is not None:
        interview = interview.replace("> (paste the owner's words here, unedited)",
                                      "\n".join("> " + line for line in intent.splitlines()))
        (folder / "session.json").write_text(json.dumps({
            "intent_recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        }, indent=2) + "\n", encoding="utf-8")
    (folder / "interview.md").write_text(interview, encoding="utf-8")
    (folder / "research.md").write_text(RESEARCH_SKELETON.format(slug=slug), encoding="utf-8")
    return folder


def _copy_tree(pkg: str, sub: str, dest: Path) -> list[str]:
    src = resources.files(pkg).joinpath(sub)
    written = []

    def walk(node, rel: Path):
        for child in node.iterdir():
            if child.name in ("__init__.py", "__pycache__"):
                continue
            target = rel / child.name
            if child.is_dir():
                walk(child, target)
            else:
                out = dest / target
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(child.read_bytes())
                written.append(target.as_posix())

    walk(src, Path())
    return written


def render_workflow(text: str, *, accelerator_ref: str | None = None, vendored: str | None = None) -> str:
    """Token mode checks out the pinned private accelerator; vendored mode installs the committed copy."""
    if vendored:
        text = re.sub(r"[ ]*# i2s:token-checkout:start\n.*?[ ]*# i2s:token-checkout:end\n", "", text,
                      flags=re.S)
        tool = "./" + vendored
    else:
        text = re.sub(r"[ ]*# i2s:token-checkout:(?:start|end)\n", "", text)
        tool = "./.i2s-tool"
    return text.replace("__I2S_TOOL_DIR__", tool).replace("__I2S_REF__", accelerator_ref or "")


def bootstrap(profile: dict, root: str | Path, accelerator_ref: str | None = None, *,
              vendored: str | None = None) -> list[str]:
    """Install only the adapters the profile names, plus the CI gate workflow."""
    root = Path(root)
    if (accelerator_ref is None) == (vendored is None):
        raise ValueError("give exactly one of --accelerator-ref (private checkout) or --vendored (committed copy)")
    if vendored is not None:
        vendored = vendoring.safe_relative(vendored)
        vendoring.verify(root / vendored)
    elif not re.fullmatch(r"[0-9a-f]{40}", accelerator_ref):
        raise ValueError("--accelerator-ref must be a full lowercase 40-character commit SHA")
    unsupported = set(profile["surfaces"]) - ADAPTERS.keys()
    if unsupported:
        raise NotImplementedError(f"no adapters for: {', '.join(sorted(unsupported))}")
    require_specs_root(root, profile["specs_repo"])
    written: list[str] = []
    for surface in profile["surfaces"]:
        if surface not in ADAPTERS:
            raise NotImplementedError(f"no adapter for surface '{surface}' in this build")
        written += ADAPTERS[surface](root)
    for name in ("i2s-gate.yml", "i2s-metrics.yml", "copilot-setup-steps.yml"):
        out = root / ".github" / "workflows" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        text = resources.files("i2s.templates").joinpath("workflows", name).read_text(encoding="utf-8")
        out.write_text(render_workflow(text, accelerator_ref=accelerator_ref, vendored=vendored),
                       encoding="utf-8", newline="\n")
        written.append(f".github/workflows/{name}")
    return written


def init_context(dest: str | Path) -> list[str]:
    dest = Path(dest)
    if dest.exists() and any(dest.iterdir()):
        raise FileExistsError(f"{dest} is not empty")
    files = _copy_tree("i2s.templates", "context", dest)
    wf = dest / ".github" / "workflows"
    wf.mkdir(parents=True, exist_ok=True)
    (dest / "validate.yml").replace(wf / "validate.yml")
    return [f.replace("validate.yml", ".github/workflows/validate.yml") for f in files]


def constitution(context_dir: str | Path) -> str:
    """Generate a constitution from numbered standards so plans are checked against client rules."""
    base = Path(context_dir)
    base = base / "context" if (base / "context").is_dir() else base
    lines = ["# Project constitution", "",
             "Generated from `context/standards/`. Plans must comply with every rule below.", ""]
    for f in sorted((base / "standards").glob("*.md")):
        rules = [l.strip() for l in f.read_text(encoding="utf-8").splitlines() if STD_RE.search(l)]
        if rules:
            lines += [f"## {f.stem.replace('-', ' ').title()}", "", *rules, ""]
    return "\n".join(lines)
