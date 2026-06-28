# Lease duration design note

Source: internal architecture review, 2026-06-20.

The storage team recommends a 30-second leader lease. Their test environment observed 99th-percentile pause times below 8 seconds, leaving margin for delayed heartbeats while limiting stale-leader exposure.

The recommendation assumes tightly monitored clocks and requires fencing tokens for writes after lease renewal.
