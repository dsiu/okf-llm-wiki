---
type: Synthesis
title: Retry client remediation plan
description: Prioritized changes for bringing audited client SDKs into compliance with retry policy.
tags: [api, remediation, retries, sdk]
timestamp: 2026-06-28T10:00:00Z
created: 2026-06-28
---

# Goal

Curb the synchronized, unsafe retry behavior seen during INC-4821 by bringing shipped client implementations into line with [[concepts/api-retry-policy|Customer API retry policy]].

# Priorities

1. Patch [[entities/ios-client-sdk|Official iOS SDK]] to add jitter and cut its maximum attempts from eight to five.
2. Block retried `POST` requests in Partner Java SDK 2.3.1 until it supports idempotency keys.
3. Make Partner Java SDK honor `Retry-After`.
4. Adopt [[entities/android-client-sdk|Official Android SDK]] 4.8.0 as the documented reference implementation and conformance-test baseline.

# Verification

Confirm each fix through [[concepts/retry-observability|API retry observability]]: updated clients must honor `Retry-After`, emit randomized delays, stop at five attempts, and never retry `POST` without an idempotency key.

# Remaining gap

The audit spans three clients over a single week. Other SDKs and direct HTTP integrations are still outside the evidence set.

# Citations

[1] [[clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.

[2] [[operations/retry-storm-retrospective|Preserved retry-storm retrospective]] — Incident review INC-4821, 2026-06-24.

[3] [[analytics/retry-outcomes.csv|Preserved retry-outcome telemetry]] — Client telemetry extract, 2026-06-27.
