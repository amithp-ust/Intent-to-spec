# Tasks: [FEATURE NAME]

Canonical specification: `specs/[NNN-feature]/spec.md`

Create one independently assignable `##` group per application work item. Each group
must contain exactly one `Repo: owner/application-repo` line matching the component map.
Repeat a group for another repository rather than mixing repository owners in one group.
Replace every placeholder; retain requirement IDs and actual application paths.
Do not name the canonical specs repository as an implementation owner.

## [Work item in the first application]
Repo: [client-owner]/[application-repo]

- [ ] T001 [REQ-NNN] Add the failing acceptance test in `[actual application path]`.
- [ ] T002 [REQ-NNN] Implement the approved behavior in `[actual application path]`.
- [ ] T003 [REQ-NNN] Run the affected application's tests and cite canonical spec provenance in the PR.

## [Work item in another application, only if required]
Repo: [client-owner]/[other-application-repo]

- [ ] T004 [REQ-NNN] Add the cross-repository contract/acceptance test in `[actual path]`.
- [ ] T005 [REQ-NNN] Implement only the confirmed behavior and run the affected tests.

Keep deferred work out of task groups. Record implementation sequencing and external
dependencies inside the corresponding group. Open reviewed code PRs; never merge automatically.
