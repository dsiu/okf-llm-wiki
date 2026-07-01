---
type: Monitoring Plan
title: API retry observability
description: Metrics and alerts needed to detect unsafe or ineffective client retry behavior.
tags: [api, monitoring, reliability, retries]
timestamp: 2026-06-28T09:30:00Z
created: 2026-06-24
---

# Required metrics

Break retry behavior down by endpoint, client, status code, and attempt number, and capture:

* whether the client obeys `Retry-After`;
* whether retry delays carry jitter;
* attempts made past the five-attempt limit;
* `POST` retries sent without an idempotency key;
* cumulative recovery grouped by attempt.

# Alerting

Raise an alert when aggregate retry traffic stays more than 25 percent above the normal request baseline for five minutes. For reference, the INC-4821 peak reached 41 percent above baseline and pushed recovery out by roughly six minutes.

# Current baseline

The telemetry sample covers 19,800 initial 429 or 503 failures:

* 17,350 (87.6 percent) recovered by attempt three.
* 18,670 (94.3 percent) recovered by attempt five.
* `Retry-After` accompanied 91.4 percent of 429 responses but only 22.8 percent of 503 responses.

This supports holding five attempts as a hard ceiling while treating recovery by attempt three as the main effectiveness signal. Client-side behavior is defined in [[concepts/api-retry-policy|Customer API retry policy]].

# Conformance audit

The SDK audit found one conformant client and two nonconformant ones. Metrics must be segmented by SDK name and version so remediation progress stays measurable; see [[syntheses/retry-client-remediation|Retry client remediation plan]].

# Citations

[1] [[operations/retry-storm-retrospective|Preserved retry-storm retrospective]] — Incident review INC-4821, 2026-06-24.

[2] [[analytics/retry-outcomes.csv|Preserved retry-outcome telemetry]] — Client telemetry extract, 2026-06-27.

[3] [[clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
