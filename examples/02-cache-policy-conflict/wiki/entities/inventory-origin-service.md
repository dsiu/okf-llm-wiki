---
type: Entity
title: Inventory Origin Service
description: The source service whose capacity constrains inventory cache expiry and rollout.
tags: [cache, inventory, service]
timestamp: 2026-06-28T17:00:00Z
created: 2026-06-28
---

# Role

The Inventory Origin Service serves cache misses and emits inventory-change events consumed by [[entities/cache-control-service|Cache Control Service]].

# Known limits

Synchronized 5-minute expiry drove the service to 97 percent CPU and 8.4 percent errors. Randomized 10-minute expiry passed at 64 percent CPU and 0.2 percent errors. The service emitted change events for 99.4 percent of sampled updates.

# Relationships

Its capacity limits are encoded in [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]] and the staged rollout in [[syntheses/cache-rollout-plan|Inventory cache rollout plan]].

# Citations

[1] [[raw/reliability/origin-protection|Preserved origin protection review]] — Reliability capacity review, 2026-06-27.

[2] [[raw/reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[3] [[raw/platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
