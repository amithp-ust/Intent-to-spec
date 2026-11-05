# Shield Intent-to-Spec workspace instructions

Read `i2s.profile.yaml` and the applicable files in
`amithp-ust/shield-context` before starting a session. Use the context repo's
glossary, component map, scope, and standards as the shared source of context.

Do not run a model or gate until the client has approved the required models,
tools, provider terms, and CLI configuration, and the installed accelerator
doctor passes. A pending or empty approval list means execution is blocked.

Record the business owner's intent in their own words. Do not invent business
rules; settle decisions with the owner or mark them deferred with provenance.
Use synthetic data only. Never copy production data, credentials, or regulated
records into this repository.

Create a feature folder under `specs/<three-digit-sequence>-<intent-slug>/`
only during an actual Intent-to-Spec session. Do not create placeholder feature
specs. The canonical package is created after the gate passes and reviewed by
the client; agents must not merge pull requests.

The accelerator's agent, skills, gate, Spec Kit preset/extension, and schemas
are UST-owned. Install them only from an approved pinned release; do not
reimplement or edit them in this client repository.
