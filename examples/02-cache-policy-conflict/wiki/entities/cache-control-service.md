---
type: Entity
title: Cache Control Service
description: The service responsible for inventory-cache invalidation and manual purge.
tags: [cache, invalidation, service]
timestamp: 2026-06-28T17:00:00Z
created: 2026-06-28
---

# Role

The Cache Control Service subscribes to change events from [[entities/inventory-origin-service|Inventory Origin Service]], invalidates the affected response keys, and hosts the manual purge endpoint.

# Readiness

It applied 96.8 percent of emitted events within two minutes, with most of the shortfall coming from bulk-import and replay workflows. Manual purge succeeded in 496 of 500 synthetic corrections.

Because coverage is below the 99 percent gate, automatic invalidation acts as a secondary control during the guarded trial rather than a replacement for TTL or manual purge.

# Relationships

Its readiness requirements are captured in [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]] and [[syntheses/cache-rollout-plan|Inventory cache rollout plan]].

# Citations

[1] [[platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.

[2] [[reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.
