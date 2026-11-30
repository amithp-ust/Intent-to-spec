# Experiment: Intent-to-Spec with and without Genome context (arm B: with pinned Genome context)

This branch is **arm B**: the same owner brief, checklist, accelerator, context snapshot and gate settings as arm A
(baseline, branch `exp/cancel-refund-baseline`), plus a pinned Genome snapshot in `genome-context/`.
The comparison is in [RESULTS.md](RESULTS.md).

## Fixed inputs (identical in both arms)

- Intent, verbatim: *"I want a policyholder to cancel their policy mid-term and receive the correct refund of unused premium, with the cancellation visible in the customer portal. Use synthetic data only."*
- [owner-brief.md](owner-brief.md) and [checklist.md](checklist.md), written before either arm was run.
- Accelerator `2783fc0`, context `amithp-ust/shield-context@1d02d78`, judge `copilot/claude-sonnet-5.5` via Copilot CLI 1.0.105.

## What differs in arm B

- `genome-context/insurance-1.0/`: read-only snapshot of the Genome "Insurance" domain (35 nodes, 114 entries), fetched with the GET calls listed in its manifest.
- `AGENTS.md` gains a rule for using it: Genome items prompt questions, the owner decides, a regulatory source is only a lead.
- The interview adds seven decisions that cite Genome entries, one added criterion in REQ-003, and a `## Genome items considered` section.

## First pass result (arm B)

Total 22/35, clarity gate failed, not build-ready. Arm A scored 20/35; the difference is within judge noise.
Raw log: [harness/B-gate-run1.log](harness/B-gate-run1.log). `spec.md`, `plan.md` and `tasks.md` are not written while the gate has failed.

## Harness notes

Application evidence came from local clean checkouts (`--app-repo`). [harness/i2s_gate.py](harness/i2s_gate.py) runs the unchanged `i2s` CLI with two tweaks: it tolerates a Windows temp-folder cleanup race and retries a judge call when the Copilot CLI cannot reach its model catalog. Prompts, scoring and the one-time-token protocol are untouched.
