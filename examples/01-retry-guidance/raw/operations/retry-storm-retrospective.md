# Retry storm retrospective

Provenance: Incident review INC-4821, 2026-06-24.

## Summary

A 17-minute dependency outage caused customer API clients to concentrate retries into synchronized bursts. Retry traffic peaked 41 percent above the normal request baseline and prolonged recovery by approximately six minutes.

## Findings

* 41 percent of sampled clients ignored the `Retry-After` header.
* 28 percent used fixed delays without jitter.
* 9 percent continued beyond five attempts.
* Twelve clients retried `POST` requests without idempotency keys; duplicate submissions were blocked by downstream reconciliation but required manual review.
* The payments gateway persists idempotency keys for 24 hours, matching the original design requirement. Retention for other APIs was not verified.

## Agreed actions

* Add client conformance metrics for `Retry-After`, jitter, attempt count, and idempotency-key use.
* Alert when aggregate retry traffic remains more than 25 percent above baseline for five minutes.
* Publish examples that use bounded exponential backoff instead of fixed delays.
