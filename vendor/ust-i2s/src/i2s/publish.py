"""Finalize a complete gated package in the dedicated client specs repository."""
from __future__ import annotations

import json
import re
from importlib import resources
from pathlib import Path

from i2s import scorecard
from i2s.context import Context
from i2s.feature import Feature, Requirement, load_feature
from i2s.repository import require_specs_root


def template() -> str:
    return resources.files("i2s.templates").joinpath("spec-template.md").read_text(encoding="utf-8")


def plan_publish(feature: Feature, ctx: Context) -> dict[str, list[Requirement]]:
    """Keep implementation ownership separate from the canonical specification location."""
    by_repo: dict[str, list[Requirement]] = {}
    for requirement in feature.requirements:
        repos = {ctx.component(cid).get("repo") for cid in requirement.ids if cid.startswith("CM-")} - {None}
        if not repos:
            raise ValueError(f"{requirement.id}: no cited component has an owning application repo")
        for repo in sorted(repos):
            if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", repo):
                raise ValueError("component repo must be a repository basename, not a path")
            by_repo.setdefault(repo, []).append(requirement)
    return by_repo


def task_groups(tasks_md: str) -> list[tuple[str, str]]:
    parts = re.split(r"^##\s+(.+)$", tasks_md, flags=re.M)
    return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]


def routed_tasks(feature_dir: Path, ctx: Context, profile: dict) -> list[tuple[str, str, str]]:
    owners = plan_publish(load_feature(feature_dir), ctx)
    allowed = {f"{profile['specs_repo'].split('/')[0]}/{name}".lower() for name in owners}
    groups = task_groups((feature_dir / "tasks.md").read_text(encoding="utf-8"))
    if not groups:
        raise ValueError("tasks.md has no '## group' sections to hand off")
    routed = []
    for title, body in groups:
        targets = re.findall(r"^Repo:\s*(\S+)\s*$", body, flags=re.M)
        if len(targets) != 1 or targets[0].lower() not in allowed:
            raise ValueError(f"task group '{title}' needs one Repo: owner/application-repo "
                             "matching the component map and client namespace")
        routed.append((title, body, targets[0]))
    return routed


def publish(feature_dir: str | Path, ctx: Context, repos_root: str | Path,
            specs_root: str | Path, *, dry_run: bool = False,
            allow_demo: bool = False, profile: dict) -> list[str]:
    feature_dir, repos_root = Path(feature_dir).resolve(), Path(repos_root).resolve()
    run = scorecard.latest_passing(feature_dir, context_dir=ctx.root, profile=profile,
                                   require_build_ready=not allow_demo,
                                   app_repo=repos_root if not allow_demo else None)
    if not run:
        raise PermissionError("latest gate run is missing, stale, failed, or not build-ready")
    root = require_specs_root(specs_root, profile["specs_repo"])
    if not (feature_dir / "spec.md").is_file():
        raise FileNotFoundError("write spec.md before finalizing a specification package")
    if not allow_demo:
        missing = [name for name in ("plan.md", "tasks.md", "context.mmd")
                   if not (feature_dir / name).is_file()]
        if missing:
            raise FileNotFoundError("complete the canonical package: " + ", ".join(missing))
        routed_tasks(feature_dir, ctx, profile)
    feature = load_feature(feature_dir)
    implementation = plan_publish(feature, ctx)
    for repo in implementation:
        checkout = repos_root / repo
        if not checkout.is_dir() or not checkout.resolve().is_relative_to(repos_root):
            raise FileNotFoundError(f"application checkout {repo} is missing or escapes --repos-root")
        if checkout.resolve() == root:
            raise ValueError("the specs repository must not be assigned application component ownership")
    dest = root / "specs" / feature.slug
    if not dest.resolve().is_relative_to(root):
        raise ValueError("canonical feature path escapes the specs repository")
    files = {name: (feature_dir / name).read_bytes() for name in scorecard.ARTIFACTS
             if (feature_dir / name).is_file()}
    if dest.exists() and any(p.is_symlink() or p.name not in {*files, scorecard.NAME}
                             for p in dest.iterdir()):
        raise FileExistsError("canonical folder contains unmanaged files; reconcile them before publication")
    card = scorecard.load(feature_dir)
    card["publication"] = {
        "repository": profile["specs_repo"], "canonical_repo": profile["specs_repo"],
        "canonical_path": f"specs/{feature.slug}", "canonical_revision": run["fingerprint"],
        "package_fingerprint": run["fingerprint"], "demo": not run["ready_for_build"],
        "implementation_repos": {repo: [req.id for req in reqs] for repo, reqs in implementation.items()},
    }
    files[scorecard.NAME] = (json.dumps(card, indent=2) + "\n").encode("utf-8")
    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            (dest / name).write_bytes(data)
    return [f"{profile['specs_repo']}/specs/{feature.slug}/{name}" for name in files]


__all__ = ["publish", "template", "plan_publish", "task_groups", "routed_tasks"]
