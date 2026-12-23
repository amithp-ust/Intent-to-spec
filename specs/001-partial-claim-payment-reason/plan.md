# Plan: Partial Claim Payment Reason

## Component impact

| Component | Application repository | Paths | Change |
|---|---|---|---|
| CM-CLAIMS | amithp-ust/shield-claims-service | `src/claims/`, `contracts/claims-api.yaml` | Add and return `claim_explanation` for newly decided partial payments. The exact message text remains deferred by D-005. |
| CM-PORTAL | amithp-ust/shield-customer-portal | `src/portal/`, `contracts/portal-api.yaml` | Copy the claims explanation with claim status and paid amount, return it unchanged to the policy owner, and show the specified fallback for older claims without one. |

## Task routing

The canonical specification and this plan remain in the Intent-to-Spec repository. Application work is routed only to `shield-claims-service` and `shield-customer-portal`, which own CM-CLAIMS and CM-PORTAL. No implementation code or specification slices are authored here.

## Standards check

- STD-API-01 and STD-API-03: Update the existing OpenAPI 3.1 claim objects with the snake_case `claim_explanation` property.
- STD-API-07: Return the unavailable-explanation message only for a successful claim response without an explanation; propagate claims-service failures.
- STD-API-09: Treat the new response property as an additive contract change; explicitly version any breaking change.
- STD-DATA-01 and STD-DATA-02: Keep the claims service authoritative and document the new read/write and portal copy.
- STD-DATA-03 and STD-DATA-04: Define how the portal's replicated explanation is refreshed alongside status and paid amount.
- STD-SEC-02: Restrict the explanation to the policy owner.
- STD-NAM-04: Use `claim_explanation` in JSON contracts.

## Interfaces and risks

- The claims API returns the authoritative claim object from both adjudication and claim retrieval. Its current Claim schema has no explanation property.
- The portal fetches the authoritative claim on dashboard refresh, stores claim status and paid amount in `claim_status`, and returns them in the dashboard response. Its cache, response schema, and refresh operation need the explanation property.
- The exact customer-facing strings for deductible, coverage-limit, and combined reasons are deferred by D-005. The Claims Business Owner must provide them before message mapping and its content-specific tests are finalized.
- Claims explanations are PII/financial-adjacent claim data. Portal access remains restricted to the policy owner. This synthetic specification is not production deployment or compliance approval.
