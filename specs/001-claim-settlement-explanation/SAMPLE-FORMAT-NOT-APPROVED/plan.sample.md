# SAMPLE FORMAT ONLY. NOT APPROVED. NOT FOR BUILD.

# Plan: claim-settlement-explanation

## Touched components

| Component | Repository | Paths | Contract |
|---|---|---|---|
| CM-CLAIMS | amithp-ust/shield-claims-service | src/claims/service.py, tests/test_claims.py | contracts/claims-api.yaml (add `explanation` to the Claim response) |
| CM-PORTAL | amithp-ust/shield-customer-portal | src/portal/dashboard.py, src/portal/schema.sql, tests/test_dashboard.py | contracts/portal-api.yaml (add `explanation`) |

## Approach

1. Claims service builds the explanation from fixed templates (D9) at adjudication, from requested, payout, deductible and coverage values, and stores it with status and paid_cents in one operation.
2. Claims API returns `explanation`; no change to status, paid_cents or payout calls.
3. Portal adds an `explanation` column to the `claim_status` cache and refreshes status, amounts and explanation together; on fetch failure it reports the error (D11).
4. Claims with no stored explanation show "Explanation unavailable." (D6).

## Order and risk

- CM-CLAIMS first, because the portal reads its contract.
- Unread regulatory sources and deferred D20 are listed in interview.md and research.md.
