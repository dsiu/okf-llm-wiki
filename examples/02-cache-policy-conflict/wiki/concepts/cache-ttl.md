---
type: Concept
title: Inventory cache TTL
description: Competing freshness and origin-protection requirements for inventory-response caching.
tags: [cache, inventory, reliability]
timestamp: 2026-06-28T17:30:00Z
created: 2026-06-24
---

# Shared ground

Both teams accept the same underlying tradeoff: caching must keep inventory data fresh without overwhelming origin-service capacity. Both also flag a missing operational control — product depends on the manual purge endpoint, and reliability notes that automatic invalidation is not yet ready.

# Conflicting positions

| Source | Recommendation | Evidence and assumptions |
| --- | --- | --- |
| Product operations | 5-minute TTL | Dashboards must refresh within 10 minutes; 30-minute caching drew customer complaints during restocking. Assumes manual purge stays available. |
| Reliability | 30-minute TTL | The origin saturated once cache misses passed four times normal load. Fleet-wide 5-minute expiry and automatic invalidation are both untested. |

# New evidence

| Source | Finding | Implication |
| --- | --- | --- |
| Support analytics replay | A 10-minute TTL cut projected sessions stale beyond 10 minutes from 18.6 percent to 2.1 percent. | Ten minutes likely satisfies the freshness target. |
| Expiry load test | A randomized 10-minute TTL passed at 64 percent peak CPU and 0.2 percent errors, while synchronized 5-minute expiry failed. | Ten minutes with randomized expiry is a viable controlled-rollout candidate. |

# Status

The 5-versus-30-minute conflict is narrowed, not erased. The evidence now favors a controlled 10-minute TTL with ±20 percent expiry randomization; it does not endorse a global 5-minute TTL, and automatic invalidation is still untested. Rollout conditions are maintained in [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]].

The platform readiness review supplies system-level context: [[entities/inventory-origin-service|Inventory Origin Service]] emits change events for 99.4 percent of sampled updates, and [[entities/cache-control-service|Cache Control Service]] applies 96.8 percent of them within two minutes. Invalidation stays a secondary control during any trial.

# Citations

[1] [[product/freshness-target|Preserved product freshness review]] — Product operations review, 2026-06-24.

[2] [[reliability/origin-protection|Preserved reliability capacity review]] — Reliability capacity review, 2026-06-27.

[3] [[analytics/staleness-replay.csv|Preserved staleness replay]] — Support analytics replay, 2026-06-26.

[4] [[reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[5] [[platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
