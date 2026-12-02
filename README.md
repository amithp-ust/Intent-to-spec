# Shield canonical Intent-to-Spec workspace

`amithp-ust/Intent-to-spec` is the client-owned **session, canonical specification and metrics**
repository for the Shield demo. The personal namespace simulates a client organization; this does
not prove organization-only policy or production readiness.

## Architecture

- **UST accelerator:** `UST-PACE/Intent-to-spec-accelerator` owns the method, CLI, schemas,
  generated agents/skills and Spec Kit contributions.
- **Authoritative client policy/context:** `amithp-ust/shield-context` owns the only
  `i2s.profile.yaml`, glossary, actual component map, scope and standards. There is deliberately
  no duplicate profile in this repository.
- **This repository:** interviews, research, diagrams, specifications, plans, routed tasks,
  complete scorecard history, specification PRs, Spec Kit authoring stack and central metrics.
- **Six Shield application repositories:** implementation source/contracts, feasibility evidence,
  build issues referencing the canonical specification, application tests and reviewed code PRs.
  They do not need the full authoring installation or copies/slices of specifications.

Keep all feature artifacts in `specs/NNN-slug/`. The directory stays empty until a real session;
no placeholder feature, scorecard, model approval or compliance approval is supplied.

## Installed toolchain

- Accelerator repository and approved commit are recorded in `.i2s-accelerator.json`.
  The bootstrap fetches the private UST repository locally and generates the agent/skills;
  CI checks out the same commit using a read-only repository secret.
- Spec Kit CLI: **1.0.10**, initialized for Copilot with portable Python scripts.
- UST extension and preset: **0.1.0**, installed from the accelerator revision above.
- Generated Intent-to-Spec agent, five skills and private-checkout gate/setup/metrics workflows.
- The constitution is generated from Shield context standards, not an invented compliance sign-off.

