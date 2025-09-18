
# Qode Market Intelligence – Real‑Time Twitter/X Data Collection & Signal Pipeline

Production‑ready reference implementation to scrape Indian stock market discussions from Twitter/X (no paid APIs), store clean data in Parquet, and compute composite trading signals with confidence intervals.

## Features
- **Multi‑strategy collection**: `snscrape` (primary), **Nitter** HTML scraping via `aiohttp`+`BeautifulSoup` (fallback), optional **Playwright** live scroll (script included).
- **Anti‑bot tactics**: rotating User‑Agents, backoff, jitter, instance rotation, and polite rate limits.
- **Real‑time pipeline**: structured Pydantic models, unicode/emoji handling, dedup via content hash, incremental Parquet writes (partitioned by `date/hour`).
- **Text→Signal**: TF‑IDF features, finance‑weighted VADER sentiment, hashtag/mention/engagement features, rolling z‑scores → **composite signal** + bootstrap **confidence**.
- **Performance**: asyncio collectors; multiprocessing feature extraction; memory‑efficient plotting (reservoir sampling & chunked reading).
- **Scalable**: works locally, in Docker, or on a VM; designed to scale to 10× data.
- **Logging**: structured logs + rotating file handler, JSON log option.
- **Tests**: basic unit tests for cleaning, schema, and deduping.

## Quickstart
```bash
# 0) Python 3.10+ recommended
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1) (Recommended) Verify snscrape is installed
python -m snscrape --help || pip install snscrape

# 2) Collect 2000+ tweets from last 24h (hashtags preset)
python scripts/run_pipeline.py --target 2200 --hours 24 --out data/raw

# 3) Process → Parquet + features → signals
python scripts/run_processing.py --in data/raw --parquet data/parquet --features data/features --signals data/signals

# 4) Visualize memory‑efficient plots
python scripts/run_viz.py --signals data/signals/signals.parquet --out viz_outputs
```

### Notes on Twitter/X scraping
- Primary collector uses **snscrape** (`TwitterSearchScraper`), which is open‑source (no paid API). If it throttles, fallback **Nitter** scraper kicks in (rotates instances).
- Optional **Playwright** script `scripts/collector_playwright.py` supports live infinite scroll when needed.

## Repo Layout
```
collectors/
  x_snscrape.py        # snscrape-based collector
  x_nitter_async.py    # aiohttp+bs4 fallback using Nitter mirrors
pipeline/
  schemas.py           # Pydantic models & schema utils
  clean.py             # normalization, emoji/URL/hashtag handling
  storage.py           # dedup, parquet writer, partitioning
analysis/
  features.py          # TF-IDF & compact embedding features
  signals.py           # composite signal + confidence
viz/
  plotting.py          # memory-efficient charts
scripts/
  run_pipeline.py      # end-to-end collection orchestrator
  run_processing.py    # processing, features, signals
  run_viz.py           # plotting entrypoint
configs/
  sources.yaml         # hashtags, queries, and nitter mirrors
docs/
  TECH_NOTES.md        # architecture & rationale
tests/
  test_clean.py, test_schema.py, test_storage.py
```

## Configuration
Edit **configs/sources.yaml** to customize hashtags, languages, and mirrors.

## Deliverables in this repo
- Full codebase + docs
- Requirements and setup
- Sample outputs (small Parquet & PNGs after running)
- Professional engineering practices (structure, logging, tests)

---

© 2025-09-18 • Built for the Qode Advisors assignment
