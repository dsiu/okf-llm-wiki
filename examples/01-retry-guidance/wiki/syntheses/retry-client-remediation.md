---
type: Synthesis
title: Retry client remediation plan
description: Prioritized changes for bringing audited client SDKs into compliance with retry policy.
tags: [api, remediation, retries, sdk]
timestamp: 2026-06-28T10:00:00Z
created: 2026-06-28
---

# Goal

Reduce the synchronized and unsafe retry behavior observed during INC-4821 by bringing shipped client implementations into compliance with [[concepts/api-retry-policy|Customer API retry policy]].

# Priorities

1. Patch [[entities/ios-client-sdk|Official iOS SDK]] to add jitter and reduce its maximum attempts from eight to five.
2. Disable retried `POST` requests in Partner Java SDK 2.3.1 until it implements idempotency keys.
3. Require Partner Java SDK to honor `Retry-After`.
4. Use [[entities/android-client-sdk|Official Android SDK]] 4.8.0 as the reference implementation in documentation and conformance tests.

# Verification

Use [[concepts/retry-observability|API retry observability]] to confirm that updated clients honor `Retry-After`, emit randomized delays, stop at five attempts, and do not retry `POST` without an idempotency key.

# Remaining gap

The audit covers three clients and one week. Other SDKs and direct HTTP integrations remain outside the evidence set.

# Citations

[1] [[raw/clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.

[2] [[raw/operations/retry-storm-retrospective|Preserved retry-storm retrospective]] — Incident review INC-4821, 2026-06-24.

[3] [[raw/analytics/retry-outcomes.csv|Preserved retry-outcome telemetry]] — Client telemetry extract, 2026-06-27.
