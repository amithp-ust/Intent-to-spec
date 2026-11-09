"""i2s command line. Exit codes: 0 ok, 1 failed check or gate, 2 refused (policy, usage, missing input)."""
from __future__ import annotations

import argparse
import json
import sys
import math
import time
from pathlib import Path

from i2s import __version__, calibrate as calib, metrics, scaffold, scorecard, vendoring
from i2s.adapters import copilot
from i2s.context import check_context, load_context
from i2s.feature import load_feature
from i2s.gate.engine import load_rubric, run_gate
from i2s.gate.judge import JudgeUnavailable, get_judge
from i2s import publish
from i2s.profile import Check, all_ok, doctor, find_profile, load_profile
from i2s.repository import valid_name
from i2s import context_snapshot


def _print_checks(checks) -> None:
    for c in checks:
        print(f"{'PASS' if c.ok else 'FAIL'}  {c.name}: {c.detail}")


def _profile(args) -> dict:
    ctx = getattr(args, "context", None) or getattr(args, "root", None)
    return load_profile(find_profile(args.profile, ctx))


def _checked_judge(profile: dict, *, deadline: float | None = None):
    """The approved judge, proven to work end to end before any scoring starts."""
    judge = get_judge(profile["judge"], deadline=deadline)
    if hasattr(judge, "selftest"):
        judge.selftest()
    return judge


def _live_judge_check(profile: dict, policy_ok: bool) -> Check:
    if not policy_ok:
        return Check("judge-live-canary", False, "not run: model policy checks failed")
    try:
        judge = get_judge(profile["judge"])
        if not hasattr(judge, "selftest"):
            return Check("judge-live-canary", True, f"{judge.provider}: no live endpoint to test")
        judge.selftest()
    except JudgeUnavailable as exc:
        return Check("judge-live-canary", False, str(exc))
    return Check("judge-live-canary", True, "one call through the exact scoring path succeeded")


def cmd_doctor(args) -> int:
    profile = _profile(args)
    checks = doctor(profile, args.root, args.scope, args.context or args.root)
    if args.live_judge:
        checks.append(_live_judge_check(profile, all_ok(checks)))
    _print_checks(checks)
    return 0 if all_ok(checks) else 1


