"""Calibration: agreement between the gate's scores and client SME scores, per check.

Manifest (yaml):
  cases:
    - feature: path/to/feature-folder
      sme: [{clarity: 5, ...}, {clarity: 4, ...}]   # one dict per SME, scored independently
"""
from __future__ import annotations

from pathlib import Path

import yaml

from i2s.context import Context
from i2s.feature import load_feature
from i2s.gate.engine import load_rubric, run_gate
from i2s.gate.judge import Judge

TOLERANCE = 1  # scores within one point count as agreeing


def _agree(a: list[int], b: list[int]) -> float:
    pairs = list(zip(a, b))
    return round(sum(abs(x - y) <= TOLERANCE for x, y in pairs) / len(pairs), 2) if pairs else 0.0


def calibrate(manifest: str | Path, ctx: Context, judge: Judge) -> dict:
    manifest = Path(manifest)
    cases = (yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}).get("cases", [])
    checks = list(load_rubric()["checks"])
    judge_s = {c: [] for c in checks}
    sme_mean = {c: [] for c in checks}
    sme_a = {c: [] for c in checks}
    sme_b = {c: [] for c in checks}
    for case in cases:
        feature = load_feature(manifest.parent / case["feature"])
        scores = run_gate(feature, ctx, judge)["scores"]
        smes = case["sme"]
        for c in checks:
            judge_s[c].append(scores[c])
            sme_mean[c].append(round(sum(s[c] for s in smes) / len(smes)))
            if len(smes) >= 2:
                sme_a[c].append(smes[0][c])
                sme_b[c].append(smes[1][c])
    return {
        "cases": len(cases), "tolerance": TOLERANCE,
        "judge_vs_sme": {c: _agree(judge_s[c], sme_mean[c]) for c in checks},
        "sme_vs_sme": {c: _agree(sme_a[c], sme_b[c]) for c in checks},
    }
