# 3-Minute Demo Script — 5-Factor Trading Decision System

**Prep before recording:** Open terminal at repo root with `streamlit run app.py` running in one browser tab and `reports/BACKTEST.md` / `config.yaml` ready in your editor.

---

## 0:00 – 0:25 | Hook & Problem Scope
- **Show:** Repo root + `config.yaml`.
- **Say:** "For Dumroo Hackathon Problem 1, we built a transparent, long-only 5-factor trading decision system on 10 NSE large-cap stocks using daily adjusted OHLCV data from 2016 to 2026. No black-box ML and no backtesting framework — every rule lives in short, typed Python functions and every parameter lives in `config.yaml`. We strictly locked `2025–2026` as unseen test data until we committed and tagged `frozen`."

## 0:25 – 1:00 | Five Factors & Plain-English Decisions
- **Show:** Dashboard **Today** page (with the yellow **halt warning** visible).
- **Say:** "Each stock is scored `-1`, `0`, or `+1` across five causal factors: Trend (`SMA50/200`), skip-month Momentum, 20-day signed Volume, 252-day Volatility percentile, and our own construction — Session Tug-of-War, comparing intraday vs overnight log returns. At equal weights, `>= 3` buys and `<= 0` sells, and every decision gives a plain-English reason. Notice the banner warns honestly that because the latest run hit its 10% drawdown halt, these signals would not be traded."

## 1:00 – 1:45 | Risk Rules & Real Backtest Results
- **Show:** Dashboard **Backtest** page — switch briefly between `Train`, `Validation`, and `Test`.
- **Say:** "Signals at day `t` close fill at day `t+1` open with `0.15%` charges and `0.05%` slippage per side. We size for `1%` equity risk per trade with a fixed `2×ATR14` stop, a `20%` cap, max 5 positions, a `+2%` monthly target that blocks new entries, and a `10%` drawdown halt. In Train we returned `+8.54%` (halted Sept 2019, sitting flat in 2020–2022), Validation `+6.44%` (halted Nov 2024), and the unseen frozen Test returned `-2.72%` versus a flat `+0.47%` benchmark — while cutting max drawdown nearly in half (`-10.35%` vs `-19.50%`). All costs (`3.19%` of capital in Test) exceeded the net loss."

## 1:45 – 2:20 | Trades, Auditability & Post-Test Diagnostic
- **Show:** Dashboard **Trades** page (filter to `GAP_STOP`), then **Factors** page / `reports/BACKTEST.md` ablation table.
- **Say:** "Every trade is auditable down to its entry reason, stop, gap risk, and costs — here's a `GAP_STOP` on `INFY.NS` showing why gaps can exceed the 1% limit (`1.13×`). For factor attribution, because the permanent halt froze `2020–2022` in Train, we added a separate post-test diagnostic with the halt disabled on Train and Validation only. That revealed Trend and Momentum strongly helped, Volume actually helped once the halt was off, and our custom Session factor hurt Validation sharply — proving why honest out-of-sample testing matters."

## 2:20 – 3:00 | Tests, Limits & Wrap-Up
- **Show:** Run `pytest -v` (31 passing tests) and show `git log --oneline --decorate -n 3`.
- **Say:** "We have 31 passing tests covering the test-period lock, strict no-look-ahead truncation, hand-calculated position sizing, gap stops, costs, monthly targets, drawdown halts, and all four dashboard pages. We disclose key limits — survivorship bias, daily bar ordering, gap risk, assumed costs, and a 10-stock universe — and we log every real AI mistake and fix in `AI_LOG.md`. The whole project is reproducible from our GitHub repo."