def cmd_gate_run(args) -> int:
    if not math.isfinite(args.timeout) or not 0 < args.timeout <= 600:
        raise ValueError("--timeout must be > 0 and <= 600 seconds")
    deadline = time.monotonic() + args.timeout
    profile = _profile(args)
    if not 1 <= args.workers <= 8:
        print("refused: --workers/--jobs must be between 1 and 8", file=sys.stderr)
        return 2
    checks = doctor(profile, scope="gate")
    if not all_ok(checks):
        _print_checks([c for c in checks if not c.ok])
        print("refused: model policy checks failed; the gate does not run.", file=sys.stderr)
        return 2
    problems = check_context(args.context)
    if problems:
        print("refused: context validation failed: " + "; ".join(problems), file=sys.stderr)
        return 2
    feature_dir = Path(args.feature)
    if not (feature_dir / "interview.md").exists():
        print(f"refused: {feature_dir}/interview.md not found", file=sys.stderr)
        return 2
    try:
        print(f"Starting independent judge: {profile['judge']['provider']}/"
              f"{profile['judge']['model']} (validating CLI/provider)", file=sys.stderr, flush=True)
        judge = _checked_judge(profile, deadline=deadline)
    except JudgeUnavailable as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    context = load_context(args.context)
    run = run_gate(
        load_feature(feature_dir), context, judge,
        rubric=load_rubric(args.rubric),
        app_repo=Path(args.app_repo) if args.app_repo else None,
        surface=args.surface or profile["surfaces"][0],
        entry_point=args.entry_point or profile.get("entry_point", "approved-requirement"),
        workers=args.workers, timeout=args.timeout,
        progress=lambda message: print(message, file=sys.stderr, flush=True),
        scoring_mode=args.scoring_mode,
    )
    run["profile_fingerprint"] = scorecard.digest(profile)
    if profile["judge"]["provider"] == "copilot":
        run["judge"]["cli_version"] = profile["judge"]["cli_version"]
        run["judge"]["model_version_exception"] = True
    run = scorecard.append(feature_dir, run)
    if args.json:
        print(json.dumps(run, indent=2))
    else:
        rubric = load_rubric(args.rubric)
        print(f"\nEvaluation run {run['run']} | {run['judge']['provider']}/{run['judge']['model']}")
        print("| Check | Score / 5 | Result |")
        print("|---|---:|---|")
        for name, value in run["scores"].items():
            print(f"| {name} | {value} | {'PASS' if value >= rubric['gate']['check_min'] else 'FAIL'} |")
        print(f"\nTotal: {run['total']}/{len(run['scores']) * 5} | "
              f"Clarity gate: {'PASSED' if run['passed'] else 'FAILED'} | "
              f"Build-ready: {'YES' if run['ready_for_build'] else 'NO'}")
        print(f"Runtime: {run['runtime']['elapsed_seconds']}s; "
              f"{run['runtime']['judge_calls']} judge calls / {run['runtime']['score_count']} scores; "
              f"{run['runtime']['workers']} workers; {run['runtime']['scoring_mode']} mode")
        print("\n| Requirement | Total | Result |")
        print("|---|---:|---|")
        for requirement in run["requirements"]:
            print(f"| {requirement['id'] or '(feature)'} | {requirement['total']} | "
                  f"{'PASS' if requirement['passed'] else 'FAIL'} |")
        if not run["ready_for_build"]:
            print("NOT BUILD-READY: " + "; ".join(run["readiness_gaps"] or ["clarity gate failed"]))
        for g in run["gaps"]:
            print(f"gap [{g['requirement'] or 'feature'}/{g['check']}] "
                  f"scored {g['score']}: {g['question']}")
            for r in g["reasons"]:
                print(f"    - {r}")
    return 0 if run["passed"] else 1


def cmd_gate_status(args) -> int:
    folders = sorted(p.parent for p in Path(args.path).glob("*/" + scorecard.NAME)) if args.all \
        else [Path(args.path)]
    if args.all:
        # A feature folder with a spec but no scorecard has never been gated.
        folders = sorted({*folders, *(p for p in Path(args.path).iterdir()
                                      if p.is_dir() and any((p / name).exists()
                                                           for name in scorecard.ARTIFACTS))})
    profile = load_profile(args.profile) if args.profile else None
    bad = [f for f in folders if not scorecard.latest_passing(
        f, context_dir=args.context, profile=profile, require_build_ready=args.require_build_ready,
        app_repo=args.app_repo)]
    for f in folders:
        print(f"{'FAIL' if f in bad else 'PASS'}  {f.name}")
    return 1 if bad or not folders else 0


