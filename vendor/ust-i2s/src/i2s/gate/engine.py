"""The clarity gate: deterministic checks, then N judge runs per check, median taken."""
from __future__ import annotations

import statistics
import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timezone
from importlib import resources
from pathlib import Path

import yaml

from i2s.context import Context
from i2s.feature import Feature
from i2s.gate import checks as det
from i2s.gate.judge import CopilotJudge, Judge
from i2s import scorecard


def load_rubric(path: str | Path | None = None) -> dict:
    if path:
        return yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    text = resources.files("i2s.gate").joinpath("rubric.yaml").read_text(encoding="utf-8")
    return yaml.safe_load(text)


def code_evidence(feature: Feature, ctx: Context, app_repo: Path | None) -> dict[str, str]:
    if app_repo is None:
        return {}
    root = app_repo.resolve()
    files: dict[str, str] = {}
    supported = {".py", ".js", ".jsx", ".ts", ".tsx", ".sql", ".go", ".java", ".cs",
                 ".rb", ".json", ".yaml", ".yml", ".proto", ".graphql", ".md",
                 ".c", ".h", ".cpp", ".hpp", ".rs", ".kt", ".swift", ".sh", ".ps1", ".tf"}
    size = 0
    for cid in det._touched(feature):
        component = ctx.component(cid)
        if component.get("external"):
            continue
        base = root / component["repo"] if component.get("repo") else root
        for path in component.get("paths", []):
            target = (base / path).resolve()
            if not target.is_relative_to(root):
                raise ValueError(f"{cid}: component path escapes the application checkout")
            for source in sorted(target.rglob("*")) if target.is_dir() else [target]:
                if not source.is_file() or source.suffix.lower() not in supported:
                    continue
                if not source.resolve().is_relative_to(root):
                    raise ValueError(f"{cid}: evidence symlink escapes the application checkout")
                key = source.relative_to(root).as_posix()
                if key in files:
                    continue
                text = source.read_text(encoding="utf-8").replace("\r\n", "\n")
                size += len(text)
                if size > 120_000:
                    raise ValueError("application evidence exceeds 120000 characters; narrow component paths "
                                     "before judging rather than silently truncating evidence")
                files[key] = text
    return files


def _judge_all(judge: Judge, jobs: int, cells: list[dict], runs: int) -> list[int]:
    """Every (cell, run) judge call, in cell order; overlapped when jobs > 1, same results either way."""
    def call(cell: dict) -> int:
        return judge.score(cell["name"], cell["spec"], cell["assessed"], cell["signals"])

    work = [cell for cell in cells for _ in range(runs)]
    if jobs <= 1:
        return [call(cell) for cell in work]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(call, cell) for cell in work]
        try:
            return [future.result() for future in futures]
        except Exception:
            for future in futures:
                future.cancel()
            raise


