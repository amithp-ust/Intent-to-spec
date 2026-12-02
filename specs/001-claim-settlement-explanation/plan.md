# Plan: claim-settlement-explanation

## Summary

Add claim settlement explanations and decision-time deductible/coverage persistence to `CM-CLAIMS` (`shield-claims-service`), and add policy-owner verification, explanation display, `claim_status` cache reconciliation, and HTTP 404 / 503 error semantics to `CM-PORTAL` (`shield-customer-portal`), with synthetic California homeowners fixtures only.

## Touched components

### 1. Shield claims service (`CM-CLAIMS`)
- **Repository:** `amithp-ust/shield-claims-service`
- **Paths:**
  - `src/claims/service.py`
  - `contracts/claims-api.yaml`
  - `tests/test_claims.py`
- **Changes:**
  - Store decision-time `deductible_cents` and `coverage_cents` with each adjudicated claim decision (`REQ-009`), except for `manual_review` claims (fraud score >= 80), which have no payout decision yet (`REQ-005`).
  - Compute and return the `reason_code` (`deductible`, `coverage_limit`, `deductible_and_coverage_limit`, `deductible_exceeds_claim`, `breakdown_unavailable`) and explanation text (`REQ-001` through `REQ-006`, `REQ-008`, `REQ-010`), omitting optional fields when there is no value (paid in full or manual review) (`REQ-005`, `REQ-006`, `REQ-008`).
  - Preserve pre-release records lacking either stored decision-time value as `breakdown_unavailable` (unless paid in full or in manual review) (`REQ-005`, `REQ-006`, `REQ-010`).
  - Increment `contracts/claims-api.yaml` from `0.1.0` to `0.2.0` (`REQ-012`).

### 2. Shield customer portal (`CM-PORTAL`)
- **Repository:** `amithp-ust/shield-customer-portal`
- **Paths:**
  - `src/portal/dashboard.py`
  - `src/portal/schema.sql`
  - `contracts/portal-api.yaml`
  - `tests/test_dashboard.py`
- **Changes:**
  - Require synthetic `customer_id` on `dashboard` and compare it against the policy's `customer_id` from `CM-POLICY` (`REQ-007`). Return HTTP 404 with `{"error": "claim_not_found"}` and no claim, policy, or explanation data for missing claims, missing/mismatched `customer_id`, or policies lacking `customer_id` (`REQ-007`).
  - Return HTTP 503 with exact message `"The claim explanation is not available right now."` (and no zero amount or stale breakdown) when `CM-CLAIMS` or `CM-POLICY` is unavailable or fails other than a confirmed missing claim (`REQ-008`).
  - Reconcile `claim_status` in `src/portal/schema.sql` and `src/portal/dashboard.py` in a single cache update from one `get_claim` response (replacing `claim_id`, `policy_id`, `status`, `requested_cents`, `paid_cents`, explanation text, and `reason_code`, clearing prior copied values absent from the source) (`REQ-008`).
  - Render USD dollar amounts with two decimals from integer cents in the exact owner-specified templates; omit optional fields with no value (`REQ-001` through `REQ-006`, `REQ-008`, `REQ-010`).
  - Keep the existing `CM-BILLING` `premium_schedule` call unchanged and do not call Billing for explanations (`REQ-008`).
  - Update `tests/test_dashboard.py` policy stubs to include `customer_id` and test all boundary and error cases using synthetic California homeowners fixtures (`REQ-011`).
  - Increment `contracts/portal-api.yaml` from `0.1.0` to `0.2.0` (`REQ-012`).

## Unchanged neighbours

- `CM-POLICY` (`amithp-ust/shield-policy-service`, `src/policy/service.py`, `contracts/policy-api.yaml`): read-only; already provides `customer_id`, `coverage_cents`, and `deductible_cents`.
- `CM-BILLING` (`amithp-ust/shield-billing-service`, `src/billing/service.py`, `contracts/billing-api.yaml`): no impact.
- `CM-FRAUD` (`amithp-ust/shield-fraud-scoring`, `src/fraud/scoring.py`, `contracts/fraud-api.yaml`): no impact; threshold 80 reused.
- `CM-UW-RULES` (`amithp-ust/shield-underwriting-rules`, `src/underwriting/`, `contracts/underwriting-api.yaml`): no impact.
