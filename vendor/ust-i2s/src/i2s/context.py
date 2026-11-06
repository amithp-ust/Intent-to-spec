"""Load and validate the client context repo: glossary, component map, standards."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

STD_RE = re.compile(r"\bSTD-[A-Z]+-\d+\b")


@dataclass
class Context:
    root: Path
    glossary: list[dict] = field(default_factory=list)
    components: list[dict] = field(default_factory=list)
    standard_ids: set[str] = field(default_factory=set)
    scope: dict = field(default_factory=dict)

    @property
    def glossary_ids(self) -> set[str]:
        return {t["id"] for t in self.glossary if "id" in t}

    @property
    def component_ids(self) -> set[str]:
        return {c["id"] for c in self.components if "id" in c}

    @property
    def all_ids(self) -> set[str]:
        regs = {r["id"] for r in self.scope.get("regulations", [])}
        return self.glossary_ids | self.component_ids | self.standard_ids | regs

    def component(self, cid: str) -> dict:
        return next((c for c in self.components if c["id"] == cid), {})

    def neighbours(self, cid: str) -> set[str]:
        """Upstream (depends_on), downstream (components depending on it) and shared_with."""
        c = self.component(cid)
        down = {o["id"] for o in self.components if cid in o.get("depends_on", [])}
        return (set(c.get("depends_on", [])) | set(c.get("shared_with", [])) | down) - {cid}


def _schema(name: str) -> dict:
    text = resources.files("i2s.schemas").joinpath(name).read_text(encoding="utf-8")
    return json.loads(text)


def load_context(root: str | Path) -> Context:
    root = Path(root)
    base = root / "context" if (root / "context").is_dir() else root
    ctx = Context(root=base)
    g, c = base / "glossary.yaml", base / "component-map.yaml"
    if g.exists():
        ctx.glossary = (yaml.safe_load(g.read_text(encoding="utf-8")) or {}).get("terms", [])
    if c.exists():
        ctx.components = (yaml.safe_load(c.read_text(encoding="utf-8")) or {}).get("components", [])
    sp = base / "scope.yaml"
    if sp.exists():
        ctx.scope = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
    std = base / "standards"
    if std.is_dir():
        for f in std.glob("*.md"):
            ctx.standard_ids |= set(STD_RE.findall(f.read_text(encoding="utf-8")))
    return ctx


def _schema_errors(data: dict, schema_name: str, label: str) -> list[str]:
    v = Draft202012Validator(_schema(schema_name))
    return [f"{label}: {'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in sorted(v.iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))]


def _dupes(ids: list[str]) -> set[str]:
    return {i for i in ids if ids.count(i) > 1}


def check_context(root: str | Path) -> list[str]:
    """Return a list of problems; empty means the context repo is valid."""
    root = Path(root)
    base = root / "context" if (root / "context").is_dir() else root
    problems: list[str] = []
    gp, cp = base / "glossary.yaml", base / "component-map.yaml"
    for p in (gp, cp):
        if not p.exists():
            problems.append(f"missing file: {p}")
    if problems:
        return problems
    gdata = yaml.safe_load(gp.read_text(encoding="utf-8")) or {}
    cdata = yaml.safe_load(cp.read_text(encoding="utf-8")) or {}
    problems += _schema_errors(gdata, "glossary.schema.json", "glossary.yaml")
    problems += _schema_errors(cdata, "component-map.schema.json", "component-map.yaml")
    sp = base / "scope.yaml"
    sdata = yaml.safe_load(sp.read_text(encoding="utf-8")) or {} if sp.exists() else None
    if sdata is not None:
        problems += _schema_errors(sdata, "scope.schema.json", "scope.yaml")
    if problems:
        return problems
    terms, comps = gdata.get("terms", []), cdata.get("components", [])
    for d in _dupes([t["id"] for t in terms]):
        problems.append(f"glossary.yaml: duplicate id {d}")
    for d in _dupes([c["id"] for c in comps]):
        problems.append(f"component-map.yaml: duplicate id {d}")
    gids, cids = {t["id"] for t in terms}, {c["id"] for c in comps}
    for t in terms:
        for rel in t.get("related", []):
            rid = rel.split()[0]
            if rid not in gids:
                problems.append(f"glossary.yaml: {t['id']} related to unknown {rid}")
    for c in comps:
        for o in c.get("owns", []):
            if o not in gids:
                problems.append(f"component-map.yaml: {c['id']} owns unknown {o}")
        for s in c.get("shared_with", []):
            if s not in cids:
                problems.append(f"component-map.yaml: {c['id']} shared_with unknown {s}")
        for s in c.get("depends_on", []):
            if s not in cids:
                problems.append(f"component-map.yaml: {c['id']} depends_on unknown {s}")
    if sdata:
        rids = {r["id"] for r in sdata.get("regions", [])}
        for d in _dupes([r["id"] for r in sdata.get("regulations", [])]):
            problems.append(f"scope.yaml: duplicate regulation {d}")
        for r in sdata.get("regulations", []):
            if r["region"] not in rids:
                problems.append(f"scope.yaml: {r['id']} names unknown region {r['region']}")
        for c in comps:
            for reg in c.get("regions", []):
                if reg not in rids:
                    problems.append(f"component-map.yaml: {c['id']} names unknown region {reg}")
    return problems
