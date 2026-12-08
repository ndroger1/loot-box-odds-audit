
## Snapshot gap: publisher pages vs charts (pilot only)

- Charts and store pages (iOS pilot) were collected on 2026-11-22.
- Publisher sites were crawled on 2026-12-07 (SNAPSHOT_DATE 2026-12-07), 15 days later, because the first crawl returned zero pages (Scrapy 2.20 no longer calls start_requests).
- Publisher-side codes can reflect pages as they stood on 2026-12-07, not on the chart date. This breaks the single-snapshot rule and is acceptable for the pilot only; the real run must collect everything on one date.
- Crawl ran with the start() fix and a per-site page cap enforced on queued requests (max_pages_per_seed 300).
