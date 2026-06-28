# Update Log

## 2026-06-28

* **Synthesis**: Created [[syntheses/cache-rollout-plan|Inventory cache rollout plan]] from TTL, capacity, and invalidation evidence.
* **Creation**: Added entity pages for [[entities/inventory-origin-service|Inventory Origin Service]] and [[entities/cache-control-service|Cache Control Service]].
* **Ingest**: Added the invalidation readiness review and revised cache policy, guardrails, and decision synthesis.
* **Synthesis**: Revised [[syntheses/cache-policy-decision|Inventory cache policy decision frame]] from an open conflict to a guarded 10-minute trial.
* **Creation**: Added [[concepts/cache-rollout-guardrails|Inventory cache rollout guardrails]].
* **Ingest**: Added support replay data and the expiry load test, narrowing the original TTL disagreement.

## 2026-06-27

* **Synthesis**: Saved [[syntheses/cache-policy-decision|Inventory cache policy decision frame]] without forcing a TTL decision.
* **Ingest**: Added reliability evidence and revised [[concepts/cache-ttl|Inventory cache TTL]] to preserve disagreement.
* **Ingest**: Compiled the product freshness recommendation into [[concepts/cache-ttl|Inventory cache TTL]].
* **Initialization**: Created sibling `raw/` and OKF `wiki/` layers for Cache Policy Decision Wiki.
