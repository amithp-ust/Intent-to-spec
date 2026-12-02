# Tasks: claim-payout-shortfall-explanation

Canonical specification: `specs/001-claim-payout-shortfall-explanation/spec.md`

## Store decision-time values and build claim explanations in CM-CLAIMS
Repo: amithp-ust/shield-claims-service

- [ ] T001 [REQ-001, REQ-002, REQ-003, REQ-004, REQ-007] Add failing unit tests in `tests/test_claims.py` using synthetic California homeowners claims covering: reason codes (`deductible`, `coverage_limit`, `deductible_and_coverage_limit`, `deductible_exceeds_claim`, `breakdown_unavailable`), `manual_review` message without `reason_code` or decision-time values, omitted `explanation` for `paid` in full, `$1,234.56` integer-cent formatting, decision-time `deductible_cents`/`coverage_cents` immutability across later policy changes, missing policy field error without zero substitution, idempotent retry and conflicting retry on `claim_id`, omitted null optional fields, and no payload/amount/message logging.
- [ ] T002 [REQ-001, REQ-002, REQ-003, REQ-004, REQ-007] Implement decision-time `deductible_cents`/`coverage_cents` persistence, integer-arithmetic message formatting, `explanation` selection/omission, and `breakdown_unavailable` fallback in `src/claims/service.py` with no runtime state/line check and no sensitive logging.
- [ ] T003 [REQ-004, REQ-008] Update `contracts/claims-api.yaml` from `0.1.0` to `0.2.0` with additive optional `explanation` (`message` required, `reason_code` optional), `deductible_cents`, and `coverage_cents` fields on `Claim` (omitted when absent).
- [ ] T004 [REQ-001, REQ-002, REQ-003, REQ-004, REQ-007, REQ-008] Run `python -m unittest discover -s tests` in `amithp-ust/shield-claims-service` and cite the canonical spec commit and context SHA in the PR.

## Enforce policy-owner authorization, cache refresh, and error handling in CM-PORTAL
Repo: amithp-ust/shield-customer-portal

- [ ] T005 [REQ-005, REQ-006, REQ-007] Add failing unit tests in `tests/test_dashboard.py` using synthetic California homeowners claims covering: `claim_status` migration and refresh of `requested_cents` and `explanation`, verbatim display and omission when `paid`, `breakdown_unavailable` display, overwriting pre-migration cached rows, identical HTTP 404 `{"error": "claim_not_found"}` (and no claim/policy/explanation data) for missing claim, non-owner, missing policy `customer_id`, and missing caller `customer_id`, HTTP 503 `"The claim explanation is not available right now."` on `CM-CLAIMS` or `CM-POLICY` failure without zero substitution or cached fallback, no `CM-BILLING` call on the explanation path while keeping existing `premium_schedule` dashboard call unchanged, omitted null optional fields, and no payload/amount/message logging.
- [ ] T006 [REQ-005, REQ-006, REQ-007] Add explicit migration for nullable `requested_cents`, `reason_code`, and `explanation_message` columns in `src/portal/schema.sql` and update `src/portal/dashboard.py` to refresh and display `CM-CLAIMS` explanations verbatim, enforce `customer_id` ownership via `CM-POLICY`, handle `404` and `503` errors as specified, omit null optional fields, and keep the explanation path separate from `CM-BILLING` with no runtime state/line check and no sensitive logging.
- [ ] T007 [REQ-006, REQ-007, REQ-008] Update `contracts/portal-api.yaml` from `0.1.0` to `0.2.0` documenting required `customer_id` input, `requested_cents` and optional `explanation` in `claim`, HTTP `404` `{"error": "claim_not_found"}`, and HTTP `503` `"The claim explanation is not available right now."`.
- [ ] T008 [REQ-005, REQ-006, REQ-007, REQ-008] Run `python -m unittest discover -s tests` in `amithp-ust/shield-customer-portal` and cite the canonical spec commit and context SHA in the PR.
