# Tasks: Partial Claim Payment Reason

Canonical specification: `specs/001-partial-claim-payment-reason/spec.md`

## Returning claim explanations from Claims
Repo: amithp-ust/shield-claims-service

- [ ] T001 [REQ-001] Add tests for a non-empty `claim_explanation` on partial claim responses, using the Claims Business Owner's approved wording for deductible, coverage-limit, and combined reasons.
- [ ] T002 [REQ-001] Add `claim_explanation` to the Claim response contract and return it for newly decided partial payments.
- [ ] T003 [REQ-001] Run the affected claims-service tests and validate the OpenAPI contract.

Dependency: D-005. Obtain the exact customer-facing wording from the Claims Business Owner before finalizing message mapping and content-specific test expectations.

## Copying and displaying claim explanations in the portal
Repo: amithp-ust/shield-customer-portal

- [ ] T004 [REQ-002, REQ-003] Add tests for exact pass-through of `claim_explanation`, the older-claim fallback, and propagation of claims-service failures.
- [ ] T005 [REQ-002, REQ-003] Extend the portal cache, refresh operation, and dashboard response to copy and return `claim_explanation` unchanged, showing the specified fallback only when a successful older-claim response lacks it.
- [ ] T006 [REQ-002, REQ-003] Run the affected portal tests and validate the OpenAPI contract.
