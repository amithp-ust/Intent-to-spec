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
