---
name: i2s-clarity-review
description: Run the clarity gate on a feature folder and report the scorecard. Use after the context check, and again after every round of gap-fixing.
---
# Clarity review

You do not score. Every surface calls the same `i2s` gate and rubric; independent model scores
can vary between runs and are recorded rather than invented by the interviewer.

1. Run `i2s doctor --scope session --context .tools/i2s-context
   --profile .tools/i2s-context/i2s.profile.yaml --live-judge`. If any check fails, stop and tell the facilitator which one.
2. From the configured specs checkout run `i2s gate run specs/<feature> --context .tools/i2s-context --profile .tools/i2s-context/i2s.profile.yaml --surface copilot`.
   Add `--github-apps` only when application source inspection was authorized. The gate fetches just touched component paths from GitHub and records immutable repository SHAs; do not clone whole application repositories.
   Add `--entry-point unvetted-idea` when assessment was used.
   The default is four concurrent calls, a 600-second evaluation deadline and three fresh
   full-rubric samples per requirement. `--workers` (alias `--jobs`) accepts 1-8; lower it
   for provider limits. `--scoring-mode single-check` restores isolated calls per check.
   Neither mode reduces the three samples per check or the approval threshold.
3. Report the scorecard exactly as printed: the seven scores, the total, and pass or fail.
   Preserve the check and requirement tables, runtime and separate build-readiness verdict.
   While it runs, show the terminal progress and heartbeat; do not invent progress percentages.
   A timeout or invalid response refuses the evaluation; it is not a partial pass.
4. If the gate failed, list each named gap with its fixed-rule findings and any judge reason and suggested fix. If all checks passed but the total fell short, explain the shortfall and label the suggested improvements as such, not as failed checks. Take unresolved decisions back to `i2s-interview`; use the suggestions to ask focused questions, not to decide for the owner.
5. Never edit `scorecard.json`, and never write `spec.md` while the latest run has failed.
6. Report `NOT BUILD-READY` separately from the clarity score. If discovery was declined,
   keep the assessment honest; do not treat an unassessed dependency as ready to build.
7. Any change to the spec, interview, research, diagram, plan or tasks invalidates the approval.
   Re-run the gate after final writing. Copilot judging uses fresh tool-disabled sessions with
   the configured model; the interviewing session must not supply its own scores.
   Each scoring prompt is delivered on standard input only; a one-time response token detects
   missing input. Gate execution first tests that exact path with a live canary.

The gate checks that nothing is assumed: every upstream and downstream component has a verdict,
every region in scope has a verified or confirmed regulation, and every researched fact is sourced
and confirmed by the owner.

Gate: total 30 of 35 or above, and no check below 4. Every run, passed or failed, is recorded.
