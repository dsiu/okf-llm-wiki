---
type: Concept
title: Inventory cache TTL
description: Competing freshness and origin-protection requirements for inventory-response caching.
tags: [cache, inventory, reliability]
timestamp: 2026-06-28T17:30:00Z
created: 2026-06-24
---

# Shared ground

Both teams agree that cache behavior must balance inventory freshness against origin-service capacity. Both also identify missing operational controls: product relies on manual purge, while reliability says automatic invalidation is not ready.

# Conflicting positions

| Source | Recommendation | Evidence and assumptions |
| --- | --- | --- |
| Product operations | 5-minute TTL | Dashboards should update within 10 minutes, and 30-minute caching produced customer complaints. Assumes manual purge remains available. |
| Reliability | 30-minute TTL | The origin saturated above four times normal cache-miss load. Fleet-wide 5-minute expiry and automatic invalidation remain untested. |

# New evidence

| Source | Finding | Implication |
| --- | --- | --- |
| Support analytics replay | A 10-minute TTL reduced projected sessions stale beyond 10 minutes from 18.6 percent to 2.1 percent. | Ten minutes is likely sufficient for the stated freshness target. |
| Expiry load test | A randomized 10-minute TTL passed at 64 percent peak CPU and 0.2 percent errors; synchronized 5-minute expiry failed. | Ten minutes with randomized expiry is a viable controlled-rollout candidate. |

# Status

The original 5-versus-30-minute conflict is narrowed but not erased. New evidence supports a controlled 10-minute TTL with ±20 percent expiry randomization. It does not support a global 5-minute TTL, and automatic invalidation remains untested. See [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]].

The platform readiness review adds system-level context: [[entities/inventory-origin-service|Inventory Origin Service]] emits 99.4 percent of sampled change events, while [[entities/cache-control-service|Cache Control Service]] applies 96.8 percent within two minutes. Invalidation remains a secondary control during the trial.

# Citations

[1] [[raw/product/freshness-target|Preserved product freshness review]] — Product operations review, 2026-06-24.

[2] [[raw/reliability/origin-protection|Preserved reliability capacity review]] — Reliability capacity review, 2026-06-27.

[3] [[raw/analytics/staleness-replay.csv|Preserved staleness replay]] — Support analytics replay, 2026-06-26.

[4] [[raw/reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[5] [[raw/platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
