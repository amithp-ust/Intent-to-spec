"""Parse a feature folder (interview.md, spec.md) into the structure the gate scores."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ID_RE = re.compile(
    r"\b(?:GL-\d{4}|CM-[A-Z0-9]+(?:-[A-Z0-9]+)*|STD-[A-Z]+-\d+|REG-[A-Z]{2}-\d{2}|RES-\d{3})\b"
)
REQ_HEAD = re.compile(r"^###\s+(REQ-\d+)\s*(.*)$", re.M)
SECTION_END = re.compile(r"^#{1,3}\s", re.M)
PROVENANCE = {"owner-stated", "owner-confirmed-proposal", "looked-up",
              "researched-and-confirmed", "document-provided"}
EVIDENCED = {"researched-and-confirmed", "document-provided"}


@dataclass
class Requirement:
    id: str
    title: str
    text: str
    refs: list[str] = field(default_factory=list)
    criteria: list[str] = field(default_factory=list)

    @property
    def ids(self) -> list[str]:
        return sorted(set(ID_RE.findall(self.text)))


@dataclass
class Feature:
    path: Path
    intent: str
    decisions: list[dict]
    requirements: list[Requirement]
    new_terms: list[str]
    rounds: int
    research: list[dict] = field(default_factory=list)
    dependency_impact: str = ""
    regulatory_scope: str = ""
    raw: str = ""  # interview and spec text without the owner's verbatim intent

    @property
    def slug(self) -> str:
        return self.path.name


def parse_requirements(md: str) -> list[Requirement]:
    heads = list(REQ_HEAD.finditer(md))
    reqs = []
    for i, m in enumerate(heads):
        end = len(md)
        nxt = SECTION_END.search(md, m.end())
        if nxt:
            end = nxt.start()
        block = md[m.end():end]
        refs, criteria, in_criteria = [], [], False
        for line in block.splitlines():
            s = line.strip()
            if s.lower().startswith("refs:"):
                refs = [r.strip() for r in s[5:].split(",") if r.strip()]
                in_criteria = False
            elif s.lower().startswith("acceptance criteria"):
                in_criteria = True
            elif in_criteria and s.startswith(("- ", "* ")):
                criteria.append(s[2:].strip())
        reqs.append(Requirement(m.group(1), m.group(2).strip(), block, refs, criteria))
    return reqs


def _section(md: str, title: str) -> str:
    m = re.search(rf"^##\s+{re.escape(title)}\s*$", md, re.M | re.I)
    if not m:
        return ""
    nxt = re.search(r"^##\s", md[m.end():], re.M)
    body = md[m.end():m.end() + nxt.start()] if nxt else md[m.end():]
    return body.strip()


def _decisions(md: str) -> list[dict]:
    body = _section(md, "Decisions")
    m = re.search(r"```ya?ml\s*\n(.*?)```", body, re.S)
    if not m:
        return []
    data = yaml.safe_load(m.group(1)) or {}
    return list(data.get("decisions") or [])


def _research(path: Path) -> list[dict]:
    p = path / "research.md"
    if not p.exists():
        return []
    m = re.search(r"```ya?ml\s*\n(.*?)```", p.read_text(encoding="utf-8"), re.S)
    return list((yaml.safe_load(m.group(1)) or {}).get("research") or []) if m else []


def _without_intent(md: str) -> str:
    return re.sub(r"^##\s+Intent\s*$.*?(?=^##\s|\Z)", "", md, flags=re.M | re.S | re.I)


def load_feature(path: str | Path) -> Feature:
    path = Path(path)
    interview_p, spec_p = path / "interview.md", path / "spec.md"
    interview = interview_p.read_text(encoding="utf-8") if interview_p.exists() else ""
    spec = spec_p.read_text(encoding="utf-8") if spec_p.exists() else ""
    intent = "\n".join(
        l.lstrip("> ").rstrip() for l in _section(interview, "Intent").splitlines()
    ).strip()
    decisions = _decisions(interview)
    # The spec wins once it exists; before that the draft in the interview is scored.
    reqs = parse_requirements(spec if spec_p.is_file() else interview)
    new_terms = re.findall(r"NEW-TERM[:\s]+([^\n,;.]+)", interview + "\n" + spec)
    rounds = max([int(d.get("round", 0) or 0) for d in decisions] or [0])
    return Feature(
        path, intent, decisions, reqs, [t.strip() for t in new_terms], rounds,
        research=_research(path),
        dependency_impact=_section(spec, "Dependency impact") or _section(interview, "Dependency impact"),
        regulatory_scope=_section(spec, "Regulatory scope") or _section(interview, "Regulatory scope"),
        raw=_without_intent(interview) + "\n" + _without_intent(spec),
    )
