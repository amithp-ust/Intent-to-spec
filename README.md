# Shield Insurance Intent-to-Spec workspace

Client-owned workspace for running the UST Intent-to-Spec accelerator for
Shield Insurance.

The accelerator itself remains UST-owned. This repository holds Shield-specific
configuration and, after an Intent-to-Spec session passes its gate, the
canonical Spec Kit feature packages.

## Current contents

- `i2s.profile.yaml`: initial Shield Copilot profile. Model and tool approvals
  are intentionally pending; this profile does not authorize a model run.
- `AGENTS.md`: client-specific instructions for sessions and specification
  changes.
- `specs/`: intentionally empty until a requirement has completed the workflow.

The context repo also currently contains an `i2s.profile.yaml`. Keep the two
profiles aligned until the accelerator setup defines one authoritative location.

## Accelerator setup status

This repository is scaffolding only and is not yet runnable. The following
must be installed from an approved, pinned UST accelerator release:

- Copilot agent and skills
- Spec Kit CLI, UST preset, and extension
- Gate CLI and schemas
- Bootstrap and required validation workflows

Use a reviewed full 40-character accelerator commit SHA when installing. Do
not copy or recreate accelerator-owned files by hand. Validate this profile
against the release's schemas and run its doctor before using the workflow.
Complete client model, tool, CLI, and Copilot policy reviews before any
session or gate execution.

The initial `app_repo` in the profile is `shield-policy-service`. Update it
through an approved profile change when a session targets another Shield
application; cross-repository intents need an explicit set of participating
repositories and owners.

## Creating a feature package

Create `specs/<three-digit-sequence>-<intent-slug>/` only as part of a real
session. The package is produced after the intent has been clarified and the
shared gate passes. Do not add a sample or placeholder feature spec just to
populate the directory.
