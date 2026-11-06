"""Deterministic pre-checks. Each returns {"name", "pass", "failures", "skipped"}."""
from __future__ import annotations

import re
from pathlib import Path

from i2s.context import Context
from i2s.feature import EVIDENCED, ID_RE, PROVENANCE, Feature

EARS = re.compile(
    r"^(?:(?:when|while|where|if)\b.+?,\s*(?:then\s+)?)?the\s+.+?\s+shall\s+.+",
    re.IGNORECASE,
)

VAGUE = [
    "fast", "quick", "quickly", "easy", "easily", "user-friendly", "appropriate",
    "appropriately", "as needed", "etc", "and so on", "adequate", "reasonable",
    "flexible", "robust", "seamless", "seamlessly", "intuitive", "efficient",
    "efficiently", "simple", "minimal", "as soon as possible", "asap", "soon",
    "good", "better", "nice", "modern",
]
VAGUE_RE = re.compile(r"\b(" + "|".join(re.escape(v) for v in VAGUE) + r")\b", re.IGNORECASE)


def _result(name: str, failures: list[str], skipped: str = "") -> dict:
    return {"name": name, "pass": not failures, "failures": failures, "skipped": skipped}


def intent_present(f: Feature, ctx: Context, app: Path | None) -> dict:
    return _result("intent_present", [] if len(f.intent.split()) >= 5
                   else ["interview.md has no verbatim intent of at least five words"])


def no_vague_terms(f: Feature, ctx: Context, app: Path | None) -> dict:
    out = []
    for r in f.requirements:
        for text in [r.title, *r.criteria]:
            out += [f"{r.id}: '{m}' in \"{text}\"" for m in sorted({x.lower() for x in VAGUE_RE.findall(text)})]
    return _result("no_vague_terms", out)


def decisions_settled(f: Feature, ctx: Context, app: Path | None) -> dict:
    if not f.decisions:
        return _result("decisions_settled", ["no decisions recorded in interview.md"])
    out = []
    for d in f.decisions:
        did, status = d.get("id", "?"), d.get("status")
        if status == "open":
            out.append(f"{did}: still open")
        elif status == "settled":
            if not d.get("answer"):
                out.append(f"{did}: settled without an answer")
            if d.get("provenance") not in PROVENANCE:
                out.append(f"{did}: provenance missing or not one of {sorted(PROVENANCE)}")
        elif status == "deferred":
            if not (d.get("reason") or d.get("answer")):
                out.append(f"{did}: deferred without a reason")
        else:
            out.append(f"{did}: unknown status {status!r}")
    return _result("decisions_settled", out)


def terms_resolved(f: Feature, ctx: Context, app: Path | None) -> dict:
    return _result("terms_resolved", [f"NEW-TERM not in glossary: {t}" for t in f.new_terms])


def impact_paths_exist(f: Feature, ctx: Context, app: Path | None) -> dict:
    if app is None:
        return _result("impact_paths_exist", [], skipped="no application repo given")
    by_id = {c["id"]: c for c in ctx.components}
    out = []
    for cid in _touched(f):
        c = by_id.get(cid, {})
        if c.get("external"):
            continue
        base = app / c["repo"] if c.get("repo") else app
        for p in c.get("paths", []):
            if not (base / p).exists():
                out.append(f"{cid}: path {p} not found in {c.get('repo') or 'application repo'}")
    return _result("impact_paths_exist", out)


def ears_form(f: Feature, ctx: Context, app: Path | None) -> dict:
    return _result("ears_form", [f"{r.id}: not EARS form: \"{c}\"" for r in f.requirements
                                 for c in r.criteria if not EARS.match(c.strip())])


def criteria_per_requirement(f: Feature, ctx: Context, app: Path | None) -> dict:
    if not f.requirements:
        return _result("criteria_per_requirement", ["no requirements found"])
    return _result("criteria_per_requirement",
                   [f"{r.id}: no acceptance criteria" for r in f.requirements if not r.criteria])


