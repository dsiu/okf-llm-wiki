---
type: Monitoring Plan
title: API retry observability
description: Metrics and alerts needed to detect unsafe or ineffective client retry behavior.
tags: [api, monitoring, reliability, retries]
timestamp: 2026-06-28T09:30:00Z
created: 2026-06-24
---

# Required metrics

Segment retry behavior by endpoint, client, status code, and attempt number. Record:

* whether clients honor `Retry-After`;
* whether retry delays include jitter;
* attempts beyond the five-attempt limit;
* retried `POST` requests without idempotency keys;
* cumulative recovery by attempt.

# Alerting

Alert when aggregate retry traffic remains more than 25 percent above the normal request baseline for five minutes. The incident peak reached 41 percent above baseline and delayed service recovery.

# Current baseline

The telemetry sample contains 19,800 initial 429 or 503 failures:

* 17,350 requests, or 87.6 percent, recovered by attempt three.
* 18,670 requests, or 94.3 percent, recovered by attempt five.
* `Retry-After` was present for 91.4 percent of 429 responses but only 22.8 percent of 503 responses.

These results support keeping five attempts as a hard ceiling while treating recovery by attempt three as the primary effectiveness measure. See [[concepts/api-retry-policy|Customer API retry policy]] for client behavior.

# Conformance audit

The SDK audit identifies one conformant client and two nonconformant clients. Monitoring must segment results by SDK name and version so remediation progress is measurable. See [[syntheses/retry-client-remediation|Retry client remediation plan]].

# Citations

[1] [[raw/operations/retry-storm-retrospective|Preserved retry-storm retrospective]] — Incident review INC-4821, 2026-06-24.

[2] [[raw/analytics/retry-outcomes.csv|Preserved retry-outcome telemetry]] — Client telemetry extract, 2026-06-27.

[3] [[raw/clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
