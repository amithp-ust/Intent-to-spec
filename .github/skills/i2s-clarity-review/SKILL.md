---
name: i2s-clarity-review
description: Run the clarity gate on a feature folder and report the scorecard. Use after the context check, and again after every round of gap-fixing.
---
# Clarity review

You do not score. The `i2s` command-line tool does, so scores are identical on every surface.

1. Run `i2s doctor --scope session --context <context repo>`. If any check fails, stop and tell the facilitator which one.
2. From the configured specs checkout run `i2s gate run specs/<feature> --context <context repo> --surface copilot`.
   Supply `--app-repo <application checkout or sibling clones root>` only when code inspection was authorized.
   Add `--entry-point unvetted-idea` when assessment was used.
3. Report the scorecard exactly as printed: the seven scores, the total, and pass or fail.
4. If the gate failed, list each named gap with its reasons. Return each gap to `i2s-interview` as a decision to re-open. Do not fix gaps by guessing; ask the owner.
5. Never edit `scorecard.json`, and never write `spec.md` while the latest run has failed.
6. Report `NOT BUILD-READY` separately from the clarity score. If discovery was declined,
   keep the assessment honest; do not treat an unassessed dependency as ready to build.
7. Any change to the spec, interview, research, diagram, plan or tasks invalidates the approval.
   Re-run the gate after final writing. Copilot judging uses fresh tool-disabled sessions with
   the configured model; the interviewing session must not supply its own scores.

The gate checks that nothing is assumed: every upstream and downstream component has a verdict,
every region in scope has a verified or confirmed regulation, and every researched fact is sourced
and confirmed by the owner.

Gate: total 30 of 35 or above, and no check below 4. Every run, passed or failed, is recorded.
