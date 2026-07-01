# Inventory freshness target

Provenance: Product operations review, 2026-06-24.

Inventory dashboards should reflect source-system changes within 10 minutes. Customer support recorded repeated complaints when the dashboard cache used a 30-minute TTL during high-volume restocking periods.

Product operations recommends a 5-minute TTL for inventory responses. The recommendation assumes the existing manual purge endpoint remains available for urgent corrections.
