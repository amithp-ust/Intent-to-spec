# Application context

This repository is the authority on business terms, components and standards for <application>.

- `context/glossary.yaml`: business terms with stable IDs (GL-NNNN). Use these IDs in every requirement.
- `context/component-map.yaml`: which components own which paths and terms (CM-...).
- `context/standards/`: one markdown file per topic, numbered rules (STD-AAA-NN).
- `context/scope.yaml`: regions, regulated data classes and the regulation register (REG-XX-NN).

Agents working from this repository must not assume. Every fact in a spec comes from the owner, from this
context or the code, from a document the owner provided, or from public research the owner confirmed.
Report any dependency found in code that `component-map.yaml` does not list.

Never put production data, member data or PHI here. Examples must be synthetic.
