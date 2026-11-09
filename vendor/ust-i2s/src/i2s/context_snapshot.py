"""Resolve the current client context once and record its immutable run snapshot."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

from i2s.repository import valid_name


def _api(path: str) -> dict:
    try:
        result = subprocess.run(["gh", "api", path], check=True, capture_output=True,
                                text=True, encoding="utf-8", timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        detail = exc.stderr if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        raise ValueError(f"context lookup failed: {detail}") from exc
    data = json.loads(result.stdout)
    if not isinstance(data, dict):
        raise ValueError("context lookup must return a GitHub JSON object")
    return data


def resolve(repository: str, ref: str = "") -> dict:
    if not valid_name(repository):
        raise ValueError("context repository must be owner/name")
    if ref and not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("context override must be a full lowercase 40-character commit SHA")
    metadata = _api(f"repos/{repository}")
    branch = metadata.get("default_branch")
    if not isinstance(branch, str) or not branch:
        raise ValueError("context repository has no default branch")
    commit = _api(f"repos/{repository}/commits/{quote(ref or branch, safe='')}")
    sha = commit.get("sha")
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha) or (ref and sha != ref):
        raise ValueError("GitHub did not resolve the requested context to a full commit SHA")
    return {"repository": repository, "default_branch": branch, "sha": sha,
            "selection": "sha-override" if ref else "default-branch",
            "resolved_at": datetime.now(timezone.utc).isoformat()}


def record(snapshot: dict, out: str | Path) -> None:
    target = Path(out)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write(f"sha={snapshot['sha']}\n")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(f"### Context snapshot\n\nRepository: `{snapshot['repository']}`\n\n"
                          f"Default branch: `{snapshot['default_branch']}`\n\n"
                          f"Selection: `{snapshot['selection']}`\n\nCommit: `{snapshot['sha']}`\n\n"
                          f"Resolved at: `{snapshot['resolved_at']}`\n")
