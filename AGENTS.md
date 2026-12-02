# Shield Intent-to-Spec workspace instructions

Fetch the authoritative profile and context from `amithp-ust/shield-context` with
`i2s context fetch --repository amithp-ust/shield-context --out .tools/i2s-context`
into a new or empty directory before starting a session. Use the recorded snapshot throughout
that session; do not silently replace it. There is no checked-in profile copy. Use the context repo's
glossary, component map, scope, and standards as the shared source of context.
The specs repository is the active workspace, locally or in a supported Copilot cloud session.
Do not clone context/application repositories for remote-source mode. With the owner's
authorization, inspect relevant source using GitHub tools and use `--github-apps` for the
gate, current-approval checks, publication and handoff.

Do not run a model or gate until the client has approved the required models,
tools, provider terms, and CLI configuration, and the installed accelerator
doctor passes. A pending or empty approval list means execution is blocked.

Record the business owner's intent in their own words. Do not invent business
rules; settle decisions with the owner or mark them deferred with provenance.
Use synthetic data only. Never copy production data, credentials, or regulated
records into this repository.

Create a feature folder under `specs/<three-digit-sequence>-<intent-slug>/`
only during an actual Intent-to-Spec session. Do not create placeholder feature
specs. Drafts, failed/passing scorecards and the final full package remain in that one feature folder.
Finalize only after the current build-ready gate passes and open one specification PR here.
The client reviews/merges; agents must not merge pull requests.

Do not install the full authoring stack or copy specification slices into application repositories.
Keep actual application component ownership in the context map. Every `##` group in `tasks.md`
must contain exactly one `Repo: amithp-ust/<mapped-application-repo>` line. After human approval/merge,
use `i2s handoff --repo <application> --specs-root . --ref <reviewed-40-character-specs-commit>`
with the current context/profile; build issues live in apps and source URLs reference this repository.

This is an authoring workspace, not a Shield application. Do not run `/speckit-implement` or write
application implementation code here. Use the installed Intent-to-Spec workflow and routed handoff.
Generate requirement metrics only here; CSV changes go through PR review. Never edit scores or
drop failed scorecard runs. Never push directly to protected branches.

The accelerator's agent, skills, gate, Spec Kit preset/extension, and schemas
are UST-owned. Install them only from an approved pinned release; do not
reimplement or edit them in this client repository.

This private demo fetches the approved UST accelerator commit from `.i2s-accelerator.json`.
CI uses the read-only `I2S_ACCELERATOR_TOKEN` secret; local preparation uses separately
authenticated GitHub CLI read access. Never expose the token. Keep this repo private.
For the optional local-checkout workflow only, run `scripts\prepare-demo.ps1` before the
interview; this helper still prepares sibling checkouts. Do not run it in remote/cloud mode.
In remote/cloud mode, fetch context as above, then run
`i2s doctor --scope full --root . --context .tools/i2s-context --profile .tools/i2s-context/i2s.profile.yaml --live-judge`.
Stop if repository access, tools, environment approvals or judge authentication are unavailable.
Cloud setup does not grant these permissions or authenticate the judge.
On Windows, if shell PATH does not inherit
the workspace's terminal settings, use `& .\.venv\Scripts\i2s.exe <command>` explicitly.
Use `& .\.tools\gh\gh.exe <command>` when the portable official CLI is installed here.
Do not export a repository-only GH_TOKEN into a judge process: it can override Copilot's login.
The context repository is identified by `.i2s-demo.json`. Preparation resolves its reviewed default
branch once, checks out the exact commit and records it in `.tools/context-snapshot.json`.
Run preparation before a new session; never silently substitute another profile. A full-SHA
`-ContextRef` / `I2S_CONTEXT_SHA` override is optional for approved replay. The legacy
`I2S_CONTEXT_REF` variable is no longer used. CI rechecks context/profile fingerprints against its
resolved snapshot; stale approvals require re-evaluation.
The judge model is `gemini-4-hydrogen`, as set in the fetched context profile (operator-approved on 2026-12-02 for the synthetic demo).
The interview and judge may share that model, but never their session history.
The operator permits copying synthetic demo requirements into public Shield handoff issues.
That permission does not cover private UST source, credentials or real client data.

## Genome domain knowledge (MCP, experimental)

A Genome MCP server named `genomemcp` may be connected to this session. Genome is a shared library of business process knowledge
(flows, decision variants, constraints, scenario attributes). It is proposed knowledge, not verified fact.

- After the owner's core decisions are settled, call `genomemcp-genome_search` with the intent, then `genomemcp-genome_knowledge_bundle` or
  `genomemcp-genome_entry_get` for the best matching process node, to find process steps and edge cases not yet covered.
- Ask the owner about each one in the normal rounds and cite the Genome entry code in the question. The owner decides; a Genome
  item never becomes a settled decision by itself.
- A Genome regulatory source is a lead to check, not a verified regulation. The context repository's register stays authoritative.
- Use read-only Genome tools only. Never create plans, trigger hydration or call any tool that writes.
- List Genome entries you reviewed and did not use under `## Genome items considered` in `interview.md`.
- If the Genome server is unavailable or returns an error, say so to the owner and continue without it.
