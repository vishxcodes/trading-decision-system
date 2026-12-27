# 5-Factor Trading Decision System

Dumroo Hackathon 2026 — Problem 1 (Finance). A transparent, rule-based 5-factor trading decision system and backtester for NSE India large-cap cash equities (long-only, daily bars, historical simulation only).

> Full setup, evaluation, and submission documentation will be completed in Task 8.  
> See [ROADMAP.md](ROADMAP.md) for the active task-by-task build plan.

## Quick Start (Task 1)

```bash
pip install -r requirements.txt
python -m src.data.downloader   # download & cache OHLCV CSVs in data/
python -m src.data.validator    # print data quality table (test period locked)
pytest                          # run test suite
```
