---
type: Operational Guardrail
title: Inventory cache rollout guardrails
description: Conditions and rollback thresholds for testing a shorter inventory cache TTL.
tags: [cache, inventory, reliability, rollout]
timestamp: 2026-06-28T17:30:00Z
created: 2026-06-28
---

# Candidate configuration

Trial a 10-minute TTL with ±20 percent expiry randomization. Do not deploy a synchronized 10-minute expiry or a global 5-minute TTL.

# Preconditions

* Keep the manual purge path available throughout the rollout.
* Segment monitoring by cache hit rate, origin CPU, origin error rate, and inventory staleness.
* Begin with a controlled traffic slice rather than a fleet-wide switch.
* Treat automatic invalidation as a secondary control until [[entities/cache-control-service|Cache Control Service]] passes 99 percent event coverage.

# Rollback thresholds

Roll back if peak origin CPU stays above 75 percent for five minutes or the origin error rate exceeds 1 percent.

# Evidence

Randomized 10-minute expiry cleared the load test at 64 percent peak CPU and 0.2 percent errors. The support replay projected that a 10-minute TTL would drop sessions stale beyond 10 minutes from 18.6 percent to 2.1 percent.

The surrounding decision context lives in [[concepts/cache-ttl|Inventory cache TTL]] and [[syntheses/cache-policy-decision|Inventory cache policy decision frame]]. The staged execution sequence lives in [[syntheses/cache-rollout-plan|Inventory cache rollout plan]].

# Citations

[1] [[analytics/staleness-replay.csv|Preserved staleness replay]] — Support analytics replay, 2026-06-26.

[2] [[reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[3] [[platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
