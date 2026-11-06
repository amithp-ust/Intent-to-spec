"""Vendor the accelerator into a private client specs repository, with tamper-evident provenance.

The copy is taken from a committed accelerator tree (never the working tree), so the recorded
commit is exactly what was copied. VENDORED.json lists a hash for every file; `verify` fails if
anything was added, removed or edited after vendoring.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

NAME = "VENDORED.json"
DEFAULT_PATH = "vendor/ust-i2s"
SOURCE_REPOSITORY = "UST-PACE/Intent-to-spec-accelerator"
INCLUDE = ("pyproject.toml", "src", "speckit", "LICENSE", "LICENSE.md", "NOTICE", "THIRD_PARTY_NOTICES.md")
NOTICE = "UST-owned accelerator source. Keep the repository holding this copy private."


def safe_relative(rel: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*", rel) or any(
            part in (".", "..") for part in rel.split("/")):
        raise ValueError("vendored path must be a plain relative folder such as vendor/ust-i2s")
    return rel


def digest(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def _git(source: Path, *args: str, binary: bool = False):
    result = subprocess.run(["git", "-C", str(source), *args], capture_output=True)
    if result.returncode:
        raise ValueError(f"git {' '.join(args[:2])} failed in {source}: {result.stderr.decode().strip()}")
    return result.stdout if binary else result.stdout.decode().strip()


def create(source: str | Path, dest_root: str | Path, rel: str = DEFAULT_PATH, commit: str = "HEAD") -> dict:
    source, dest_root, rel = Path(source), Path(dest_root).resolve(), safe_relative(rel)
    sha = _git(source, "rev-parse", "--verify", f"{commit}^{{commit}}")
    names = []
    for entry in _git(source, "ls-tree", "-r", sha, "--", *INCLUDE).splitlines():
        metadata, name = entry.split("\t", 1)
        mode, kind, _ = metadata.split()
        if mode not in ("100644", "100755") or kind != "blob":
            raise ValueError(f"{name}: symlinks and submodules cannot be vendored")
        safe_relative(name)
        names.append(name)
    if "pyproject.toml" not in names or not any(n.startswith("src/i2s/") for n in names):
        raise ValueError(f"{source} at {sha[:12]} is not an accelerator checkout")
    files = {}
    for name in names:
        data = _git(source, "show", f"{sha}:{name}", binary=True)
        if b"\0" in data:
            raise ValueError(f"{name} is binary; only text files are vendored")
        files[name] = data.replace(b"\r\n", b"\n")
    requested = dest_root / rel
    if any(p.is_symlink() for p in (requested, *requested.parents) if p != dest_root):
        raise ValueError("vendored path must not traverse symlinks")
    target = requested.resolve()
    if not target.is_relative_to(dest_root) or target == dest_root:
        raise ValueError("vendored path escapes the destination")
    if target.exists():
        if not (target / NAME).is_file():
            raise FileExistsError(f"{target} exists and is not a vendored accelerator; refusing to overwrite it")
        _manifest(target / NAME)
        shutil.rmtree(target)
    for name, data in files.items():
        out = target / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    manifest = {"schema_version": 1, "source_repository": SOURCE_REPOSITORY, "source_commit": sha,
                "notice": NOTICE, "files": {n: digest(d) for n, d in sorted(files.items())}}
    (target / NAME).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


def _manifest(manifest_path: Path) -> dict:
    if not manifest_path.is_file():
        raise ValueError(f"{manifest_path.parent} has no {NAME}; it is not a vendored accelerator")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (not isinstance(manifest, dict) or manifest.get("schema_version") != 1
            or manifest.get("source_repository") != SOURCE_REPOSITORY
            or not isinstance(manifest.get("source_commit"), str)
            or not re.fullmatch(r"[0-9a-f]{40}", manifest["source_commit"])
            or not isinstance(manifest.get("files"), dict) or not manifest["files"]):
        raise ValueError(f"{manifest_path} is not a valid vendoring manifest")
    for name, value in manifest["files"].items():
        safe_relative(name)
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise ValueError(f"{manifest_path}: invalid hash for {name}")
    return manifest


def verify(path: str | Path) -> dict:
    path = Path(path)
    if path.is_symlink() or any(p.is_symlink() for p in path.rglob("*")):
        raise ValueError("vendored accelerator must not contain symlinks")
    manifest = _manifest(path / NAME)
    expected = manifest["files"]
    actual = {p.relative_to(path).as_posix(): digest(p.read_bytes())
              for p in sorted(path.rglob("*"))
              if p.is_file() and p != path / NAME and "__pycache__" not in p.parts and p.suffix != ".pyc"}
    problems = ([f"missing {n}" for n in sorted(expected.keys() - actual.keys())]
                + [f"unexpected {n}" for n in sorted(actual.keys() - expected.keys())]
                + [f"changed {n}" for n in sorted(expected.keys() & actual.keys()) if expected[n] != actual[n]])
    if problems:
        raise ValueError("vendored accelerator differs from its manifest: " + "; ".join(problems[:10]))
    return manifest
