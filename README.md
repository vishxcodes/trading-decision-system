# 5-Factor Trading Decision System

Dumroo Hackathon 2026 — Problem 1 (Finance). A transparent, rule-based 5-factor trading decision system and custom daily backtester for 10 NSE India large-cap cash equities (**long-only**, daily bars, **historical simulation only** — no real money, no live trading).

## Repository & Frozen State

- **GitHub:** https://github.com/vishxcodes/trading-decision-system
- **Tag `frozen` (`57137a3`):** exact code, `config.yaml`, tests, and cached CSVs committed **before** unlocking the `2025–2026` test period.
- **No parameters were changed** after seeing validation or test results.

## Setup

Requires Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Commands

All commands run from the repository root:

```bash
# 1. Run all unit, no-look-ahead, test-lock, and Streamlit smoke tests
pytest -v

# 2. Check cached data quality (2016–2024 locked view)
python -m src.data.validator

# 3. Run evaluation on train & validation only (2025+ test period stays locked)
python run.py

# 4. Run post-test diagnostic (train & validation only, drawdown halt disabled)
python -m src.report.diagnostic

# 5. Launch the read-only 4-page Streamlit dashboard (fallback UI)
streamlit run app.py

# 6. Export JSON for the React research terminal (`web/`) and run it offline
python -m src.report.export_web
cd web && npm install && npm run dev    # dev server (http://localhost:5173)
cd web && npm run build                 # typecheck + production build

# 7. Query one stock's decision & plain-English reason for any allowed date
python -c "from src.engine.decision import query_decision; print(query_decision('TCS.NS', '2024-12-31').reason)"

# (Optional) Re-download cached CSVs from yfinance (needs internet; CSVs are already committed in data/)
python -m src.data.downloader

# (Final test — already executed once from tag `frozen`; outputs saved in reports/)
python run.py --final
```

> **Note:** Running `python run.py` without `--final` overwrites `reports/summary.md` and `reports/metrics_summary.csv` with the train+validation-only view. Saved official final outputs (including `test`) are committed in `reports/`.

## Project Structure

```text
config.yaml       # Single source of truth for universe, splits, factors, engine, risk, costs, evaluation
data/             # 10 cached split/dividend-adjusted NSE OHLCV CSVs (2016-01-01 to 2026-12-24)
reports/          # Official CSVs, post-test diagnostic CSVs, summary.md, BACKTEST.md, HTML charts
src/
  config.py       # Typed config loader
  data/           # downloader.py, loader.py (test lock), validator.py
  factors/        # trend.py, momentum.py, volume.py, volatility.py, session.py, registry.py
  engine/         # decision.py (weighted score + plain-English reason)
  risk/           # rules.py (slippage, fixed ATR stop, sizing, target, drawdown limit)
  backtest/       # runner.py (event-by-event daily simulator)
  report/         # metrics.py, benchmark.py, analysis.py, diagnostic.py, writer.py
tests/            # pytest suites (data lock, no look-ahead, engine, risk/backtest, report, UI smoke)
app.py            # Read-only Streamlit dashboard (Today, Backtest, Trades, Factors)
run.py            # CLI entry point (supports --final)
ONE_PAGE.md       # One-page submission summary (design, limits, exclusions, AI log)
DEMO_SCRIPT.md    # 3-minute demo walkthrough
AI_LOG.md         # Full chronological AI usage & mistake log
ROADMAP.md        # Single-source-of-truth specification & task checklist
```

## Key Documents

- [reports/BACKTEST.md](reports/BACKTEST.md) — full backtest report, target results, official vs post-test no-halt ablation, sensitivity, assumptions, and limits.
- [ONE_PAGE.md](ONE_PAGE.md) — one-page overview for judging.
- [DEMO_SCRIPT.md](DEMO_SCRIPT.md) — 3-minute walkthrough script.
- [AI_LOG.md](AI_LOG.md) — real chronological log of AI usage, mistakes found, and fixes.
- [PROJECT_GUIDE.md](PROJECT_GUIDE.md) — detailed module-by-module guide and live-call cheat sheet.

## Disclaimer

Historical simulation only. Uses today's 10 large-cap NSE stocks (survivorship bias) and assumed flat transaction costs. Not financial advice and not for real-money trading.
