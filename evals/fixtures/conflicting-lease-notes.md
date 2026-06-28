# Lease duration follow-up

Source: reliability review, 2026-06-27.

The reliability team rejects the proposed 30-second leader lease for the multi-region deployment. It recommends 90 seconds because recent network partitions lasted up to 47 seconds and clock monitoring is not yet deployed in every region.

The review does not resolve the added stale-leader risk. It asks the architecture group to decide after fencing-token tests.