def cmd_context_check(args) -> int:
    problems = check_context(args.path)
    for p in problems:
        print(f"FAIL  {p}")
    print("context valid" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_context_snapshot(args) -> int:
    snapshot = context_snapshot.resolve(args.repository, args.ref)
    context_snapshot.record(snapshot, args.out)
    print(json.dumps(snapshot, indent=2))
    return 0


def cmd_context_repositories(args) -> int:
    problems = check_context(args.path)
    if problems:
        raise ValueError("context validation failed: " + "; ".join(problems))
    owner = load_profile(find_profile(args.profile, args.path))["specs_repo"].split("/")[0]
    repositories = set()
    for component in load_context(args.path).components:
        if component.get("external"):
            continue
        name = component.get("repo")
        if not isinstance(name, str) or not valid_name(f"{owner}/{name}"):
            raise ValueError(f"{component['id']}: each internal component needs a repository basename")
        repositories.add(f"{owner}/{name}")
    for repository in sorted(repositories):
        print(repository)
    return 0


def cmd_new(args) -> int:
    print(scaffold.new_feature(args.specs, args.slug, intent=args.intent))
    return 0


def cmd_bootstrap(args) -> int:
    profile = _profile(args)
    for rel in scaffold.bootstrap(profile, args.root, args.accelerator_ref, vendored=args.vendored):
        print(f"wrote {rel}")
    tool = f"{args.vendored}/speckit" if args.vendored else "<accelerator>/speckit"
    print("Next: initialize the project with your pinned Spec Kit version, then "
          f"`specify extension add --dev {tool}/extension-ust-i2s` and "
          f"`specify preset add --dev {tool}/preset-ust-i2s`; see README. "
          "Bootstrap does not claim that Spec Kit is installed.")
    return 0


def cmd_vendor_create(args) -> int:
    manifest = vendoring.create(args.source, args.dest, args.path, args.commit)
    print(f"vendored {len(manifest['files'])} files from {manifest['source_commit']} into "
          f"{Path(args.dest) / vendoring.safe_relative(args.path)}")
    print(f"WARNING: {vendoring.NOTICE}")
    return 0


def cmd_vendor_verify(args) -> int:
    manifest = vendoring.verify(args.path)
    print(f"vendored accelerator matches its manifest ({len(manifest['files'])} files, "
          f"source commit {manifest['source_commit']})")
    return 0


def cmd_render(args) -> int:
    if args.org_agent:
        if args.check:
            stale = copilot.drift_org(args.org_agent)
            for x in stale:
                print(f"FAIL  {x} differs from the method source")
            return 1 if stale else 0
        for rel in copilot.install_org(args.org_agent):
            print(f"wrote {Path(args.org_agent) / rel}")
        return 0
    if args.check:
        stale = copilot.drift(args.root)
        for s in stale:
            print(f"FAIL  {s} differs from the method source")
        return 1 if stale else 0
    for rel in copilot.install(args.root):
        print(f"wrote {rel}")
    return 0


def cmd_init_context(args) -> int:
    for rel in scaffold.init_context(args.dest):
        print(f"wrote {rel}")
    return 0


def cmd_constitution(args) -> int:
    text = scaffold.constitution(args.context)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


def cmd_metrics(args) -> int:
    print(f"wrote {metrics.write_csv(args.specs, args.out)} row(s) to {args.out}")
    return 0


def cmd_calibrate(args) -> int:
    profile = _profile(args)
    checks = doctor(profile, scope="gate")
    if not all_ok(checks):
        _print_checks(checks)
        return 2
    report = calib.calibrate(args.manifest, load_context(args.context), _checked_judge(profile))
    print(json.dumps(report, indent=2))
    return 0


def cmd_spec_template(args) -> int:
    print(publish.template())
    return 0


def cmd_spec_publish(args) -> int:
    try:
        files = publish.publish(args.feature, load_context(args.context), args.repos_root,
                                args.specs_root, dry_run=args.dry_run,
                                allow_demo=args.allow_demo, profile=_profile(args))
    except (PermissionError, FileNotFoundError, ValueError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    for f in files:
        print(("[dry run] " if args.dry_run else "wrote ") + f)
    return 0


def cmd_handoff(args) -> int:
    try:
        issues = copilot.handoff(args.feature, args.repo, execute=args.execute,
                                 repo_root=args.repo_root, ref=args.ref,
                                 allow_demo=args.allow_demo, context_dir=args.context,
                                 profile=_profile(args) if args.context or args.profile else None,
                                 assign=not args.no_assign)
    except (PermissionError, FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    for i in issues:
        if "url" in i:
            print("created " + i["url"])
        else:
            rule = "-" * 72
            print(f"[dry run] would create in {i['repository']}: {i['title']}\n{rule}\n{i['body']}\n{rule}")
    if args.execute:
        print("Verify each issue in GitHub and confirm an actual Copilot coding-agent session starts. "
              "Issue creation or assignment alone does not prove execution; use the issue sidebar if needed.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="i2s", description="Intent-to-Spec accelerator")
    p.add_argument("--version", action="version", version=f"i2s {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **kw):
        sp = sub.add_parser(name, **kw)
        sp.set_defaults(fn=fn)
        return sp

    def with_profile(sp):
        sp.add_argument("--profile", default=None,
                        help="default: $I2S_PROFILE, ./i2s.profile.yaml, or the context repo's profile")
        return sp

    d = with_profile(add("doctor", cmd_doctor, help="check profile, model policy and installation"))
    d.add_argument("--root", default=".")
    d.add_argument("--context", default=None, help="context repo dir (default: --root)")
    d.add_argument("--scope", choices=["gate", "session", "full"], default="full",
                   help="session: policy plus context validity (org-level agent); full also checks adapter files")
    d.add_argument("--live-judge", action="store_true",
                   help="also make one real call through the judge's scoring path (approved models only)")

    g = add("gate", None, help="clarity gate")
    gs = g.add_subparsers(dest="gate_cmd", required=True)
    gr = with_profile(gs.add_parser("run", help="score a feature folder"))
    gr.set_defaults(fn=cmd_gate_run)
    gr.add_argument("feature")
    gr.add_argument("--context", default=".")
    gr.add_argument("--app-repo")
    gr.add_argument("--surface")
    gr.add_argument("--entry-point", choices=["unvetted-idea", "approved-requirement"])
    gr.add_argument("--rubric")
    gr.add_argument("--json", action="store_true")
    gr.add_argument("--workers", "--jobs", type=int, default=4,
                    help="independent concurrent judge calls (1-8, default: 4; use 1 for sequential)")
    gr.add_argument("--timeout", type=float, default=600,
                    help="evaluation deadline in seconds, > 0 and <= 600 (default: 600)")
    gr.add_argument("--scoring-mode", choices=["rubric", "single-check"], default="rubric",
                    help="Copilot: full rubric per isolated sample (default), or separate calls per check")
    st = gs.add_parser("status", help="exit 0 only if the latest run passed")
    st.set_defaults(fn=cmd_gate_status)
    st.add_argument("path")
    st.add_argument("--all", action="store_true", help="path is a specs dir; check every feature")
    st.add_argument("--context", help="recheck context against the approved snapshot")
    st.add_argument("--profile", help="recheck model policy against the approved snapshot")
    st.add_argument("--app-repo", help="recheck source evidence (also requires --context)")
    st.add_argument("--require-build-ready", action="store_true",
                    help="reject demo, unverified code and deferred dependency/regulatory scope")

    c = add("context", None, help="context repo tools")
    cs = c.add_subparsers(dest="ctx_cmd", required=True)
    snap = cs.add_parser("snapshot", help="resolve default-branch context to one immutable SHA")
    snap.set_defaults(fn=cmd_context_snapshot)
    snap.add_argument("--repository", required=True, help="authoritative client context owner/repo")
    snap.add_argument("--ref", default="", help="optional full SHA override for approved replay")
    snap.add_argument("--out", required=True, help="write the resolved snapshot JSON")
    cc = cs.add_parser("check", help="validate glossary and component map")
    cc.set_defaults(fn=cmd_context_check)
    cc.add_argument("path", nargs="?", default=".")
    cr = with_profile(cs.add_parser("repositories", help="list client application repos for read-only checkouts"))
    cr.set_defaults(fn=cmd_context_repositories)
    cr.add_argument("path", nargs="?", default=".")

    sp_ = add("spec", None, help="spec helpers")
    sps = sp_.add_subparsers(dest="spec_cmd", required=True)
    stp = sps.add_parser("template", help="print the spec template")
    stp.set_defaults(fn=cmd_spec_template)
    spp = with_profile(sps.add_parser("publish", help="finalize the gated package in the canonical specs repo"))
    spp.set_defaults(fn=cmd_spec_publish)
    spp.add_argument("feature")
    spp.add_argument("--context", required=True, help="context repo (component map names each component's repo)")
    spp.add_argument("--repos-root", required=True, help="folder holding a clone of every repository involved")
    spp.add_argument("--specs-root", required=True, help="checkout of the profile's dedicated specs_repo")
    spp.add_argument("--dry-run", action="store_true")
    spp.add_argument("--allow-demo", action="store_true", help="publish a clearly marked non-build-ready demo")

    n = add("new", cmd_new, help="create specs/NNN-slug with an interview skeleton")
    n.add_argument("slug")
    n.add_argument("--intent", help="record verbatim intent and its timestamp when starting the session")
    n.add_argument("--specs", default="specs", help="feature folders inside the client specs checkout")

    b = with_profile(add("bootstrap", cmd_bootstrap, help="install the adapters the profile names"))
    b.add_argument("--root", default=".")
    b.add_argument("--accelerator-ref", help="full immutable accelerator commit SHA (CI checks out the private repo)")
    b.add_argument("--vendored", nargs="?", const=vendoring.DEFAULT_PATH, metavar="PATH",
                   help=f"install CI from a committed copy made by `i2s vendor create` (default {vendoring.DEFAULT_PATH}); "
                        "needs no accelerator token")

    v = add("vendor", None, help="commit a copy of the accelerator into a private client specs repository")
    vs = v.add_subparsers(dest="vendor_cmd", required=True)
    vc = vs.add_parser("create", help="copy a committed accelerator tree and write its hash manifest")
    vc.set_defaults(fn=cmd_vendor_create)
    vc.add_argument("--source", required=True, help="accelerator git checkout")
    vc.add_argument("--dest", default=".", help="client specs checkout (default: current directory)")
    vc.add_argument("--path", default=vendoring.DEFAULT_PATH)
    vc.add_argument("--commit", default="HEAD", help="accelerator commit to copy (default HEAD)")
    vv = vs.add_parser("verify", help="fail if the vendored copy differs from its manifest")
    vv.set_defaults(fn=cmd_vendor_verify)
    vv.add_argument("path", nargs="?", default=vendoring.DEFAULT_PATH)

    r = add("render", cmd_render, help="render the method into the Copilot files")
    r.add_argument("--root", default=".")
    r.add_argument("--check", action="store_true", help="fail if files differ from the source")
    r.add_argument("--org-agent", metavar="DIR",
                   help="write one self-contained agent to DIR/agents/ (a .github-private checkout for org-wide use, "
                        "or .github for a single repository)")

    ic = add("init-context", cmd_init_context, help="create a starter context repo")
    ic.add_argument("dest")

    co = add("constitution", cmd_constitution, help="generate a constitution from standards")
    co.add_argument("context", nargs="?", default=".")
    co.add_argument("--out")

    m = add("metrics", cmd_metrics, help="aggregate scorecards into a CSV")
    m.add_argument("specs", nargs="?", default="specs")
    m.add_argument("--out", default="metrics/requirements.csv")

    ca = with_profile(add("calibrate", cmd_calibrate, help="agreement between judge and SME scores"))
    ca.add_argument("manifest")
    ca.add_argument("--context", default=".")

    h = with_profile(add("handoff", cmd_handoff, help="open one issue per task group for the Copilot coding agent"))
    h.add_argument("feature")
    h.add_argument("--repo", required=True, help="owner/name of the implementation application repository")
    h.add_argument("--execute", action="store_true", help="create the issues (default is a dry run that prints them)")
    h.add_argument("--no-assign", action="store_true",
                   help="create issues without assigning Copilot, so a person assigns it in the GitHub UI")
    h.add_argument("--specs-root", "--repo-root", dest="repo_root",
                   help="canonical specs checkout root (otherwise discovered using git)")
    h.add_argument("--ref", help="reviewed specs commit SHA (immutable SHA required for --execute)")
    h.add_argument("--allow-demo", action="store_true", help="dry-run demonstration only; never execute")
    h.add_argument("--context", help="current context checkout; required for handoff routing")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (FileNotFoundError, ValueError, FileExistsError, NotImplementedError, JudgeUnavailable) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
