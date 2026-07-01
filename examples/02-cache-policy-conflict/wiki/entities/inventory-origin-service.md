---
type: Entity
title: Inventory Origin Service
description: The source service whose capacity constrains inventory cache expiry and rollout.
tags: [cache, inventory, service]
timestamp: 2026-06-28T17:00:00Z
created: 2026-06-28
---

# Role

The Inventory Origin Service answers cache misses and emits inventory-change events that [[entities/cache-control-service|Cache Control Service]] consumes.

# Known limits

Under synchronized 5-minute expiry it reached 97 percent CPU and 8.4 percent errors. Under randomized 10-minute expiry it stayed at 64 percent CPU and 0.2 percent errors. It emitted change events for 99.4 percent of sampled updates.

# Relationships

Its capacity ceiling drives [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]], and its staged exposure is defined in [[syntheses/cache-rollout-plan|Inventory cache rollout plan]].

# Citations

[1] [[reliability/origin-protection|Preserved origin protection review]] — Reliability capacity review, 2026-06-27.

[2] [[reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[3] [[platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
