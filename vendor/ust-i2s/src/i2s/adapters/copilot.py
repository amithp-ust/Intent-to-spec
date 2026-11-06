"""Copilot adapter: renders the method into .github files and hands tasks to the coding agent.

Writes only under .github/agents and .github/skills. Details that depend on current GitHub
behaviour (frontmatter fields, tool identifiers, how `gh` assigns the coding agent) are
unverified until the week 1 spike; see README "Unverified".
"""
from __future__ import annotations

import re
import shutil
import subprocess
from urllib.parse import quote
from importlib import resources
from pathlib import Path

from i2s import scorecard
from i2s.context import Context, load_context
from i2s.feature import Feature, Requirement, _section, load_feature
from i2s.publish import plan_publish, routed_tasks, task_groups
from i2s.repository import require_specs_root, valid_name

SKILLS = ["i2s-discovery", "i2s-interview", "i2s-context", "i2s-clarity-review", "i2s-spec-writing"]


def _method(name: str) -> str:
    text = resources.files("i2s.method").joinpath(f"{name}.md").read_text(encoding="utf-8")
    return text.replace("\r\n", "\n")


def render() -> dict[str, str]:
    """Map of repo-relative path to file content."""
    files = {".github/agents/intent-to-spec.agent.md": _method("agent")}
    for s in SKILLS:
        files[f".github/skills/{s}/SKILL.md"] = _method(s)
    return files


def _split(text: str) -> tuple[str, str]:
    _, fm, body = text.split("---\n", 2)
    return fm, body.strip()


def render_org() -> dict[str, str]:
    """One self-contained agent file (skills inlined), for org-level or single-repo use.

    Paths are relative to a `.github-private` checkout (org-wide) or to `.github/` in one repository.
    """
    fm, body = _split(_method("agent"))
    parts = [f"---\n{fm}---\n{body}\n\n# Skills\n\nFollow these skills at the steps that name them."]
    for s in SKILLS:
        sfm, sbody = _split(_method(s))
        name = next(l.split(":", 1)[1].strip() for l in sfm.splitlines() if l.startswith("name:"))
        parts.append(f"\n## Skill: {name}\n\n{sbody}")
    return {"agents/intent-to-spec.agent.md": "\n".join(parts) + "\n"}


def install_org(dest: str | Path) -> list[str]:
    dest = Path(dest)
    out = []
    for rel, content in render_org().items():
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8", newline="\n")
        out.append(rel)
    return out


def drift_org(dest: str | Path) -> list[str]:
    dest = Path(dest)
    return [rel for rel, c in render_org().items()
            if not (dest / rel).exists()
            or (dest / rel).read_text(encoding="utf-8").replace("\r\n", "\n") != c]


def install(root: str | Path) -> list[str]:
    root = Path(root)
    written = []
    for rel, content in render().items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8", newline="\n")
        written.append(rel)
    return written


def drift(root: str | Path) -> list[str]:
    """Files under root that differ from what render() produces (for CI)."""
    root = Path(root)
    out = []
    for rel, content in render().items():
        p = root / rel
        if not p.exists() or p.read_text(encoding="utf-8").replace("\r\n", "\n") != content:
            out.append(rel)
    return out


GH_MINIMUM = (2, 80, 0)
ISSUE_BODY_LIMIT = 65000  # GitHub rejects issue bodies above 65,536 characters


def _gh_executable() -> str:
    exe = shutil.which("gh")
    if not exe:
        raise RuntimeError("GitHub CLI `gh` not found on PATH; install the official CLI from https://cli.github.com")
    result = subprocess.run([exe, "--version"], capture_output=True, text=True)
    output = (result.stdout or result.stderr or "").strip()
    match = re.search(r"^gh version (\d+)\.(\d+)\.(\d+)", output)
    if result.returncode or not match or tuple(map(int, match.groups())) < GH_MINIMUM:
        raise RuntimeError(f"GitHub CLI 2.80.0 or newer is required (found: "
                           f"{output.splitlines()[0] if output else 'unknown'}). Install the official CLI from "
                           "https://cli.github.com; the npm package named `gh` is a different tool.")
    return exe


def _require_merged(root: Path, ref: str) -> None:
    """Build work follows the reviewed specification, so its commit must already be on the default branch."""
    head = subprocess.run(["git", "-C", str(root), "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
                          capture_output=True, text=True)
    branch = head.stdout.strip() if head.returncode == 0 and head.stdout.strip() else "origin/main"
    check = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", ref,
                            f"refs/remotes/{branch}"], capture_output=True, text=True)
    if check.returncode == 1:
        raise ValueError(f"specs commit {ref[:12]} is not on {branch}; merge the reviewed specification PR, "
                         "run `git pull`, and pass the merged commit")
    if check.returncode:
        raise ValueError(f"cannot verify specs commit {ref[:12]} against {branch} "
                         f"({check.stderr.strip() or 'unknown commit'}); run `git fetch origin` first")


