---
type: Operational Guidance
title: Customer API retry policy
description: When API clients may retry requests and the required backoff and idempotency safeguards.
tags: [api, reliability, retries]
timestamp: 2026-06-28T09:30:00Z
created: 2026-06-20
---

# Summary

Retry only transient throttling or availability failures: HTTP 429 and 503. Honor `Retry-After` when supplied; otherwise use bounded exponential backoff with jitter.

# Backoff behavior

* Initial delay: 500 milliseconds.
* Multiplier: 2 after each failed attempt.
* Maximum delay: 8 seconds.
* Jitter: 20 percent.
* Maximum attempts: 5.

# Safety constraints

* Retry `GET` and idempotent `PUT` requests.
* Retry `POST` only with a server-persisted idempotency key. The payments gateway currently retains keys for 24 hours; other APIs still require verification.
* Do not automatically retry authentication failures, validation failures, or other 4xx responses.

# Evidence updates

The INC-4821 retrospective strengthens the jitter and attempt-limit requirements: clients using fixed delays or more than five attempts amplified traffic during recovery. The telemetry sample shows that 87.6 percent of initial 429 and 503 failures recovered by attempt three and 94.3 percent by attempt five.

Operational enforcement and recovery metrics are maintained in [[concepts/retry-observability|API retry observability]].

# Client implementation status

[[entities/android-client-sdk|Official Android SDK]] 4.8.0 conforms to this policy. [[entities/ios-client-sdk|Official iOS SDK]] 4.7.2 violates the jitter and five-attempt requirements. Partner Java SDK 2.3.1 does not honor `Retry-After` and allows retried `POST` without idempotency keys.

# Citations

[1] [[raw/engineering/retry-guidance|Preserved API design-review note]] — Payments API design review, 2026-06-20.

[2] [[raw/operations/retry-storm-retrospective|Preserved retry-storm retrospective]] — Incident review INC-4821, 2026-06-24.

[3] [[raw/analytics/retry-outcomes.csv|Preserved retry-outcome telemetry]] — Client telemetry extract, 2026-06-27.

[4] [[raw/clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
