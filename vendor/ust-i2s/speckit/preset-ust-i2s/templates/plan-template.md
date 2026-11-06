# Plan: [FEATURE NAME]

## Component impact

List every component from `context/component-map.yaml` this change touches, with its paths.
Each path must exist in its owning application repo, not in this canonical specs workspace.

| Component | Application repository | Paths | Change |
|---|---|---|---|
| CM-XXX | client-owner/application-repo | path/to/dir/ | [what changes] |

## Task routing

Keep the plan and tasks in the dedicated client specs repository. Each `##` task group in
`tasks.md` must have exactly one `Repo: client-owner/application-repo` line matching the component
map. After specification review, open application build issues referencing the immutable canonical
specs commit; do not implement application code or create spec slices in this workspace.

## Standards check

For each rule in the constitution that applies, state how this plan complies (cite STD-AAA-NN).

## Interfaces and risks

[Interfaces involved, and anything that conflicts with the standards.]
