---
type: Synthesis
title: Inventory cache policy decision frame
description: Evidence for a controlled 10-minute TTL trial and the conditions that keep it safe.
tags: [cache, decision, inventory]
timestamp: 2026-06-28T17:30:00Z
created: 2026-06-27
---

# Answer

Run a controlled trial of a 10-minute TTL with ±20 percent expiry randomization. Do not ship a global 5-minute TTL, and do not keep 30 minutes as the sole option simply because it is today's baseline.

# Why the evidence changed the decision

The [[concepts/cache-ttl|inventory cache TTL concept]] still preserves the original 5-versus-30-minute disagreement. Two newer sources narrow it:

* The support replay projects that 10 minutes lowers sessions stale beyond 10 minutes from 18.6 percent to 2.1 percent.
* The load test shows randomized 10-minute expiry passing at 64 percent peak CPU and 0.2 percent errors, while synchronized 5-minute expiry fails.

# Rollout conditions

Apply [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]]: keep manual purge available, start on a controlled traffic slice, and roll back above the documented CPU or error thresholds. Execute the traffic stages and invalidation gate through [[syntheses/cache-rollout-plan|Inventory cache rollout plan]].

# Remaining uncertainty

This is a trial decision, not a guarantee that 10 minutes is safe at every traffic level. Automatic invalidation covers 96.8 percent of emitted events within two minutes — under the 99 percent gate for full rollout — and the load test used expected peak traffic rather than an extreme seasonal peak.

# Citations

[1] [[product/freshness-target|Preserved product freshness review]] — Product operations review, 2026-06-24.

[2] [[reliability/origin-protection|Preserved reliability capacity review]] — Reliability capacity review, 2026-06-27.

[3] [[analytics/staleness-replay.csv|Preserved staleness replay]] — Support analytics replay, 2026-06-26.

[4] [[reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[5] [[platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
