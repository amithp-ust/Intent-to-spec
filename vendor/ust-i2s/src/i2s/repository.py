"""GitHub repository identity checks for the canonical client workspace."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse


def valid_name(name: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*/[A-Za-z0-9_-][A-Za-z0-9_.-]*", name))


def require_specs_root(root: str | Path, repository: str) -> Path:
    root = Path(root).resolve()
    if not valid_name(repository):
        raise ValueError("specs_repo must be a GitHub owner/repository")
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"],
                            capture_output=True, text=True)
    if result.returncode or Path(result.stdout.strip()).resolve() != root:
        raise ValueError("the specs workspace must be the root of its own Git checkout")
    result = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"],
                            capture_output=True, text=True)
    if result.returncode:
        raise ValueError("the specs checkout needs an origin remote")
    remote = result.stdout.strip()
    if remote.startswith("git@github.com:"):
        actual = remote.removeprefix("git@github.com:")
    else:
        parsed = urlparse(remote)
        if parsed.hostname != "github.com" or parsed.scheme not in ("https", "ssh"):
            raise ValueError("the specs origin must be a GitHub repository")
        actual = parsed.path.lstrip("/")
    if actual.removesuffix(".git").lower() != repository.lower():
        raise ValueError(f"workspace origin does not match configured specs_repo {repository}")
    return root
