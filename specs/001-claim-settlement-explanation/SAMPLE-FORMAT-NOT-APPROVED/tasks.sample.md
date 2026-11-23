# SAMPLE FORMAT ONLY. NOT APPROVED. NOT FOR BUILD.

# Tasks: claim-settlement-explanation

## Claims service: produce and store the explanation
Repo: amithp-ust/shield-claims-service
Requirements: REQ-001, REQ-002, REQ-004

- [ ] T001 Add explanation templates and builder in src/claims/service.py (REQ-002)
- [ ] T002 Store explanation atomically with status and paid_cents; return it from adjudicate and get_claim (REQ-001)
- [ ] T003 Add `explanation` to contracts/claims-api.yaml (REQ-001)
- [ ] T004 Tests for examples E1 to E7 and the cancelled-policy path (REQ-001, REQ-002, REQ-004)

## Customer portal: show the explanation
Repo: amithp-ust/shield-customer-portal
Requirements: REQ-003, REQ-004

- [ ] T005 Add `explanation` to the claim_status cache in src/portal/schema.sql
- [ ] T006 Refresh status, amounts and explanation together; report error on failed fetch (REQ-003)
- [ ] T007 Show "Explanation unavailable." for claims with no explanation (REQ-003)
- [ ] T008 Update contracts/portal-api.yaml and tests (REQ-003)
