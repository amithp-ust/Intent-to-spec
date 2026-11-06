"""Aggregate every scorecard.json under a specs directory into one CSV row per requirement run."""
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from i2s import scorecard

CHECKS = ["clarity", "unambiguous", "complete", "correct", "feasible", "testable", "traceable"]
COLUMNS = ["feature", "requirement", "granularity", "run", "timestamp", "surface", "entry_point", "judge_model", "total",
           *CHECKS, "passed", "first_pass_total", "gate_total", "interview_rounds",
           "minutes_to_gate_pass", "spec_defects", "review_rounds"]


def _ts(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def rows(specs_dir: str | Path) -> list[dict]:
    out = []
    for card_path in sorted(Path(specs_dir).glob("*/" + scorecard.NAME)):
        card = scorecard.load(card_path.parent)
        publication = card.get("publication")
        if publication and publication.get("repository") != publication.get("canonical_repo"):
            continue
        runs = card["runs"]
        if not runs:
            continue
        histories: dict[str, list[tuple[dict, dict]]] = {}
        for r in runs:
            for requirement in r.get("requirements", [{"id": "", "scores": r["scores"],
                                                       "total": r["total"], "passed": r["passed"]}]):
                histories.setdefault(requirement["id"], []).append((r, requirement))
        for rid, history in histories.items():
            first = history[0][1]
            gate = next(((r, req) for r, req in history if r["passed"] and req["passed"]), None)
            started = history[0][0].get("intent_recorded_at")
            mins = round((_ts(gate[0]["timestamp"]) - _ts(started)).total_seconds() / 60, 1) \
                if gate and started else ""
            for r, requirement in history:
                out.append({
                    "feature": card["feature"], "requirement": rid,
                    "granularity": "requirement" if rid else "legacy-feature",
                    "run": r["run"], "timestamp": r["timestamp"],
                    "surface": r.get("surface", ""), "entry_point": r.get("entry_point", ""),
                    "judge_model": r.get("judge", {}).get("model", ""), "total": requirement["total"],
                    **{c: requirement["scores"].get(c, "") for c in CHECKS},
                    "passed": requirement["passed"], "first_pass_total": first["total"],
                    "gate_total": gate[1]["total"] if gate else "",
                    "interview_rounds": r.get("interview_rounds", ""),
                    "minutes_to_gate_pass": mins,
                    "spec_defects": "", "review_rounds": "",
                })
    return out


def write_csv(specs_dir: str | Path, dest: str | Path) -> int:
    data = rows(specs_dir)
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(data)
    return len(data)
