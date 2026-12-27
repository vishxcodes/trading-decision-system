# 3-Minute Demo Script — 5-Factor Trading Decision System

**Prep:** Start the React terminal (`cd web && npm run dev`, open `http://localhost:5173/`) and keep `config.yaml` and `reports/BACKTEST.md` open in your editor. *(Streamlit fallback: `streamlit run app.py`.)*

---

## 0:00 – 0:30 | Scope & Overview (`Overview` page)
- **Show:** `Overview` — switch `Train` → `Validation` → `Test`, pointing at the `"Historical simulation"` badge and halt markers on TradingView charts.
- **Say:** "For Dumroo Hackathon Problem 1, we built a transparent, long-only 5-factor trading system on 10 NSE large-cap stocks with daily adjusted data from 2016 to 2026. All math runs in Python with zero backtesting framework and every parameter lives in `config.yaml`; `2025–2026` was strictly locked until we tagged `frozen`. In Train we returned `+8.54%` (halted Sept 2019, leaving 2020–2022 flat), Validation `+6.44%` (halted Nov 2024), and the unseen Test `-2.72%` vs a flat `+0.47%` benchmark while cutting max drawdown nearly in half (`-10.35%` vs `-19.50%`)."

## 0:30 – 1:05 | Signals & Halt Warning (`Signals` page)
- **Show:** Click `Signals` — point out the amber halt warning banner, `-1/0/+1` chips, totals, and plain-English reasons.
- **Say:** "Each stock is scored `-1`, `0`, or `+1` on Trend, skip-month Momentum, signed Volume, Volatility regime, and our own Session Tug-of-War construction. At equal weights, `>= 3` buys and `<= 0` sells. Notice the amber banner warns honestly that because the latest run is halted, these signals would not be traded."

## 1:05 – 1:45 | Candlestick & Trade Explanations (`Stock detail` page)
- **Show:** Click a ticker row (e.g., `INFY.NS` or `ICICIBANK.NS`) to open `Stock detail`; click one trade row to highlight its fixed stop price line and reasons card.
- **Say:** "Clicking any stock opens its TradingView candlestick chart with `BUY`/`SELL`/stop markers, the selected trade's fixed `2×ATR14` stop line, and the daily factor score histogram below. Every trade shows why it was entered and why it exited — including `GAP_STOP` cases where overnight gaps pushed realized loss slightly past the `1%` limit."

## 1:45 – 2:10 | Trade Ledger (`Trades` page)
- **Show:** Click `Trades` — filter by exit label (e.g., `GAP_STOP`), sort by Net P&L, point at the CSV download button.
- **Say:** "The full ledger is filterable, sortable, and downloadable as CSV. Costs are `0.15%` charges plus `0.05%` slippage per side — in Test, costs totaled `₹31,929` (`3.19%` of capital), more than the `-2.72%` net loss itself."

## 2:10 – 2:40 | Factor Attribution (`Factors` page)
- **Show:** Click `Factors` — toggle `Train` and `Validation`, point at the Official vs `post-test diagnostic` bars and the `3×3` sensitivity heatmap.
- **Say:** "Because Train's permanent halt froze `2020–2022`, we added a separate post-test diagnostic with the halt disabled on Train and Validation only. Together they show Trend and Momentum helped in all views, Volume helped once the halt was off, Volatility protected Train, and our custom Session factor did not improve Validation in either view and was slightly negative in Train halt-off."

## 2:40 – 3:00 | Verification & Limits (`Risk & Method` + terminal)
- **Show:** Briefly glance at `Risk & Method`, then run `pytest -v` (`33 passed`) and `git log --oneline --decorate -n 3`.
- **Say:** "We have 33 passing tests covering the test-period lock, strict no-look-ahead truncation, exporter lock, sizing, stops, costs, and UI smoke checks. The React app works fully offline with local fonts and exported JSON, Streamlit remains as a fallback, and all limits and AI mistakes are documented honestly in `ONE_PAGE.md` and `AI_LOG.md`."
