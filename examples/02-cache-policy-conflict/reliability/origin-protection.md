# Origin protection review

Provenance: Reliability capacity review, 2026-06-27.

The origin service saturated during the latest load test when cache misses exceeded four times the normal rate. Automatic cache invalidation is not yet deployed, and the team has not tested the origin under a fleet-wide 5-minute expiry cycle.

Reliability recommends retaining the 30-minute TTL until capacity tests and invalidation controls are complete. The review acknowledges that this does not meet the product team's 10-minute freshness target.
