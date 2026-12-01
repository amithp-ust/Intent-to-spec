# Tasks: cancel-refund (DRAFT, not approved)

> Draft for comparison. The clarity gate failed (22/35); do not hand these to a coding agent. Arm B, with pinned Genome context.

## Policy: cancellation operation and term data

Repo: amithp-ust/shield-policy-service

- [ ] T001 Migration for term dates and cancellation fields (REQ-002, REQ-009; blocked by D-008).
- [ ] T002 `cancel_policy` with effective-date validation and status change (REQ-002).
- [ ] T003 Duplicate and already-cancelled handling (REQ-007).
- [ ] T004 Audit record of who, when, effective date and amounts (REQ-009).
- [ ] T005 Update `contracts/policy-api.yaml` and add tests with synthetic data (REQ-010).

## Billing: refund calculation and refund record

Repo: amithp-ust/shield-billing-service

- [ ] T101 Pro-rata refund calculation, rounded down, no fee, balance owed when unpaid (REQ-003).
- [ ] T102 `create_refund` keyed by cancellation id, idempotent, conflict on a different amount (REQ-004).
- [ ] T103 Failure handling and retry that records the refund once (REQ-005).
- [ ] T104 Update `contracts/billing-api.yaml` and add tests with synthetic data (REQ-010).
- [ ] T105 Keep `create_payout` unchanged (REQ-004).
- [ ] T106 Total `paid_cents` counting each payment transaction ID once (REQ-003, D-020).

## Portal: cancel action and policy view

Repo: amithp-ust/shield-customer-portal

- [ ] T201 Policy-level view and cancel action with the owner check and same not-found response (REQ-001).
- [ ] T202 Show Cancelled, effective date, refund amount and balance owed (REQ-006).
- [ ] T203 Keep the claim dashboard response unchanged (REQ-006).
- [ ] T204 Update `contracts/portal-api.yaml` and add tests with synthetic data (REQ-010).

## Claims: regression guard

Repo: amithp-ust/shield-claims-service

- [ ] T301 Test that adjudication still rejects a cancelled policy with the existing error (REQ-008).
