---
type: Operational Guidance
title: Customer API retry policy
description: When API clients may retry requests and the required backoff and idempotency safeguards.
tags: [api, reliability, retries]
timestamp: 2026-06-28T09:30:00Z
created: 2026-06-20
---

# Summary

Only transient failures are retryable: HTTP 429 (throttling) and 503 (unavailability). When the server sends `Retry-After`, honor it; otherwise fall back to bounded exponential backoff with jitter.

# Backoff behavior

* Initial delay: 500 milliseconds.
* Multiplier: double the delay after each failed attempt.
* Maximum delay: 8 seconds.
* Jitter: 20 percent randomization.
* Maximum attempts: 5.

# Safety constraints

* `GET` and idempotent `PUT` requests are always safe to retry.
* Retry a `POST` only when it carries a server-persisted idempotency key. The payments gateway retains such keys for 24 hours; retention on other APIs is still unverified.
* Never retry authentication failures, validation failures, or other 4xx responses automatically.

# Evidence updates

Incident INC-4821 reinforced two of these rules. During the outage, clients that used fixed delays or exceeded five attempts amplified traffic and lengthened recovery, which is why jitter and the five-attempt ceiling are mandatory rather than advisory. Telemetry adds supporting scale: 87.6 percent of initial 429 and 503 failures cleared by attempt three and 94.3 percent by attempt five.

Enforcement metrics and recovery tracking live in [[concepts/retry-observability|API retry observability]].

# Client implementation status

[[entities/android-client-sdk|Official Android SDK]] 4.8.0 satisfies this policy. [[entities/ios-client-sdk|Official iOS SDK]] 4.7.2 breaks the jitter and five-attempt rules. Partner Java SDK 2.3.1 ignores `Retry-After` and retries `POST` without idempotency keys.

# Citations

[1] [[engineering/retry-guidance|Preserved API design-review note]] — Payments API design review, 2026-06-20.

[2] [[operations/retry-storm-retrospective|Preserved retry-storm retrospective]] — Incident review INC-4821, 2026-06-24.

[3] [[analytics/retry-outcomes.csv|Preserved retry-outcome telemetry]] — Client telemetry extract, 2026-06-27.

[4] [[clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
