---
type: Operational Guardrail
title: Inventory cache rollout guardrails
description: Conditions and rollback thresholds for testing a shorter inventory cache TTL.
tags: [cache, inventory, reliability, rollout]
timestamp: 2026-06-28T17:30:00Z
created: 2026-06-28
---

# Candidate configuration

Test a 10-minute TTL with ±20 percent expiry randomization. Do not roll out a synchronized 10-minute expiry or a global 5-minute TTL.

# Preconditions

* Keep the manual purge path available during the rollout.
* Segment monitoring by cache hit rate, origin CPU, origin error rate, and inventory staleness.
* Start with a controlled traffic slice rather than a fleet-wide change.
* Treat automatic invalidation as secondary until [[entities/cache-control-service|Cache Control Service]] exceeds 99 percent event coverage.

# Rollback thresholds

Rollback if peak origin CPU exceeds 75 percent for five minutes or the origin error rate exceeds 1 percent.

# Evidence

Randomized 10-minute expiry passed the load test at 64 percent peak CPU and 0.2 percent errors. The support-data replay projected that a 10-minute TTL would reduce sessions stale beyond 10 minutes from 18.6 percent to 2.1 percent.

The decision context is maintained in [[concepts/cache-ttl|Inventory cache TTL]] and [[syntheses/cache-policy-decision|Inventory cache policy decision frame]].

The staged execution sequence is maintained in [[syntheses/cache-rollout-plan|Inventory cache rollout plan]].

# Citations

[1] [[raw/analytics/staleness-replay.csv|Preserved staleness replay]] — Support analytics replay, 2026-06-26.

[2] [[raw/reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[3] [[raw/platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
