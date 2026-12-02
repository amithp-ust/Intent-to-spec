# Tasks: claim-settlement-explanation

## Claims service explanation and decision-time persistence
Repo: amithp-ust/shield-claims-service
Requirements: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-008, REQ-009, REQ-010, REQ-011, REQ-012

- [ ] T001 Store decision-time `deductible_cents` and `coverage_cents` on `adjudicate` in `src/claims/service.py` when a payout decision is made (not for `manual_review` when fraud score >= 80) so later policy changes do not alter decided claims (REQ-005, REQ-009).
- [ ] T002 Compute `reason_code` (`deductible`, `coverage_limit`, `deductible_and_coverage_limit`, `deductible_exceeds_claim`, `breakdown_unavailable`) and explanation text in `src/claims/service.py` with exact boundary rules: manual review precedence, `claimed <= deductible` denied with `$0.00`, `claimed == deductible + 1` cent payable, `remainder == coverage` as `deductible` (not both), `deductible == 0` and `claimed == coverage` as paid in full, omit optional fields when absent, and `breakdown_unavailable` for pre-release records missing either decision-time value when not paid in full or in manual review (REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-008, REQ-010).
- [ ] T003 Update `contracts/claims-api.yaml` to version `0.2.0` documenting the additive optional explanation fields and reason codes (REQ-008, REQ-012).
- [ ] T004 Add unit tests in `tests/test_claims.py` using synthetic California homeowners fixtures covering all payout, boundary, manual-review, paid-in-full, policy-change immutability, and pre-release fallback cases (REQ-001 through REQ-006, REQ-008 through REQ-011).

## Customer portal ownership check, cache reconciliation, and explanation display
Repo: amithp-ust/shield-customer-portal
Requirements: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-010, REQ-011, REQ-012

- [ ] T005 Update `src/portal/schema.sql` to store `requested_cents`, explanation text, and optional `reason_code` in `claim_status` alongside `claim_id`, `policy_id`, `status`, and `paid_cents` (REQ-008).
- [ ] T006 Update `src/portal/dashboard.py` to accept caller `customer_id`, verify ownership against `CM-POLICY`, and return HTTP 404 `{"error": "claim_not_found"}` with no claim, policy, or explanation data when the claim is missing, `customer_id` is missing/mismatched, or the policy has no `customer_id` (REQ-007).
- [ ] T007 Update `src/portal/dashboard.py` to reconcile `claim_status` in one atomic update from one current `get_claim` response (clearing prior copied values absent from the source), format integer cents as two-decimal USD strings in the exact owner-approved templates, omit optional fields with no value, keep the existing `CM-BILLING` `premium_schedule` call unchanged without calling Billing for explanations, and return HTTP 503 with `"The claim explanation is not available right now."` (and no zero amount or stale breakdown) on `CM-CLAIMS` or `CM-POLICY` failures (REQ-001 through REQ-006, REQ-008, REQ-010).
- [ ] T008 Update `contracts/portal-api.yaml` to version `0.2.0` documenting the `customer_id` parameter, explanation fields, `404` `{"error": "claim_not_found"}`, and `503` dependency error (REQ-007, REQ-008, REQ-012).
- [ ] T009 Update `tests/test_dashboard.py` policy stubs to include `customer_id` and add unit tests using synthetic California homeowners fixtures covering ownership enforcement, 404/503 error responses, cache reconciliation, USD formatting, and all explanation/fallback cases (REQ-001 through REQ-008, REQ-010, REQ-011).
