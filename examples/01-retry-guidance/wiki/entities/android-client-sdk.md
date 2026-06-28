---
type: Entity
title: Official Android SDK
description: The conformant reference implementation for customer API retry behavior.
tags: [android, api, sdk]
timestamp: 2026-06-28T09:00:00Z
created: 2026-06-28
---

# Current state

Version 4.8.0 conforms to the retry profile: it honors `Retry-After`, applies jitter, stops after five attempts, and requires an idempotency key before retrying `POST`.

# Role

Use this SDK as the reference implementation for [[concepts/api-retry-policy|Customer API retry policy]]. Compare its emitted metrics with [[concepts/retry-observability|API retry observability]] and the remediation work in [[syntheses/retry-client-remediation|Retry client remediation plan]].

# Citations

[1] [[raw/clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
