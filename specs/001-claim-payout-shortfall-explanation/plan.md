# Plan: claim-payout-shortfall-explanation

## Component impact

| Component | Application repository | Paths | Change |
|---|---|---|---|
| CM-CLAIMS | amithp-ust/shield-claims-service | `src/claims/service.py`, `contracts/claims-api.yaml`, `tests/test_claims.py` | Store decision-time `deductible_cents` and `coverage_cents` on adjudication; build `explanation` (`reason_code`, `message`) in integer cents using exact messages; return `breakdown_unavailable` for decided claims missing either stored value; return under-review message without `reason_code` for `manual_review`; omit null optional fields; bump `contracts/claims-api.yaml` from 0.1.0 to 0.2.0. |
| CM-PORTAL | amithp-ust/shield-customer-portal | `src/portal/dashboard.py`, `src/portal/schema.sql`, `contracts/portal-api.yaml`, `tests/test_dashboard.py` | Add explicit schema migration for nullable `requested_cents`, `reason_code`, and `explanation_message` on `claim_status`; refresh copy from `CM-CLAIMS` on open and display `explanation` verbatim; require `customer_id` and compare against `CM-POLICY` `customer_id`, returning identical HTTP 404 `{"error": "claim_not_found"}` for missing claim, non-owner, missing policy `customer_id`, or missing caller `customer_id`; return HTTP 503 with `"The claim explanation is not available right now."` on `CM-CLAIMS` or `CM-POLICY` dependency failure without substituting zero or cached data; omit null optional fields; keep existing `CM-BILLING` `premium_schedule` dashboard flow unchanged without calling `CM-BILLING` on the explanation path; bump `contracts/portal-api.yaml` from 0.1.0 to 0.2.0. |

## Task routing

Keep `spec.md`, `plan.md`, `tasks.md`, `interview.md`, `context.mmd`, `research.md`, and `scorecard.json` only in `amithp-ust/Intent-to-spec`. Each `##` task group in `tasks.md` has exactly one `Repo: amithp-ust/<application-repo>` line matching `context/component-map.yaml`. After human review and merge of the specification PR, hand off each application repository separately referencing the reviewed 40-character specs commit; do not implement application code or create spec slices in this workspace.

## Standards check

- `context/standards/data.md`: Monetary values remain integer USD cents (`_cents`); dollar formatting (`$1,234.56`) uses integer arithmetic only. `CM-CLAIMS` remains authoritative for `GL-0009`, `GL-0010`, `GL-0012`, `GL-0013`, `GL-0014`; `CM-PORTAL` refreshes its `claim_status` copy on every open via an explicit migration and never substitutes zero for missing policy or claim data.
- `context/standards/api.md`: OpenAPI 3.1 contracts use `snake_case` JSON properties, nonnegative integer `_cents` fields, explicit version bumps (`0.1.0` to `0.2.0`), documented `404` (`{"error": "claim_not_found"}`) and `503` (`"The claim explanation is not available right now."`) error responses, idempotent adjudication by `claim_id`, and explicit dependency-error propagation without turning failures into successful responses.
- `context/standards/security.md`: `CM-PORTAL` enforces per-customer authorization by comparing caller `customer_id` against `CM-POLICY` `customer_id`, avoids leaking claim existence to non-owners, omits explanation messages, amounts, and claim payloads from logs, and uses synthetic California homeowners fixtures only.
- `context/standards/naming.md`: Preserves `shield-<component>`, `CM-`, `GL-`, `REG-`, `REQ-`, `snake_case`, and `_cents` naming conventions.

## Interfaces and risks

- `CM-CLAIMS` (`contracts/claims-api.yaml` 0.1.0 -> 0.2.0): Additive optional fields (`explanation`, `deductible_cents`, `coverage_cents`) on `Claim`; optional fields without a value are omitted rather than serialized as `null`.
- `CM-PORTAL` (`contracts/portal-api.yaml` 0.1.0 -> 0.2.0): Breaking change adding required `customer_id` input, `requested_cents` and optional `explanation` on `claim`, identical `404` `{"error": "claim_not_found"}`, and `503` dependency failure response.
- Unchanged neighbours: `CM-POLICY` (`0.1.0`, read-only `get_policy`), `CM-BILLING` (`0.1.0`, not called on the explanation path; existing `premium_schedule` dashboard call unchanged), `CM-FRAUD` (`0.1.0`), `CM-UW-RULES` (`0.1.0`).
- Scope boundary risk: `CM-POLICY` exposes no state or insurance-line fields; California homeowners scope is enforced by synthetic fixture selection (`D10`) with no runtime state or line check added.
