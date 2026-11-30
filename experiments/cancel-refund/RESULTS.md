# Results: Intent-to-Spec with and without Genome context

Same intent, owner brief, checklist, accelerator, context snapshot, judge and gate settings in both arms.
Arm A: no Genome (branch `exp/cancel-refund-baseline`). Arm B: pinned Genome "Insurance" snapshot (branch `exp/cancel-refund-genome`).
First pass only; no fix round in either arm. One run per arm.

## Gate scores (median of three judge samples, minimum over requirements)

| Check | A: baseline | B: Genome |
|---|---:|---:|
| clarity | 4 | 4 |
| unambiguous | 3 | 3 |
| complete | 3 | 3 |
| correct | 2 | 2 |
| feasible | 4 | 4 |
| testable | 2 | 3 |
| traceable | 2 | 3 |
| **Total** | **20/35** | **22/35** |
| Verdict | failed, not build-ready | failed, not build-ready |

## Is the 2-point difference real? Probably not

Nine of the ten requirements have identical text in both arms (REQ-003 gained one criterion). Their per-requirement totals still differ:

| Req | A | B |
|---|---:|---:|
| REQ-001 | 22 | 23 |
| REQ-002 | 28 | 23 |
| REQ-003 | 23 | 22 |
| REQ-004 | 25 | 23 |
| REQ-005 | 25 | 24 |
| REQ-006 | 29 | 27 |
| REQ-007 | 24 | 26 |
| REQ-008 | 25 | 26 |
| REQ-009 | 28 | 25 |
| REQ-010 | 21 | 22 |
| mean | 25.0 | 24.1 |

REQ-002 changed by 5 points with no text change. Judge noise is therefore larger than the feature-level difference; the mean per requirement is slightly lower in B. The gate cannot show a benefit here.
Both arms share the same blockers: three unresolved glossary terms cap `correct` at 2, and REQ-010 cites no glossary ID.

## What Genome added to the content

- Checklist coverage C1 to C10: both arms cover all ten; Genome added none.
- Seven additional decisions in arm B, each citing its Genome entry: refund approval step (D-017), day count on boundary dates (D-018), payments in progress (D-019), duplicate payment postings (D-020), scheduled messages after cancellation (D-021), pending renewal (D-022), confirmation channel (D-023).
- Of those seven, one was settled and became a requirement criterion (D-020: count each payment transaction ID once). Six were deferred to named teams, so they add open questions, not specification.
- 10 of 114 entries were used; about 16 more were read and rejected as irrelevant. Only 4 of 28 nodes matched the intent.
- The one regulatory lead in the relevant nodes (GN-CN-REN-001) cites an Indian regulation; the region is US, so it was not used.

## Findings about integration

- `i2s context fetch` carries only the profile, glossary, component map, scope and `standards/*.md`. A Genome folder in the context repository would never reach a session. Using Genome from the context repository needs an accelerator change.
- The generic Insurance domain is thin: every entry has source `seed`, no reviewer, no release, one-sentence flows, and single-attribute SC entries.

## Limits of this experiment

- The interviewer is an AI agent and the owner is simulated from a written brief. Arm B was written after arm A by the same agent, so it starts from arm A's content.
- The checklist was written by the same agent that ran the interview; a human checklist would be a stronger test.
- One run per arm; the judge is noisy.
- A strong model already knows claims and cancellation basics, so Genome's benefit is smallest on generic intents. A niche domain would be a harder and more informative test.

## Operational findings

- The gate needed about 20 attempts to complete once because of network failures and a Windows temp-folder cleanup race; see `harness/`.
- Plain `copilot --version` reported an auto-updated 1.0.106 runtime while the npm package is 1.0.105. A wrapper with `--no-auto-update` kept the pinned version.
- Pushing to GitHub from the test machine was blocked by the corporate web proxy, so the branches exist locally only.
