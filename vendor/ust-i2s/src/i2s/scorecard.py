"""scorecard.json: one entry per gate run, failed runs included, never rewritten."""
from __future__ import annotations

import json
import hashlib
from pathlib import Path

NAME = "scorecard.json"
ARTIFACTS = ("interview.md", "research.md", "spec.md", "context.mmd", "plan.md",
             "tasks.md", "session.json")


def digest(data: object) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"),
                                    default=str).encode("utf-8")).hexdigest()


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_text(encoding="utf-8").replace("\r\n", "\n")
                          .encode("utf-8")).hexdigest()


def fingerprint(feature_dir: str | Path) -> str:
    root = Path(feature_dir)
    return digest({n: file_digest(root / n) for n in ARTIFACTS if (root / n).is_file()})


def context_fingerprint(context_dir: str | Path) -> str:
    root = Path(context_dir)
    root = root / "context" if (root / "context").is_dir() else root
    files = [root / n for n in ("glossary.yaml", "component-map.yaml", "scope.yaml")]
    files += sorted((root / "standards").glob("*.md"))
    return digest({p.relative_to(root).as_posix(): file_digest(p) for p in files if p.is_file()})


def load(feature_dir: str | Path) -> dict:
    p = Path(feature_dir) / NAME
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"feature": Path(feature_dir).name, "runs": []}


def append(feature_dir: str | Path, run: dict) -> dict:
    card = load(feature_dir)
    card.pop("publication", None)
    run = {"run": len(card["runs"]) + 1, **run}
    card["runs"].append(run)
    (Path(feature_dir) / NAME).write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
    return run


def latest_passing(feature_dir: str | Path, *, context_dir: str | Path | None = None,
                   profile: dict | None = None, require_build_ready: bool = False,
                   app_repo: str | Path | None = None) -> dict | None:
    """Legacy, failed, stale, or changed published packages are never current approvals."""
    card = load(feature_dir)
    runs = card["runs"]
    if not runs or not runs[-1].get("passed"):
        return None
    run = runs[-1]
    from i2s.gate.engine import load_rubric
    from i2s.gate.judge import CopilotJudge, PROVIDERS

    if run.get("test_fixture") or run.get("readiness_simulated"):
        return None
    if run.get("judge", {}).get("provider") not in PROVIDERS:
        return None

    if (run.get("judge", {}).get("provider") == "copilot"
            and run["judge"].get("protocol") != CopilotJudge.PROTOCOL):
        return None
    if run.get("rubric_fingerprint") != digest(load_rubric()):
        return None
    publication = card.get("publication")
    expected = run.get("fingerprint")
    if publication:
        if publication.get("repository") != publication.get("canonical_repo"):
            return None
        if profile is not None and publication.get("canonical_repo") != profile.get("specs_repo"):
            return None
        if publication.get("canonical_revision") != expected:
            return None
        expected = publication.get("package_fingerprint")
    if not expected or fingerprint(feature_dir) != expected:
        return None
    if context_dir is not None and run.get("context_fingerprint") != context_fingerprint(context_dir):
        return None
    if profile is not None and run.get("profile_fingerprint") != digest(profile):
        return None
    if app_repo is not None:
        if context_dir is None:
            raise ValueError("--app-repo approval verification also requires --context")
        from i2s.context import load_context
        from i2s.feature import load_feature
        from i2s.gate.engine import code_evidence

        current = code_evidence(load_feature(feature_dir), load_context(context_dir), Path(app_repo))
        if run.get("application_fingerprint") != digest(current):
            return None
    if require_build_ready and not run.get("ready_for_build"):
        return None
    return run
