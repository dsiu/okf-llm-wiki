---
type: Entity
title: Official Android SDK
description: The conformant reference implementation for customer API retry behavior.
tags: [android, api, sdk]
timestamp: 2026-06-28T09:00:00Z
created: 2026-06-28
---

# Current state

Version 4.8.0 meets the full retry profile: it honors `Retry-After`, adds jitter, halts after five attempts, and demands an idempotency key before retrying a `POST`.

# Role

Treat this SDK as the reference implementation of [[concepts/api-retry-policy|Customer API retry policy]]. Its emitted metrics should be the baseline against [[concepts/retry-observability|API retry observability]] and the fixes tracked in [[syntheses/retry-client-remediation|Retry client remediation plan]].

# Citations

[1] [[clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