def _git_head(path: Path) -> str | None:
    result = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def _standard_lines(ctx: Context, standard_ids: list[str]) -> list[str]:
    lines = []
    for path in sorted((ctx.root / "standards").glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if any(sid in line for sid in standard_ids):
                lines.append(re.sub(r"^\s*[-*]\s+", "", line).strip())
    return lines


def issue_body(*, feature: Feature, ctx: Context, owner_key: str, requirements: list[Requirement], title: str,
               group: str, base: str, ref: str, specs_repo: str, context_repo: str | None,
               context_ref: str | None) -> str:
    """Everything the coding agent needs, inline: it cannot follow links into a private specs repo."""
    own, other = [], []
    for cid in sorted({i for r in requirements for i in r.ids if i.startswith("CM-")}):
        component = ctx.component(cid)
        (own if component.get("repo") == owner_key else other).append((cid, component))
    cited = sorted({i for r in requirements for i in r.ids})
    glossary = [t for t in ctx.glossary if t.get("id") in cited]
    standards = _standard_lines(ctx, [i for i in cited if i.startswith("STD-")])
    spec_text = (feature.path / "spec.md").read_text(encoding="utf-8")

    parts = [
        "> Generated by the Intent-to-Spec accelerator from the approved specification. The text below is the "
        "specification for this repository; the links are provenance and may need access to a private repository.",
        "## Provenance\n"
        f"- Feature: `{feature.slug}`\n"
        f"- Specification: {base}/spec.md\n"
        f"- Plan: {base}/plan.md\n"
        f"- Tasks: {base}/tasks.md\n"
        f"- Specs repository: `{specs_repo}` at `{ref}`\n"
        f"- Context repository: `{context_repo or 'unknown'}` at `{context_ref or 'unknown revision'}`",
        "## Intent\n" + "\n".join(f"> {line}" if line else ">" for line in feature.intent.splitlines()),
        f"## Requirements for this repository\n\n"
        + "\n\n".join(f"### {r.id} {r.title}\n{r.text.rstrip()}" for r in requirements),
    ]
    if own:
        parts.append("## Components in this repository\n" + "\n".join(
            f"- **{cid}** {c.get('name', '')}: paths " + ", ".join(f"`{p}`" for p in c.get("paths", []))
            + (f"; entry points {', '.join(c['entry_points'])}" if c.get("entry_points") else "")
            + (f"; depends on {', '.join(c['depends_on'])}" if c.get("depends_on") else "")
            for cid, c in own))
    if other:
        parts.append("## Components cited that other repositories own\n" + "\n".join(
            f"- {cid} {c.get('name', '')} (repository `{c.get('repo', 'unknown')}`)" for cid, c in other))
    if glossary:
        parts.append("## Definitions cited\n" + "\n".join(
            f"- **{t['id']} {t['term']}**: {t['definition']} (owner {t['owner']}, {t['status']})"
            for t in glossary))
    if standards:
        parts.append("## Standards cited\n" + "\n".join(f"- {line}" for line in standards))
    for heading in ("Dependency impact", "Regulatory scope", "Deferred decisions"):
        text = _section(spec_text, heading)
        if text:
            parts.append(f"## {heading}\n{text}")
    parts.append(f"## Task group: {title}\n{group}")
    parts.append(
        "## Working agreement\n"
        "- Implement only what the requirements above state. Do not infer business rules, and do not build "
        "anything listed under deferred decisions; ask in the pull request instead.\n"
        "- Cite the requirement IDs, the specs commit and the context revision in the pull request description.\n"
        "- Open a pull request for engineering review. Do not merge.")
    body = "\n\n".join(parts)
    if len(body) > ISSUE_BODY_LIMIT:
        raise ValueError(f"issue body for '{title}' is {len(body)} characters, above GitHub's limit; "
                         "split this task group or the requirement")
    return body


def handoff(feature_dir: str | Path, repo: str, execute: bool = False,
            assignee: str = "@copilot", *, repo_root: str | Path | None = None,
            ref: str | None = None, allow_demo: bool = False,
            context_dir: str | Path | None = None, profile: dict | None = None,
            assign: bool = True) -> list[dict]:
    """Route explicitly labelled task groups to apps as self-contained issues for the coding agent."""
    feature_dir = Path(feature_dir)
    if allow_demo and execute:
        raise PermissionError("--allow-demo permits dry runs only; no build issues may be created")
    if context_dir is None or profile is None:
        raise ValueError("handoff requires the current --context and client profile")
    if not valid_name(repo):
        raise ValueError("--repo must be owner/name")
    if not scorecard.latest_passing(feature_dir, require_build_ready=not allow_demo,
                                    context_dir=context_dir, profile=profile):
        raise PermissionError(f"latest gate run for {feature_dir.name} is missing, stale, failed, "
                              "or not build-ready; no hand-off")
    tasks = feature_dir / "tasks.md"
    if not allow_demo:
        missing = [name for name in ("spec.md", "plan.md", "tasks.md", "context.mmd")
                   if not (feature_dir / name).is_file()]
        if missing:
            raise FileNotFoundError("complete the canonical package before handoff: " + ", ".join(missing))
    if not tasks.exists():
        raise FileNotFoundError(f"{tasks} not found; run /speckit-tasks first")
    source_repo = profile["specs_repo"]
    ctx = load_context(context_dir)
    routed = [(title, body) for title, body, target in routed_tasks(feature_dir, ctx, profile)
              if target.lower() == repo.lower()]
    if not routed:
        raise ValueError(f"no task groups target {repo}")
    if repo_root is None:
        result = subprocess.run(["git", "-C", str(feature_dir), "rev-parse", "--show-toplevel"],
                                capture_output=True, text=True)
        if result.returncode:
            raise ValueError("cannot determine canonical specs checkout root; use --specs-root")
        repo_root = result.stdout.strip()
    root = require_specs_root(repo_root, source_repo)
    relative = feature_dir.resolve().relative_to(root)
    if relative != Path("specs") / feature_dir.name:
        raise ValueError("handoff must use the canonical specs/<feature> package")
    if not ref:
        raise ValueError("supply --ref with the reviewed canonical specs commit")
    if execute:
        if not re.fullmatch(r"[0-9a-f]{40}", ref):
            raise ValueError("executing a handoff requires an immutable 40-character specs commit SHA")
        _require_merged(root, ref)
        for name in (*scorecard.ARTIFACTS, scorecard.NAME):
            path = feature_dir / name
            result = subprocess.run(["git", "-C", str(root), "show", f"{ref}:{relative.as_posix()}/{name}"],
                                    capture_output=True)
            if (path.exists() != (result.returncode == 0)
                    or (path.is_file() and result.stdout.replace(b"\r\n", b"\n")
                        != path.read_bytes().replace(b"\r\n", b"\n"))):
                raise ValueError(f"canonical {name} does not match the reviewed specs commit")
    base = (f"https://github.com/{source_repo}/blob/{quote(ref, safe='')}/"
            f"{quote(relative.as_posix(), safe='/')}")
    feature = load_feature(feature_dir)
    owners = plan_publish(feature, ctx)
    owner_key = next(key for key in owners if f"{source_repo.split('/')[0]}/{key}".lower() == repo.lower())
    context_ref = _git_head(Path(context_dir))
    issues = [{
        "repository": repo,
        "title": f"[{feature_dir.name}] {title}",
        "body": issue_body(feature=feature, ctx=ctx, owner_key=owner_key, requirements=owners[owner_key],
                           title=title, group=group, base=base, ref=ref, specs_repo=source_repo,
                           context_repo=profile.get("context_repo"), context_ref=context_ref),
    } for title, group in routed]
    if not execute:
        return issues
    exe = _gh_executable()
    created: list[str] = []
    for issue in issues:
        command = [exe, "issue", "create", "--repo", repo, "--title", issue["title"], "--body-file", "-"]
        if assign:
            command += ["--assignee", assignee]
        result = subprocess.run(command, input=issue["body"], capture_output=True, text=True,
                                encoding="utf-8")
        if result.returncode:
            done = f" Already created, do not repeat: {', '.join(created)}." if created else ""
            raise RuntimeError(f"gh issue create failed for '{issue['title']}': "
                               f"{(result.stderr or result.stdout).strip()}.{done}")
        lines = result.stdout.strip().splitlines()
        url = lines[-1] if lines else ""
        if not re.fullmatch(rf"https://github\.com/{re.escape(repo)}/issues/[1-9][0-9]*", url):
            done = f" Already created: {', '.join(created)}." if created else ""
            raise RuntimeError(f"gh returned success without a valid issue URL for '{issue['title']}'. "
                               f"Check {repo} before retrying to avoid duplicates.{done}")
        issue["url"] = url
        created.append(issue["url"])
    return issues
