"""The clarity gate: deterministic checks, then N judge runs per check, median taken."""
from __future__ import annotations

import statistics
import json
import time
import math
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timezone
from importlib import resources
from pathlib import Path

import yaml

from i2s.context import Context
from i2s.feature import Feature
from i2s.gate import checks as det
from i2s.gate.judge import CopilotJudge, Judge, JudgeUnavailable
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


def run_gate(feature: Feature, ctx: Context, judge: Judge, rubric: dict | None = None,
             app_repo: Path | None = None, surface: str = "unknown",
             entry_point: str = "approved-requirement", spec_format: str = "spec-kit",
             workers: int = 4, timeout: float = 600,
             progress: Callable[[str], None] | None = None,
             scoring_mode: str = "rubric", jobs: int | None = None) -> dict:
    if jobs is not None:
        workers = jobs
    if type(workers) is not int or not 1 <= workers <= 8:
        raise ValueError("judge workers/jobs must be an integer between 1 and 8")
    if not math.isfinite(timeout) or not 0 < timeout <= 600:
        raise ValueError("judge timeout must be > 0 and <= 600 seconds")
    if scoring_mode not in {"rubric", "single-check"}:
        raise ValueError("scoring mode must be rubric or single-check")
    started = time.monotonic()
    deadline = started + timeout
    original_deadline = judge.deadline if isinstance(judge, CopilotJudge) else None
    batched = isinstance(judge, CopilotJudge) and scoring_mode == "rubric"
    if original_deadline is not None:
        deadline = min(original_deadline, deadline)

    def report(message: str) -> None:
        if progress:
            progress(f"[{time.monotonic() - started:.1f}s] {message}")

    report("Preparing context and application evidence")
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

    assessments = []
    calls = []
    for requirement in feature.requirements or [None]:
        assessed = replace(feature, requirements=[requirement]) if requirement else feature
        signals_by_check = {}
        for name, spec in rubric["checks"].items():
            # Dependency coverage remains feature-wide, including all touched components.
            signals = det.run_checks(spec.get("deterministic", []), assessed, ctx, app_repo)
            for signal in signals:
                if signal["name"] == "dependencies_assessed":
                    signal.update(det.dependencies_assessed(feature, ctx, app_repo))
            signals_by_check[name] = signals
            if not batched:
                for sample in range(g["judge_runs"]):
                    calls.append((len(assessments), name, sample, spec, assessed, signals))
        if batched:
            for sample in range(g["judge_runs"]):
                calls.append((len(assessments), None, sample, rubric["checks"], assessed, signals_by_check))
        assessments.append((requirement, signals_by_check))

    results = {}
    report(f"Deterministic checks complete; judge {judge.provider}/{judge.model}; "
           f"{len(calls)} calls, {workers} workers, deadline {timeout:g}s")

    def score_job(job):
        index, name, sample, spec, assessed, signals = job
        label = f"{assessments[index][0].id if assessments[index][0] else 'feature'}/{name or 'rubric'}/{sample + 1}"
        if time.monotonic() >= deadline:
            raise JudgeUnavailable(f"{label}: evaluation deadline exceeded; no partial approval")
        try:
            if isinstance(judge, CopilotJudge) and batched:
                return judge.score_checks(spec, assessed, signals)
            value = judge.score(name, spec, assessed, signals)
        except JudgeUnavailable as exc:
            raise JudgeUnavailable(f"{label}: {exc}") from exc
        if type(value) is not int or not 1 <= value <= 5:
            raise ValueError(f"judge returned invalid score for {label}: {value}")
        return value

    pool = ThreadPoolExecutor(max_workers=workers)
    pending = {}
    completed = 0
    last_report = time.monotonic()
    try:
        if isinstance(judge, CopilotJudge):
            judge.deadline = deadline
        pending = {pool.submit(score_job, job): job for job in calls}
        while pending:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise JudgeUnavailable("judge evaluation deadline exceeded; no partial approval")
            done, _ = wait(pending, timeout=min(1, remaining), return_when=FIRST_COMPLETED)
            for future in done:
                index, name, sample, _, _, _ = pending.pop(future)
                values = future.result() if batched else {name: future.result()}
                for check, value in values.items():
                    results[index, check, sample] = value
                completed += 1
                requirement = assessments[index][0]
                report(f"{completed}/{len(calls)} ({100 * completed // len(calls)}%) complete: "
                       f"{requirement.id if requirement else 'feature'} / {name or 'rubric'} / "
                       f"sample {sample + 1}: " + ", ".join(f"{k}={v}" for k, v in values.items()))
            now = time.monotonic()
            if now - last_report >= 10:
                active = [f"{assessments[j[0]][0].id if assessments[j[0]][0] else 'feature'}"
                          f"/{j[1] or 'rubric'}/{j[2] + 1}" for f, j in pending.items() if f.running()]
                report(f"Waiting: {completed}/{len(calls)} complete; "
                       f"active: {', '.join(active)}; {max(0, deadline - now):.0f}s remaining")
                last_report = now
        if time.monotonic() >= deadline:
            raise JudgeUnavailable("judge evaluation deadline exceeded; no partial approval")
    finally:
        for future in pending:
            future.cancel()
        pool.shutdown(wait=True, cancel_futures=True)
        if isinstance(judge, CopilotJudge):
            judge.deadline = original_deadline

    report("Aggregating medians and build-readiness checks")
    requirement_scores = []
    for index, (requirement, signals_by_check) in enumerate(assessments):
        req_scores, raw_scores = {}, {}
        for name, spec in rubric["checks"].items():
            failed = [s for s in signals_by_check[name] if not s["pass"]]
            raw = [results[index, name, sample] for sample in range(g["judge_runs"])]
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
                  **({"protocol": judge.PROTOCOL} if isinstance(judge, CopilotJudge) else {})},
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
        "runtime": {"elapsed_seconds": round(time.monotonic() - started, 2),
                    "judge_calls": completed, "score_count": len(results),
                    "scoring_mode": "rubric" if batched else "single-check",
                    "workers": workers, "timeout_seconds": timeout},
        "deterministic_failures": det_failures,
        "gaps": gaps,
    }
