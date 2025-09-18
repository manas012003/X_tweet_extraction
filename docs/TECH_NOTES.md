
# Technical Notes & Architecture

## Collection Strategies
1) **snscrape**: fast & robust for search queries; respects rate limits by streaming.
2) **Nitter fallback**: distributed mirrors reduce blocking; we rotate instances & UAs.
3) **Playwright (optional)**: human-like scrolling when HTML endpoints change.

Backoff strategy: exponential with jitter; switch mirrors on repeated HTTP 4xx/5xx.

## Data Model
`pipeline/schemas.py` defines `Tweet`, `FeatureRow`, `SignalRow` with a deterministic `dedup_key`.

## Storage
- Parquet partitioning by `date/hour` for incremental appends and point-in-time replays.
- Dedup at write time using `dedup_key` and at processing time before features.

## Text→Signal
- TF-IDF `(1,2)-gram` capped features (#terms = 5k) keeps memory tight.
- Sentiment via VADER with domain boost.
- Engagement/hashtag features -> normalize → z-scores.
- Composite = 0.5*sent + 0.4*eng + 0.1*hash; easy to tune.
- Confidence = inverse bootstrap std per hour (precision proxy).

## Performance & Scale
- Async Nitter collector (connector limit & semaphores).
- Vectorization in `features.py` (sparse TF-IDF saved separately).
- When scaling 10×: increase chunk sizes, persist TF-IDF to disk, shard by hour, and process in Ray/Dask.

## Logging & Testing
- `print` kept minimal for clarity here; use `logging` in production (JSON handlers).
- Unit tests demonstrate schema/clean/dedup sanity checks.
