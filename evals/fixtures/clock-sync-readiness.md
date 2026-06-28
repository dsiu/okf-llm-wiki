# Regional clock sync readiness

Source: platform readiness review, 2026-06-28.

The Regional Clock Sync Service keeps node clocks within a bounded skew. It is released and operated independently by the platform team, separately from the storage and reliability groups.

## Current coverage

* Deployed and monitored in 3 of 5 regions.
* Median observed clock skew is 4 milliseconds where the service is deployed.
* The two remaining regions, ap-south and sa-east, have no skew monitoring yet.

## Bearing on the lease decision

The architecture group's 30-second lease assumes tightly monitored clocks. The reliability group's 90-second recommendation cited missing clock monitoring in some regions. Lease duration cannot be finalized until the Regional Clock Sync Service reaches full regional coverage.
