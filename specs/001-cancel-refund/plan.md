# Plan: cancel-refund (DRAFT, not approved)

> Draft for comparison. The clarity gate failed (22/35); this plan is not approved. Arm B, with pinned Genome context.

## Touched components

| Component | Repository | Paths | Contracts | Change |
|---|---|---|---|---|
| CM-POLICY | amithp-ust/shield-policy-service | `src/policy/`, `db/migrations/` | `contracts/policy-api.yaml` | New cancel operation; term dates and cancellation record; status `cancelled` |
| CM-BILLING | amithp-ust/shield-billing-service | `src/billing/` | `contracts/billing-api.yaml` | Refund calculation and a refund record keyed by cancellation id |
| CM-PORTAL | amithp-ust/shield-customer-portal | `src/portal/` | `contracts/portal-api.yaml` | Policy-level view and cancel action; owner check; cancellation display |
| CM-CLAIMS | amithp-ust/shield-claims-service | `src/claims/` | `contracts/claims-api.yaml` | No behaviour change; regression test only (REQ-008) |

CM-FRAUD and CM-UW-RULES are not changed (see Dependency impact in spec.md).

## Approach

1. **Policy service.** Add a migration for term_start_date, term_end_date and cancellation fields (cancellation id, effective date, requested time, requesting customer). Add `cancel_policy` enforcing REQ-002 and REQ-007, and write the audit record (REQ-009). The data source for term dates is deferred (D-008).
2. **Billing service.** Add the refund calculation (REQ-003) and `create_refund` keyed by cancellation id, idempotent and conflict-checked (REQ-004). The existing `create_payout` stays unchanged.
- Count each payment transaction ID once when totalling `paid_cents` (REQ-003, D-020, Genome GN-D-FIN-004).
3. **Portal.** Add a policy view and cancel action with the owner check (REQ-001) and the cancellation display (REQ-006). The claim dashboard stays unchanged.
4. **Claims.** Add a regression test that a cancelled policy still rejects new adjudications (REQ-008).

## Order and blockers

Policy contract and data first, then billing, then portal. Build cannot start until the deferred decisions that supply inputs are settled:
D-008 (term dates and payments data, Policy and Billing platform), D-013 and D-014 (claims behaviour, Claims platform), D-016 (US notices and refund timing, Compliance).

Further deferred in this arm, each raised from a Genome entry: D-017 (refund approval step), D-018 (day count on boundary dates), D-019 (payments in progress), D-021 (scheduled messages), D-022 (pending renewal), D-023 (confirmation channel).

## Standards applied

Integer USD cents, no silent zero for missing data, per-customer authorization, no full payload logging, snake_case with `_cents` suffix.
