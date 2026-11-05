---
name: i2s-context
description: Draw the context diagram and resolve every business term to a glossary ID. Use after the interview and before the clarity review.
---
# Context check

1. From `context/component-map.yaml`, pick the components the requirement touches.
2. Read their `paths` and `entry_points` in the application repo. Note the code that would
   change, the interfaces involved, and anything that conflicts with `context/standards/`.
3. Write a Mermaid diagram of the actors, the touched components and their neighbours
   (`shared_with`) to `context.mmd` in the feature folder.
4. List every business term used in `interview.md`. Resolve each to a glossary ID. A term that
   does not resolve is written `NEW-TERM: <term>`; it becomes a gap for the gate.
5. Add the glossary, component and standard IDs to each requirement's `Refs:` line.
6. Run `i2s context check <context dir>` if you changed anything under `context/`.

Do not edit the glossary or component map yourself. Raise new terms as issues for the domain architect.
