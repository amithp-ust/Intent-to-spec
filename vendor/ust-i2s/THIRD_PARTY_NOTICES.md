# Third-party notices

The accelerator's vendoring manifest records UST source provenance; it does not grant a new
license or change the repository's access requirements. Keep approved client demo copies private.

## GitHub Spec Kit

Spec Kit is installed separately in the client specs repository. Its generated upstream
assets are distributed under the MIT license. Retain the upstream license alongside those
assets (the Shield installation uses `LICENSE-SPECKIT`).

Upstream: https://github.com/github/spec-kit

The UST extension and preset in this repository are accelerator contributions, not a
vendored copy of the Spec Kit CLI.

## Python dependencies

PyYAML, jsonschema and their transitive dependencies are installed by the package manager;
their source is not included in accelerator vendor copies. Their upstream licenses apply.
Pytest and Hatchling are development/build dependencies, not UST-owned components.

## Matt Pocock skills: grilling

The interview method in `src/i2s/method/i2s-interview.md` adapts the `grilling` skill,
not the `grill-me` shortcut, from https://github.com/mattpocock/skills at immutable revision
`4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`, path
`skills/productivity/grilling/SKILL.md`.

The upstream MIT license was verified at that revision. Its complete copyright and permission
notice is retained in the method itself so per-repository skills and self-contained agent
profiles preserve it when rendered or copied without this top-level notice file.

UST adaptations limit each round to three questions, omit recommended business answers,
require provenance and explicit deferrals, respect discovery/research authorization, and
confirm shared understanding before the context/gate stages. This does not imply upstream
endorsement, nor does the upstream license change ownership of unrelated accelerator code.
