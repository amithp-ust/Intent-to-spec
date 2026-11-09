"""Resolve the approved context branch once, then use an immutable snapshot."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote


SHA = re.compile(r"[0-9a-f]{40}")
REPOSITORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+")


def command(args: list[str]) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True,
                          encoding="utf-8", timeout=120).stdout.strip()


def resolve(repository: str, ref: str = "", gh: str = "gh") -> dict:
    if not REPOSITORY.fullmatch(repository):
        raise ValueError("context repository must be owner/name")
    if ref and not SHA.fullmatch(ref):
        raise ValueError("context override must be a full lowercase 40-character commit SHA")
    metadata = json.loads(command([gh, "api", f"repos/{repository}"]))
    branch = metadata.get("default_branch")
    if not isinstance(branch, str) or not branch:
        raise ValueError("context repository has no default branch")
    selected = ref or branch
    commit = json.loads(command([gh, "api", f"repos/{repository}/commits/{quote(selected, safe='')}"]))
    sha = commit.get("sha")
    if not isinstance(sha, str) or not SHA.fullmatch(sha) or (ref and sha != ref):
        raise ValueError("GitHub did not resolve the requested context to a full commit SHA")
    return {
        "repository": repository,
        "default_branch": branch,
        "selection": "sha-override" if ref else "default-branch",
        "sha": sha,
        "resolved_at": datetime.now(timezone.utc).isoformat(),
    }


def checkout(snapshot: dict, path: Path) -> None:
    repository, sha = snapshot["repository"], snapshot["sha"]
    if not path.exists():
        command(["git", "clone", f"https://github.com/{repository}.git", str(path)])
    if Path(command(["git", "-C", str(path), "rev-parse", "--show-toplevel"])).resolve() != path.resolve():
        raise ValueError(f"{path} is not a standalone context checkout")
    origin = command(["git", "-C", str(path), "remote", "get-url", "origin"])
    expected = re.escape(repository)
    if not re.fullmatch(rf"(?:https://github\.com/|git@github\.com:){expected}(?:\.git)?/?",
                        origin, re.I):
        raise ValueError(f"{path} is not the expected {repository} checkout")
    if command(["git", "-C", str(path), "status", "--porcelain"]):
        raise ValueError(f"{path} has local changes; preserve them before selecting a context snapshot")
    command(["git", "-C", str(path), "fetch", "origin", sha])
    command(["git", "-C", str(path), "switch", "--detach", sha])
    if command(["git", "-C", str(path), "rev-parse", "HEAD"]) != sha:
        raise ValueError("context checkout does not match the resolved snapshot")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--ref", default="", help="optional full SHA; otherwise resolve the default branch")
    parser.add_argument("--gh", default="gh")
    parser.add_argument("--checkout", type=Path)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        snapshot = resolve(args.repository, args.ref, args.gh)
        if args.checkout:
            checkout(snapshot, args.checkout)
        args.snapshot.parent.mkdir(parents=True, exist_ok=True)
        args.snapshot.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
                output.write(f"sha={snapshot['sha']}\n")
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
                summary.write(f"### Context snapshot\n\nRepository: `{snapshot['repository']}`\n\n"
                              f"Selection: `{snapshot['selection']}`\n\nCommit: `{snapshot['sha']}`\n")
        print(json.dumps(snapshot, indent=2))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        detail = exc.stderr if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        print(f"Context snapshot failed: {detail}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