def run_gate(feature: Feature, ctx: Context, judge: Judge, rubric: dict | None = None,
             app_repo: Path | None = None, surface: str = "unknown",
             entry_point: str = "approved-requirement", spec_format: str = "spec-kit",
             jobs: int = 1) -> dict:
    if type(jobs) is not int or not 1 <= jobs <= 8:
        raise ValueError("jobs must be an integer between 1 and 8")
    rubric = rubric or load_rubric()
    g = rubric["gate"]
    scores: dict[str, int] = {}
    det_failures: list[dict] = []
    gaps: list[dict] = []
    evidence = code_evidence(feature, ctx, app_repo)
    judge.context = json.dumps({
        "glossary": ctx.glossary, "components": ctx.components, "scope": ctx.scope,
        "standards": {p.name: p.read_text(encoding="utf-8")
                      for p in sorted((ctx.root / "standards").glob("*.md"))},
        "application_sources": evidence,
    }, default=str)

    cells = []
    for requirement in feature.requirements or [None]:
        assessed = replace(feature, requirements=[requirement]) if requirement else feature
        for name, spec in rubric["checks"].items():
            # Dependency coverage remains feature-wide, including all touched components.
            signals = det.run_checks(spec.get("deterministic", []), assessed, ctx, app_repo)
            for signal in signals:
                if signal["name"] == "dependencies_assessed":
                    signal.update(det.dependencies_assessed(feature, ctx, app_repo))
            cells.append({"requirement": requirement, "assessed": assessed, "name": name,
                          "spec": spec, "signals": signals})
    judged = _judge_all(judge, jobs, cells, g["judge_runs"])

    requirement_scores = []
    position = 0
    for requirement in feature.requirements or [None]:
        req_scores, raw_scores = {}, {}
        for _ in rubric["checks"]:
            cell = cells[position]
            name, spec, signals = cell["name"], cell["spec"], cell["signals"]
            failed = [s for s in signals if not s["pass"]]
            raw = judged[position * g["judge_runs"]:(position + 1) * g["judge_runs"]]
            position += 1
            if any(type(value) is not int or not 1 <= value <= 5 for value in raw):
                raise ValueError(f"judge returned invalid scores for {name}: {raw}")
            score = int(statistics.median(raw))
            if failed:
                score = min(score, g["deterministic_cap"])
            req_scores[name], raw_scores[name] = score, raw
            scores[name] = min(scores.get(name, 5), score)
            det_failures += [{"requirement": requirement.id if requirement else "",
                             "check": name, "name": s["name"], "failures": s["failures"]}
                            for s in failed]
            if score < g["check_min"]:
                gaps.append({
                    "requirement": requirement.id if requirement else "",
                    "check": name, "score": score, "question": spec["question"],
                    "reasons": [f for s in failed for f in s["failures"]]
                               or ["judge scored below the minimum without a deterministic failure"],
                })
        requirement_scores.append({
            "id": requirement.id if requirement else "", "scores": req_scores,
            "raw_scores": raw_scores, "total": sum(req_scores.values()),
            "passed": sum(req_scores.values()) >= g["total_min"]
                      and all(v >= g["check_min"] for v in req_scores.values()),
        })

    total = sum(scores.values())
    passed = total >= g["total_min"] and all(v >= g["check_min"] for v in scores.values())
    readiness_gaps = []
    if judge.provider == "mock":
        readiness_gaps.append("mock judge: offline demonstration only")
    if app_repo is None:
        readiness_gaps.append("application code paths were not verified (--app-repo required)")
    elif not evidence:
        readiness_gaps.append("no supported application source files were available for judging")
    if any("not-assessed" in row for row in feature.dependency_impact.splitlines()):
        readiness_gaps.append("dependency discovery was not assessed")
    if any(d.get("status") == "deferred" and d.get("region") for d in feature.decisions):
        readiness_gaps.append("regulatory scope has deferred regions")
    session = feature.path / "session.json"
    intent_recorded_at = json.loads(session.read_text(encoding="utf-8")).get("intent_recorded_at") \
        if session.is_file() else None
    return {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "surface": surface,
        "spec_format": spec_format,
        "entry_point": entry_point,
        "judge": {"provider": judge.provider, "model": judge.model, "version": judge.version,
                  **({"protocol": CopilotJudge.PROTOCOL} if judge.provider == "copilot" else {})},
        "scores": scores,
        "total": total,
        "passed": passed,
        "ready_for_build": passed and not readiness_gaps,
        "readiness_gaps": readiness_gaps,
        "requirements": requirement_scores,
        "fingerprint": scorecard.fingerprint(feature.path),
        "context_fingerprint": scorecard.context_fingerprint(ctx.root),
        "rubric_fingerprint": scorecard.digest(rubric),
        "application_fingerprint": scorecard.digest(evidence) if app_repo is not None else None,
        "intent_recorded_at": intent_recorded_at,
        "interview_rounds": feature.rounds,
        "deterministic_failures": det_failures,
        "gaps": gaps,
    }
