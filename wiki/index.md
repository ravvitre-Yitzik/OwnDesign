# Wiki index

Project memory for Atelier. Rules for maintaining it are in [`../CLAUDE.md`](../CLAUDE.md).

## Project

- [overview.md](overview.md): what the product is, what is built, what comes next.
- [decisions.md](decisions.md): decisions made by the user and by Claude, with reasons.
- [open-items.md](open-items.md): known gaps, deferred work and unanswered product questions.

## Specifications

- [../specs/plan-export.md](../specs/plan-export.md): plan export to PNG, PDF and DXF (a contributor's proposal from pull request #9; the product decisions in it are not yet the owner's, technical validation pending).
- [../specs/item-detection.md](../specs/item-detection.md): recognising furniture in a client's "Item I own" photos with RF-DETR on the server (a contributor's proposal; its decisions in section 13 await the owner).

## Features

- [walk-paths.md](walk-paths.md): "How we move": walking paths traced from a short video with YOLOv8 in the browser, and notes on them.

## Engineering

- [architecture.md](architecture.md): how frontend, backend and Supabase fit together; access model; plan geometry.
- [advisor.md](advisor.md): the AI advisor: who can use it, the streaming protocol, limits, what is and is not stored or logged, what is not verified.
- [security.md](security.md): tenant isolation, review findings and what was fixed.
- [deployment.md](deployment.md): the Railway project, its two environments and four services, variables by name, how to roll back.
- [testing.md](testing.md): the test suites, how to run them, what they cover and what they do not.
- [deployment.md](deployment.md): the Railway environments, services, variables and how to check a deployment.

## Design

- [design.md](design.md): the Stitch design system, the eight screens and their state, rules for turning a screen into a page.
- [accessibility.md](accessibility.md): WCAG 2.2 AA target, Israeli standard notes, what is done and what is not.

## History

- [log.md](log.md): append-only record of every action in the project.