Review the coordinated [context PR](https://github.com/amithp-ust/shield-context/pull/2) before
using this installation. The demo operator approved `claude-sonnet-5.5` , `gpt-6.2-sol` and `gemini-4-hydrogen` (active) and local CLI/tool use
for synthetic data. Copilot CLI 1.0.105 login and the real isolated judge canary passed locally.
This is not production approval; each environment must pass its own live check.

## Remote-source and cloud sessions

Use this specs repository as the active workspace, either locally or in a supported Copilot
cloud session. The user does not need to clone the Shield context or application repositories.
After this installation is merged, select `intent-to-spec` in a supported GitHub Copilot host.
Authenticate the official GitHub CLI with read access to context and application repositories;
install the approved accelerator CLI and separately authenticate the approved independent
judge. GitHub.com host support, tools, credentials and policy must be verified in that session.

For each session, fetch context into a new or empty directory and run the live doctor:

```powershell
i2s context fetch --repository amithp-ust/shield-context --out .tools/i2s-context
i2s doctor --scope full --root . --context .tools/i2s-context --profile .tools/i2s-context/i2s.profile.yaml --live-judge
```

Use this snapshot for the session. After the owner authorizes source inspection, the agent uses
`--github-apps` for gate, approval rechecks, publication and handoff. The gate fetches only
mapped paths at pinned application revisions. A snapshot from a previous session is not
silently overwritten: choose a fresh directory or deliberately remove only that old snapshot.
Stop if any required access, approval or live-judge check fails.

## Optional local-checkout setup

For the existing local-checkout workflow, clone this repo, `shield-context` and the six Shield
applications as siblings. Open **this** repo as the active workspace; use the application
clones only for authorized code inspection. The following preparation script still creates
local checkouts and is not needed for remote-source mode.

Local setup requires read access to the private UST repository through the official GitHub CLI;
the GitHub repository secret used by Actions is not available in a local terminal. In Windows
PowerShell run:

```powershell
.\scripts\prepare-demo.ps1
```

If needed, run the script with `-GitHubCli <official-gh.exe-path>` to copy a portable CLI into
the ignored `.tools/gh` directory. The script installs the approved accelerator in the local
`.venv`, resolves the Shield context repository's default branch to one immutable commit, clones
missing mapped apps and runs the full doctor with a live canary. `.i2s-demo.json` identifies the
repository, not a manually maintained SHA. The selected checkout is detached at the resolved commit;
`.tools/context-snapshot.json` records its repository, SHA, selection mode and resolution time.
Dirty context checkouts and unexpected origins are refused without discarding changes.
Run preparation again before a new session to pick up newly reviewed context. To replay a specific
snapshot, use `.\scripts\prepare-demo.ps1 -ContextRef <full-40-character-sha>`; the optional
`I2S_CONTEXT_SHA` environment variable provides the same override. The override must be approved
for that engagement; replaying old context is not approval against today's context.
Install uv and official GitHub CLI >=2.80.0 first; sign in using `copilot.cmd login` and
`gh.exe auth login` with the demo account. VS Code sign-in alone is not CLI authentication.
If execution policy blocks the script, use a session-scoped policy allowed by your organization;
do not disable machine-wide protections. Open a fresh terminal after opening this workspace.

Doctor must pass before any live session/gate run. Use the actual client-approved model IDs, an exact
installed Copilot CLI version, client-issued authentication and the explicitly accepted
service-managed backend-version exception. Candidate regulations remain unverified until their
proper owner supplies evidence/decisions.

The checked-in Spec Kit files are the installed authoring stack; no initialization in application
repos is needed. To install or upgrade the agent and skills, set `.i2s-accelerator.json` to an
approved accelerator commit, keep `.i2s-installation.json` at the same revision, and run
`.\scripts\bootstrap-accelerator.ps1`. It fetches that
commit, installs the CLI, regenerates the agent/skills and updates the four workflow pins
without replacing customized steps. It refuses to overwrite locally changed generated files.
Run tests and review the changes in a client PR. This is a deliberate upgrade, not an automatic
download of `main`.
When upgrading Spec Kit itself, use an approved pinned release, install the extension/preset from
the same accelerator checkout and review generated changes. Initialization may overwrite templates.
Upstream generated files retain their [Spec Kit license](LICENSE-SPECKIT).

### Validate and review a generic-bootstrap migration

The generated `.i2s-installation.json`, local `.i2s-accelerator.json`, and all four workflow
checkout pins must name the same approved accelerator commit. Preparation refuses inconsistent
metadata rather than silently reinstalling an older version. Generic bootstrap updates the three
accelerator workflows; Shield's `workspace.yml` pin must also be reconciled in the migration PR.
CI now uses `i2s context snapshot`; local preparation retains its checkout-aware helper.

Before pushing, run:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\i2s.exe render --root . --check
```
Review the diff, open a client PR and wait for installation and scorecard checks plus human review.
A non-spec migration PR skips actual scorecard evaluation; green CI is not a judge pass.
After merge, use the remote-source session steps above, or pull `main` and run the optional
local preparation. If using a Space, authenticate its available GitHub MCP tools and verify a
source citation. Space access, interview/gate execution and application handoff are separate
checks, not completed by installation.

## Repository administrator setup

Set these variables in **this** repository:

| Variable | Value |
|---|---|
| `I2S_CONTEXT_SHA` | Optional full 40-character context SHA override; normally leave unset |

The generic workflow embeds `amithp-ust/shield-context`; `I2S_CONTEXT_REPOSITORY` is no longer
required by this gate. Local preparation reads `.i2s-demo.json` instead.

`I2S_CONTEXT_REF` is deprecated and ignored by this workspace's new gate workflow. It may be
removed after this change is merged; an existing legacy value does not silently pin new runs.
No routine SHA updates are required. The default branch must contain reviewed client context;
following it does not itself enforce review or branch protection.

For each specification-checking run, CI resolves the current context default branch once and
fetches only the relevant context inputs at that SHA. It records the SHA in the Actions
summary and a `context-snapshot` artifact retained for 90 days, including when later gate checks
fail. An invalid override, missing repository, failed lookup or inaccessible context stops the
run; there is no fallback to cached or old context.

Scorecards already bind approval to context and profile fingerprints. CI compares them with the
resolved snapshot: relevant context/profile changes invalidate the old approval and require
re-evaluation, even if an earlier run passed. A changed SHA with identical assessed inputs does not
alone invalidate approval. This snapshot record supplements, rather than rewrites, scorecard history.
Context-repository updates do not automatically rerun existing specs PR checks: rerun the gate
before merging after such an update. These variables configure CI, not an already-open local session;
run local preparation to refresh that session's context.

Set read-scoped secrets only if context/applications are private:

- `I2S_CONTEXT_TOKEN`: access to Shield context.
- `I2S_APPLICATION_TOKEN`: access to the six mapped Shield application repositories.

The public Shield context/applications use `github.token` as a fallback. Configure
`I2S_ACCELERATOR_TOKEN` as a read-only Actions repository secret with access to the private UST
accelerator. Do not write tokens into files or pass them in command arguments. Keep this repo
private; generated skills and the local checkout contain licensed UST IP.

Require `i2s-gate / scorecard`, `workspace / installation` and human specification review on the
default branch. No agent changes branch protection or merges. The gate runs on every PR, skips
non-spec changes and checks only changed feature folders against current context/profile and
application evidence. The setup job installs the gate CLI; approved live Copilot authentication
must separately be available in the chosen session environment. Copilot coding-agent entitlement
and genuine authenticated GitHub CLI access must be verified.

Application repositories require ordinary unit tests and code review, not these authoring workflows.
If protected-branch enforcement is unavailable on the private personal repository's subscription,
require manual human review for the demo; this is not equivalent to protected production enforcement.

## One end-to-end session

1. Select the installed **intent-to-spec** agent here. Give the business owner's real intent using
   synthetic data and name the affected Shield applications.
2. Record intent with `i2s new <slug> --intent "<verbatim words>"`. Interview, research and discovery
   stay in the resulting `specs/NNN-slug/`. Inspect other code or research only with owner permission.
3. Gate with `--context ..\shield-context --profile ..\shield-context\i2s.profile.yaml --app-repo ..`.
   Address named gaps, write spec/plan/tasks/diagram, and re-gate after all final edits.
   Use `--jobs 4` to overlap independent scoring calls without lowering the gate's thresholds.
   Each `##` task group must have exactly one `Repo: amithp-ust/<mapped-application>` line.
   A clarity pass alone does not mean build-ready.
4. Finalize without application writes:
   ```powershell
   i2s spec publish specs\<feature> --context ..\shield-context --profile ..\shield-context\i2s.profile.yaml --repos-root .. --specs-root .
   i2s metrics specs --out metrics\requirements.csv
   ```
   Commit the complete package, including failed/passing scorecard history and optional versioned
   CSV. Open **one specification PR here** and obtain human approval/merge.
5. Fetch the reviewed canonical specs commit, check out its exact package and dry-run each app:
   ```powershell
   i2s handoff specs\<feature> --repo amithp-ust/<application> --specs-root . --ref <reviewed-40-character-specs-commit> --context ..\shield-context --profile ..\shield-context\i2s.profile.yaml
   ```
   Confirm the issue target is the application and all source URLs point to this repository at
   that immutable commit. Each issue includes destination-owned requirements/context/tasks so
   the coding agent does not need access to this private repo. The operator permits synthetic
   demo snapshots in public Shield issues, never private UST code or real client data.
   Then add `--execute`; the commit must be on the fetched remote default branch.
   Assignment uses `@copilot`; use `--no-assign` for manual UI assignment and verify an actual
   coding-agent session starts. Issue creation alone is not execution.
6. Review application code PRs, run their tests and cross-repository fixture validation. Shield is
   a Python fixture, not an HTTP deployment. Fraud reads the policy view through injected SQLite.
   Require human code review; no automatic merges.
7. Verify rejection after post-gate edits, context/profile/source changes, missing or ambiguous
   `Repo:` routing, wrong target apps, mutable execution refs and `--allow-demo --execute`.
8. Inspect the central metrics artifact, record real rehearsal evidence, and repeat the demo.

See the accelerator's [full runbook](https://github.com/UST-PACE/Intent-to-spec-accelerator/blob/bc98b0c602f9199159009d0b815cf3617857c21e/docs/github-copilot-setup.md)
for optional Copilot Space setup and detailed acceptance checks. A Space is supplementary context,
not the session workspace or an approval mechanism.

## Readiness and metrics

This is installed, tested wiring for a controlled client-like demo, **not an already completed live
demo**. Merge coordinated PRs through review, complete approvals/secrets/branch protection, then
run an actual independently judged session and coding handoff. Compliance decisions, entitlements
and two complete rehearsals still need evidence. Ten-case SME calibration, ingestion, private
catalog deployment and automated PR-defect/review-round collection remain MVP work.

[Central metrics](metrics/README.md) are derived from versioned scorecard history. The workflow
uploads a 90-day CSV artifact and never pushes to protected `main`. For long-term CSV retention,
include regenerated output in a reviewed PR here. Never ignore canonical client scorecards or
write them to the UST/application repositories.
