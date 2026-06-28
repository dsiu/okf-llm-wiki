---
type: Entity
title: Cache Control Service
description: The service responsible for inventory-cache invalidation and manual purge.
tags: [cache, invalidation, service]
timestamp: 2026-06-28T17:00:00Z
created: 2026-06-28
---

# Role

The Cache Control Service consumes change events from [[entities/inventory-origin-service|Inventory Origin Service]], invalidates response keys, and provides manual purge.

# Readiness

It applied 96.8 percent of emitted events within two minutes. Bulk-import and replay workflows account for most missing coverage. Manual purge succeeded in 496 of 500 synthetic corrections.

Automatic invalidation is therefore a secondary control during the guarded trial, not a replacement for TTL or manual purge.

# Relationships

Readiness requirements are captured in [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]] and [[syntheses/cache-rollout-plan|Inventory cache rollout plan]].

# Citations

[1] [[raw/platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.

[2] [[raw/reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.
