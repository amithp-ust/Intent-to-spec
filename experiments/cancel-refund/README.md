# Experiment: Intent-to-Spec with and without Genome context (arm A: baseline, no Genome)

Question: does adding Genome domain context improve what Intent-to-Spec produces for the same intent?

This pull request is **arm A, the baseline**. Arm B uses the identical owner brief, checklist and settings and
adds a pinned Genome snapshot. Compare the two pull requests.

## Fixed inputs (identical in both arms)

- Intent, verbatim: *"I want a policyholder to cancel their policy mid-term and receive the correct refund of unused premium, with the cancellation visible in the customer portal. Use synthetic data only."*
- [owner-brief.md](owner-brief.md): the simulated owner's positions; anything not covered is deferred to a named team.
- [checklist.md](checklist.md): the ten scoring items, written before either arm was run.
- Accelerator `2783fc0`, context `amithp-ust/shield-context@1d02d78`, judge `copilot/claude-sonnet-5.5` via Copilot CLI 1.0.105.
- Owner decisions: research declined, discovery requested, region US deferred to Compliance.

## How this arm was produced

1. The interviewer is an AI agent following the accelerator's interview, discovery and context skills. The owner is simulated from the brief, so answers are reproducible. Real owners may answer differently.
2. Discovery read the policy, billing, portal, claims and fraud scoring code and contracts in the local Shield checkouts.
3. `i2s gate run` scored the interview draft once (first pass). No fix round was run, in either arm, so the comparison is first pass against first pass.

## Result of the first pass (arm A)

Total 20/35, **clarity gate FAILED, not build-ready**.
clarity 4, unambiguous 3, complete 3, correct 2, feasible 4, testable 2, traceable 2.
Named gaps: three unresolved glossary terms (cancellation, refund, earned premium) cap `correct`; REQ-010 cites no glossary ID; the judge flagged unambiguous, complete and testable below 4 on several requirements.
Raw log: [harness/A-gate-run1.log](harness/A-gate-run1.log).

Per the spec-writing skill, `spec.md`, `plan.md` and `tasks.md` are not written while the latest run has failed.

## Harness notes (so the run can be reproduced and judged fairly)

- **Application evidence** came from local, clean checkouts of the six Shield repositories (`--app-repo`), not from GitHub reads, because GitHub connections from the test machine were unreliable.
- **Launcher shim** [harness/i2s_gate.py](harness/i2s_gate.py) runs the unchanged `i2s` CLI with two tweaks: it tolerates a Windows temp-folder cleanup race, and it retries a judge call when the Copilot CLI cannot reach its model catalog. Prompts, scoring and the one-time-token protocol are untouched. About 21 earlier attempts failed on network errors or that race before this run completed.
- **Copilot CLI auto-update:** plain `copilot --version` reported an auto-updated 1.0.106 runtime while the npm package is 1.0.105; the runs used a wrapper that adds `--no-auto-update`.
- Unresolved glossary terms limit `correct` for both arms equally, so that check says little about Genome.
