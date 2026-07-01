# Inventory cache expiry load test

Provenance: Reliability experiment RLT-88, 2026-06-28.

## Method

The team replayed expected peak inventory traffic against synchronized and randomized cache-expiry schedules. Each run lasted 45 minutes and used the current production origin build.

## Results

| TTL and expiry mode | Peak origin CPU | Origin error rate | Result |
| --- | ---: | ---: | --- |
| 5 minutes, synchronized | 97% | 8.4% | Failed |
| 10 minutes, synchronized | 82% | 1.1% | Marginal |
| 10 minutes, ±20% randomization | 64% | 0.2% | Passed |
| 15 minutes, ±20% randomization | 58% | 0.1% | Passed |
| 30 minutes, current behavior | 44% | 0.1% | Baseline |

The manual purge path succeeded in 496 of 500 synthetic corrections. Automatic invalidation was not tested because it is not production-ready.

## Revised reliability position

Reliability supports a controlled 10-minute TTL rollout only when expiries use ±20 percent randomization. A 5-minute global TTL remains unsafe with current origin capacity.

Rollback the rollout if peak origin CPU exceeds 75 percent for five minutes or the origin error rate exceeds 1 percent.
