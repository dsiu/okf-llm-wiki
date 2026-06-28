---
type: Wiki Schema
title: "Retry Guidance Wiki schema"
description: "Scope and maintenance rules for Retry Guidance Wiki."
tags: [meta, governance]
timestamp: 2026-06-28T10:30:00Z
created: 2026-06-20
---

# Scope

Operational knowledge about retry behavior in a customer-facing API.

## Architecture

* Preserve source-of-truth evidence under sibling `raw/`.
* Compile and maintain OKF knowledge under `wiki/`.
* Cite preserved raw files and canonical external sources from compiled wiki concepts.

## Exclusions

* Internal server implementation details unrelated to client retry behavior.

# Conventions

* Never rewrite existing raw sources during compilation.
* Use Obsidian `[[target|label]]` links for local wiki and raw files.
* Use standard Markdown links only for external URLs.
* Cite raw artifacts and canonical URLs for material external claims.
* Record unresolved disagreements instead of forcing consensus.
* Maintain entity pages for named SDKs whose independent release state affects policy compliance.

# Concept types

* `Concept` - Maintained knowledge about a stable subject.
* `Operational Guidance` - Actionable behavior and safety constraints derived from reviewed evidence.
* `Monitoring Plan` - Metrics, thresholds, and alerts used to verify operational behavior.
* `Entity` - Maintained knowledge about a named entity.
* `Synthesis` - A durable answer, comparison, or analysis.
* `Reference` - Optional analysis of a source when that page adds knowledge.
* `Wiki Schema` - Scope and governance for the wiki.

# Open Questions

* Do non-payments APIs persist idempotency keys for at least 24 hours?
* Do individual API endpoints need tighter retry budgets?
* Which unaudited SDKs and direct integrations contribute material retry traffic?
