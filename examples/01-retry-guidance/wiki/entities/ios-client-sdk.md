---
type: Entity
title: Official iOS SDK
description: A customer API client requiring retry jitter and attempt-limit remediation.
tags: [api, ios, sdk]
timestamp: 2026-06-28T09:00:00Z
created: 2026-06-28
---

# Current state

Version 4.7.2 honors `Retry-After` and requires idempotency keys for retried `POST` requests, but it omits jitter and allows up to eight attempts. Those two gaps put it out of compliance with [[concepts/api-retry-policy|Customer API retry policy]].

# Required change

Introduce jitter and lower the hard attempt ceiling from eight to five before the next release. Progress is tracked in [[syntheses/retry-client-remediation|Retry client remediation plan]].

# Citations

[1] [[clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
