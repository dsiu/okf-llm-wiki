# Customer API retry guidance

Provenance: Payments API design review, 2026-06-20.

Clients may retry HTTP 429 and 503 responses. They should honor `Retry-After` when it is present; otherwise, start exponential backoff at 500 milliseconds, double the delay after each failure, cap the delay at 8 seconds, and add 20 percent random jitter. Stop after five attempts.

Retries are safe by default for `GET` and idempotent `PUT` requests. A `POST` may be retried only when it carries an idempotency key that the server persists for at least 24 hours.

Authentication failures, validation failures, and other 4xx responses must not be retried automatically.
