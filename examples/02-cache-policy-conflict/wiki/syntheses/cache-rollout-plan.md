---
type: Synthesis
title: Inventory cache rollout plan
description: A staged rollout plan connecting TTL evidence, system readiness, and rollback guardrails.
tags: [cache, inventory, rollout, synthesis]
timestamp: 2026-06-28T18:00:00Z
created: 2026-06-28
---

# Configuration

Ship the 10-minute TTL with ±20 percent expiry randomization chosen in [[syntheses/cache-policy-decision|Inventory cache policy decision frame]].

# Stage 0: Preconditions

* Apply [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]].
* Verify dashboards segment origin CPU, origin errors, cache hit rate, staleness, and invalidation coverage.
* Keep manual purge in [[entities/cache-control-service|Cache Control Service]] available.

# Stage 1: Limited traffic

Run at 5 percent traffic for 24 hours. Roll back if [[entities/inventory-origin-service|Inventory Origin Service]] holds above 75 percent CPU for five minutes or exceeds 1 percent errors.

# Stage 2: Expanded traffic

Raise to 25 percent traffic for 48 hours only if Stage 1 holds. Do not advance to full rollout until invalidation event coverage passes 99 percent.

# Remaining work

Cache Control Service currently applies 96.8 percent of emitted events within two minutes. The bulk-import and replay paths must close most of that gap before full rollout.

# Citations

[1] [[analytics/staleness-replay.csv|Preserved staleness replay]] — Support analytics replay, 2026-06-26.

[2] [[reliability/expiry-load-test|Preserved expiry load test]] — Reliability experiment RLT-88, 2026-06-28.

[3] [[platform/invalidation-readiness|Preserved invalidation readiness review]] — Platform readiness review PIR-19, 2026-06-28.
