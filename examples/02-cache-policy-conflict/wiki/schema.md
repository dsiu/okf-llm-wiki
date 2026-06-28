---
type: Wiki Schema
title: "Cache Policy Decision Wiki schema"
description: "Scope and maintenance rules for Cache Policy Decision Wiki."
tags: [meta, governance]
timestamp: 2026-06-28T18:30:00Z
created: 2026-06-27
---

# Scope

Evidence and decisions about cache freshness and origin-load tradeoffs.

## Architecture

* Preserve source-of-truth evidence under sibling `raw/`.
* Compile and maintain OKF knowledge under `wiki/`.
* Cite preserved raw files and canonical external sources from compiled wiki concepts.

## Exclusions

* Cache implementations unrelated to inventory responses.

# Conventions

* Never rewrite existing raw sources during compilation.
* Use Obsidian `[[target|label]]` links for local wiki and raw files.
* Use standard Markdown links only for external URLs.
* Cite raw artifacts and canonical URLs for material external claims.
* Record unresolved disagreements instead of forcing consensus.
* Maintain entity pages for named services whose independent readiness affects a rollout decision.

# Concept types

* `Concept` - Maintained knowledge about a stable subject.
* `Operational Guardrail` - Preconditions, monitoring, and rollback thresholds for a controlled change.
* `Entity` - Maintained knowledge about a named entity.
* `Synthesis` - A durable answer, comparison, or analysis.
* `Reference` - Optional analysis of a source when that page adds knowledge.
* `Wiki Schema` - Scope and governance for the wiki.

# Open Questions

* Does the randomized 10-minute result hold at extreme seasonal peak traffic?
* When will invalidation coverage exceed the 99 percent full-rollout gate?
