---
name: i2s-spec-writing
description: Write and finalize the canonical spec, plan and tasks in the client specs repository. Use only after the clarity gate has passed.
---
# Spec writing

Precondition: `i2s gate status specs/<feature>` exits 0 (latest run passed). If not, stop.
Run all authoring commands from the dedicated `specs_repo` checkout named by the context profile.

1. Print `i2s spec template` and write `spec.md` in the same feature folder:
   - the intent in the owner's words;
   - requirements `REQ-NNN`, each with glossary/component/standard `Refs:` and EARS acceptance criteria;
   - dependency impact, regulatory scope, traceability and openly deferred decisions from the interview.
     Declined discovery or research must remain recorded as unassessed, never silently completed.
2. Write `plan.md` with every touched component's actual repository and paths.
   Write `tasks.md` with one `## group` per independently assignable piece of application work.
   Each group MUST contain exactly one `Repo: <client-owner>/<application-repo>` line, matching the
   component map. Do not name the specs repository as a component owner.
   Spec Kit's specify/plan/tasks skills may be used in this specs workspace, keeping these sections.
3. Re-run `i2s gate run specs/<feature> --context .tools/i2s-context
   --profile .tools/i2s-context/i2s.profile.yaml --github-apps`.
   Only inspect authorized application code. After final writing, run `i2s gate status specs/<feature>
   --require-build-ready --context .tools/i2s-context --profile .tools/i2s-context/i2s.profile.yaml
   --github-apps`.
   Report unresolved readiness gaps rather than publishing as approved.
4. Finalize with `i2s spec publish specs/<feature> --context .tools/i2s-context
   --profile .tools/i2s-context/i2s.profile.yaml --github-apps --specs-root .`.
   The command verifies the specs checkout identity, current approval and application evidence.
   It writes one full canonical package and implementation ownership metadata, never app slices.
5. Commit the complete feature folder, including failed and passing scorecard history, and open
   one PR in the specs repository. Never merge. Generate `i2s metrics specs --out metrics/requirements.csv`
   here; any versioned CSV changes also go through review.
6. Only after human review/merge, hand off each application separately:
   `i2s handoff specs/<feature> --repo <client-owner>/<application-repo> --specs-root .
   --ref <reviewed-40-character-specs-commit> --context .tools/i2s-context
   --profile .tools/i2s-context/i2s.profile.yaml --github-apps`.
   Inspect the dry run before adding `--execute`. Issue links always reference the canonical specs
   commit, which must be on the fetched remote default branch. Only groups explicitly routed to
   that application are assigned. No spec files are copied to apps, but each issue includes its
   relevant requirements, context and task group so a coding agent need not read a private specs repo.
   Confirm permission before posting private requirements to a public application issue.
   Use official GitHub CLI 2.80.0 or newer; assignment defaults to `@copilot`.
   Use `--no-assign` if automatic assignment is unavailable, then assign in GitHub.
   Verify a coding-agent session actually starts; issue creation alone is not execution.
