# Cache invalidation readiness review

Provenance: Platform readiness review PIR-19, 2026-06-28.

## Named systems

The Inventory Origin Service emits inventory-change events. The Cache Control Service consumes those events, invalidates affected response keys, and exposes the manual purge endpoint.

## Current measurements

* Inventory Origin Service emitted events for 99.4 percent of sampled inventory changes.
* Cache Control Service applied 96.8 percent of emitted events within two minutes.
* Missing coverage came primarily from bulk-import and replay workflows.
* Manual purge succeeded for 496 of 500 synthetic corrections.

## Readiness decision

Automatic invalidation is not ready to replace TTL-based freshness or manual purge. A controlled 10-minute TTL trial may use invalidation as a secondary path, but rollout requires:

1. a 5 percent traffic slice for 24 hours;
2. a 25 percent traffic slice for 48 hours if guardrails hold;
3. event coverage above 99 percent before full rollout;
4. the existing origin CPU and error-rate rollback thresholds;
5. manual purge available throughout the trial.
