# 3-Minute Demo Script — 5-Factor Trading Decision System

**Prep:** Export JSON (`python -m src.report.export_web`), build (`cd web && npm run build`), and serve with `npm run preview` (`http://127.0.0.1:4173/`). All numbers below are verified directly against `reports/`.

---

## 0:00 – 0:25 | Scope & Overview (`Overview` page)
- **Show:** Open `Overview` on `Train` (`+8.54%`, halted `2019-09-19`), switch to `Validation` (`+6.44%`, halted `2024-11-04`), then `Test` (`-2.72%`, halted `2026-09-08`). Point at the `"Historical simulation"` badge, KPI strip, TradingView equity & drawdown charts, and monthly heatmap (`+2%` target).
- **Say:** "For Dumroo Hackathon Problem 1, we built a transparent, long-only 5-factor trading decision system on 10 NSE large-cap stocks with daily adjusted data from 2016 to 2026. All math runs in Python with zero backtesting framework and every setting lives in `config.yaml`; `2025–2026` stayed strictly locked until we tagged `frozen` (`57137a3`). Train returned `+8.54%` (bench `+125.08%`, halted `2019-09-19`, leaving `2020–2022` flat), Validation `+6.44%` (bench `+37.71%`, halted `2024-11-04`), and unseen Test `-2.72%` vs `+0.47%` benchmark — while cutting max drawdown nearly in half (`-10.35%` vs `-19.50%`)."

## 0:25 – 0:55 | Five Factors & Decision Reasons (`Signals` page)
- **Show:** Click `Signals` — point out the amber halt warning banner, `-1/0/+1` chips, totals, and plain-English reasons across all 10 stocks (`2 BUY`, `8 STAY OUT`).
- **Say:** "Each stock is scored `-1`, `0`, or `+1` across Trend (`SMA50/200`), skip-month Momentum, 20-day signed Volume, 252-day Volatility percentile, and our own Session Tug-of-War construction comparing intraday vs overnight log returns. At equal weights, `>= 3` buys and `<= 0` sells, and every decision explains itself in plain English. Because the latest run hit its 10% drawdown halt, the amber banner warns honestly that signals would not be traded."

## 0:55 – 1:35 | Trade on the Price Chart (`Stock detail` page)
- **Show:** Click `INFY.NS` to open `Stock detail` (on `Test`). Show the TradingView candlestick chart with `BUY`/`SELL`/`GAP_STOP` markers, click the `2026-02-02 → 2026-02-04` `GAP_STOP` trade to highlight the fixed stop line (`₹1,533.16`), scroll to the factor score histogram and trade explanation card (`why entered` / `why exited`).
- **Say:** "Clicking any stock opens its candlestick chart with `BUY`, `SELL`, and stop markers, the selected trade's fixed `2×ATR14` stop line, and the daily factor total below. Here is `INFY.NS` entering `2026-02-02` at `₹1,591.16` with a `₹1,533.16` stop, then gapping down on `2026-02-04` for a `₹-11,662` net loss (`1.13×` the planned 1% risk) — showing real gap risk past fixed stops."

## 1:35 – 1:55 | Filterable Trade Ledger (`Trades` page)
- **Show:** Click `Trades` — filter exit label to `GAP_STOP`, sort by Net P&L, clear filter to show all 41 Test trades (`₹31,929` total costs), and hover the CSV export button.
- **Say:** "The ledger is filterable, sortable, and downloadable as CSV. Flat assumed costs are `0.15%` charges plus `0.05%` slippage per side. In Test, 41 trades incurred `₹31,929` in costs (`3.19%` of starting capital) — more than the `-2.72%` net loss itself."

## 1:55 – 2:25 | Factor Ablation & Sensitivity (`Factors` page)
- **Show:** Click `Factors` — view `Train` Official vs `post-test diagnostic` (halt OFF) bars and table, toggle to `Validation`, then scroll to the `3×3` sensitivity heatmap.
- **Say:** "Train's permanent halt froze `2020–2022` with zero trades, so we ran a separate post-test diagnostic with the halt disabled on Train and Validation only. Trend and Momentum helped in every view; Volume helped once the halt was off (`-9.72%` Train / `-2.59%` Val without it); Volatility protected Train (`-23.33%` without it). Our custom Session factor did not improve Validation in either view (`+17.24%` / `+15.82%` when removed) and was slightly negative in Train halt-off (`+2.56%`)."

## 2:25 – 2:45 | Risk Rules & Known Limits (`Risk & Method` page)
- **Show:** Click `Risk & Method` — scroll cleanly across limits & sizing (`₹10L`, `1%` risk, `20%` cap, max `5` positions, `2×ATR14`, `+2%` monthly target, `10%` drawdown halt), flat costs, splits, limitations, and exclusions.
- **Say:** "Every risk limit, sizing formula, cost assumption, and data split is shown straight from `config.yaml`. We disclose all limits honestly — survivorship bias, daily bar ordering, gap risk, drawdown overshoot, assumed flat costs, and a 10-stock universe — plus why we left out shorting, options, sentiment, ML, live trading, and tuning."

## 2:45 – 3:00 | Real Tests & Frozen Git Tag (Live Output)
- **Show:** Real terminal output captured live from `python -m pytest -v` (`30 passed`), `git log --oneline --decorate -n 5`, and `git show --no-patch --oneline frozen` (`57137a3`).
- **Say:** "All 30 automated tests pass — covering the test-period lock, strict no-look-ahead truncation, exporter lock, sizing, gap stops, costs, monthly targets, and drawdown halt. Tag `frozen` (`57137a3`) remains pinned strictly before the one-time final test. Everything is offline, reproducible, and honest."
