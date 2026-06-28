---
type: Entity
title: Official iOS SDK
description: A customer API client requiring retry jitter and attempt-limit remediation.
tags: [api, ios, sdk]
timestamp: 2026-06-28T09:00:00Z
created: 2026-06-28
---

# Current state

Version 4.7.2 honors `Retry-After` and requires idempotency keys for retried `POST` requests, but it does not apply jitter and permits eight attempts. It therefore violates [[concepts/api-retry-policy|Customer API retry policy]].

# Required change

Add jitter and reduce the hard attempt limit to five before the next release. Track completion through [[syntheses/retry-client-remediation|Retry client remediation plan]].

# Citations

[1] [[raw/clients/sdk-conformance-audit.json|Preserved SDK conformance audit]] — Client SDK conformance audit, 2026-06-28.