def ids_resolve(f: Feature, ctx: Context, app: Path | None) -> dict:
    known = ctx.all_ids | {r.get("id") for r in f.research}
    return _result("ids_resolve", [f"{r.id}: unknown id {i}" for r in f.requirements
                                   for i in r.ids if i not in known])


def component_assigned(f: Feature, ctx: Context, app: Path | None) -> dict:
    return _result("component_assigned", [f"{r.id}: no component id (CM-...) cited"
                                          for r in f.requirements
                                          if not any(i.startswith("CM-") for i in r.ids)])


def glossary_cited(f: Feature, ctx: Context, app: Path | None) -> dict:
    return _result("glossary_cited", [f"{r.id}: no glossary id (GL-...) cited"
                                      for r in f.requirements
                                      if not any(i.startswith("GL-") for i in r.ids)])


REGISTRY = {fn.__name__: fn for fn in (
    intent_present, no_vague_terms, decisions_settled, terms_resolved, impact_paths_exist,
    ears_form, criteria_per_requirement, ids_resolve, component_assigned, glossary_cited,
)}


def run_checks(names: list[str], f: Feature, ctx: Context, app: Path | None) -> list[dict]:
    return [REGISTRY[n](f, ctx, app) for n in names]


__all__ = ["REGISTRY", "run_checks", "EARS", "ID_RE"]


# --- Discovery checks: dependencies, regulations, evidence, no assumptions -------------------

ASSUMPTION_RE = re.compile(
    r"\b(assum\w*|presum\w*|probably|likely|i guess|should be fine|tbd|tbc)\b", re.IGNORECASE)
VERDICTS = {"no-impact", "compatible", "impacted-handled"}


def _option(f: Feature, opt: str) -> str:
    """The owner's choice ('requested' or 'declined') for OPT-DISCOVERY or OPT-RESEARCH, or ''.

    These decisions exist only when the interview reached a point that needed them: the owner either
    said so unprompted or answered the agent's question. Nothing requires them up front.
    """
    d = next((d for d in f.decisions if d.get("id") == opt and d.get("status") == "settled"), None)
    return str((d or {}).get("answer", "")).strip().lower()


def _touched(f: Feature) -> list[str]:
    return sorted({i for r in f.requirements for i in r.ids if i.startswith("CM-")})


def _table_rows(section: str) -> list[list[str]]:
    rows = [[c.strip() for c in l.strip().strip("|").split("|")]
            for l in section.splitlines() if l.strip().startswith("|")]
    return [r for r in rows if r and not set("".join(r)) <= set("-: ")]


def no_assumptions(f: Feature, ctx: Context, app: Path | None) -> dict:
    out = [f"assumption wording: \"{m.group(0)}\" in \"{l.strip()[:80]}\""
           for l in f.raw.splitlines() for m in [ASSUMPTION_RE.search(l)] if m]
    return _result("no_assumptions", out)


def dependencies_assessed(f: Feature, ctx: Context, app: Path | None) -> dict:
    """Every upstream, downstream and shared component of a touched component needs a verdict row."""
    touched = _touched(f)
    needed = set()
    for cid in touched:
        needed |= ctx.neighbours(cid)
    needed -= set(touched)
    if not needed:
        return _result("dependencies_assessed", [])
    rows = {r[0]: r for r in _table_rows(f.dependency_impact) if r and r[0].startswith("CM-")}
    declined = _option(f, "OPT-DISCOVERY") == "declined"
    verdicts = VERDICTS | ({"not-assessed"} if declined else set())
    out = []
    if not f.dependency_impact:
        out.append("no '## Dependency impact' section")
    for n in sorted(needed):
        r = rows.get(n)
        if not r:
            out.append(f"{n}: neighbour of {', '.join(touched)} has no row in Dependency impact; "
                       "give a verdict backed by evidence the owner supplied, or ask the owner whether "
                       "to look it up (OPT-DISCOVERY)")
        elif len(r) < 4 or r[2] not in verdicts or not r[3]:
            out.append(f"{n}: row needs | id | direction | verdict ({'/'.join(sorted(verdicts))}) | evidence |")
        elif r[2] == "not-assessed" and "OPT-DISCOVERY" not in r[3]:
            out.append(f"{n}: not-assessed rows must cite OPT-DISCOVERY as evidence")
    out += [f"{cid}: row names a component not in the component map"
            for cid in rows if cid not in ctx.component_ids]
    return _result("dependencies_assessed", out)


def regulations_addressed(f: Feature, ctx: Context, app: Path | None) -> dict:
    scope = ctx.scope
    if not scope:
        return _result("regulations_addressed", [], skipped="no scope.yaml in context")
    regulated = set(scope.get("regulated_data_classes", []))
    touched = [ctx.component(c) for c in _touched(f)]
    if not any(set(c.get("data_classes", [])) & regulated for c in touched):
        return _result("regulations_addressed", [])
    sect = f.regulatory_scope
    m = re.search(r"Regions in scope:\s*(.+)", sect, re.I)
    if not m:
        return _result("regulations_addressed",
                       ["touches regulated data but '## Regulatory scope' has no 'Regions in scope:' line"])
    regions = [r.strip() for r in m.group(1).split(",") if r.strip()]
    known = {r["id"] for r in scope.get("regions", [])}
    regs = {r["id"]: r for r in scope.get("regulations", [])}
    res = {r["id"]: r for r in f.research}
    out = [f"region {r} is not declared in scope.yaml" for r in regions if r not in known]
    dm = re.search(r"Deferred regions:\s*(.+)", sect, re.I)
    deferred = {r.strip() for r in dm.group(1).split(",") if r.strip()} if dm else set()
    have = {d.get("region") for d in f.decisions if d.get("status") == "deferred"}
    out += [f"{r}: listed under Deferred regions but no deferred decision carries region: {r}"
            for r in sorted(deferred - have)]
    cited = set(ID_RE.findall(sect))
    for rid in sorted(cited):
        if rid.startswith("REG-") and rid in regs and regs[rid]["status"] != "verified":
            out.append(f"{rid}: register entry is unverified; confirm with its owner or cite researched evidence")
        if rid.startswith("RES-") and rid not in res:
            out.append(f"{rid}: not found in research.md")
    for region in [r for r in regions if r in known and r not in deferred]:
        ok = any((i in regs and regs[i]["region"] == region and regs[i]["status"] == "verified")
                 or (i in res and res[i].get("region") == region) for i in cited)
        if not ok:
            out.append(f"{region}: no verified REG-.. or confirmed RES-.. cited; cite one, or list the region "
                       "under 'Deferred regions:' with a deferred decision that has region: " + region)
    return _result("regulations_addressed", out)


def evidence_recorded(f: Feature, ctx: Context, app: Path | None) -> dict:
    out = []
    settled = {d.get("id") for d in f.decisions if d.get("status") == "settled"}
    ids = {r.get("id") for r in f.research}
    if f.research and _option(f, "OPT-RESEARCH") != "requested":
        out.append("research.md has entries but there is no settled OPT-RESEARCH decision with answer "
                   "'requested' (the owner asked for research, or said yes when you offered it)")
    for r in f.research:
        rid = r.get("id", "?")
        for k in ("id", "topic", "source", "retrieved", "summary"):
            if not r.get(k):
                out.append(f"{rid}: research entry missing '{k}'")
        if r.get("confirmed_by") not in settled:
            out.append(f"{rid}: not confirmed by a settled decision (confirmed_by)")
    for d in f.decisions:
        if d.get("provenance") in EVIDENCED:
            ev = d.get("evidence") or []
            if not ev:
                out.append(f"{d.get('id')}: provenance {d['provenance']} needs an 'evidence' list")
            out += [f"{d.get('id')}: evidence {e} not in research.md" for e in ev
                    if d["provenance"] == "researched-and-confirmed" and e not in ids]
    return _result("evidence_recorded", out)


REGISTRY.update({fn.__name__: fn for fn in (
    no_assumptions, dependencies_assessed, regulations_addressed, evidence_recorded)})
