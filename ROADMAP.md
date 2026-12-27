# ROADMAP: 5-Factor Trading Decision System

**This is the single source of truth for this project.** It replaces `docs/brief.md` and any earlier plan or summary. Do not look elsewhere for requirements. If something is unclear or looks wrong, ask before coding.

## 0. How the agent must work

1. Read this whole file first.
2. Do one task at a time, in order. After each, run its tests, report results, then **stop and wait for approval**.
3. Tick the task in section 12 and append to `AI_LOG.md`.
4. Never invent data, results or log entries. Report failures plainly.
5. Write simple, typed Python with short functions. The owner must explain and change every line on a live call.
6. Do not add features that are not in this file without asking.

## 1. Problem statement

Dumroo Hackathon 2026, Problem 1 (Finance). Starts 27 Dec 2026 7:00 PM IST, ends 28 Dec 2026 7:00 PM IST.

Design a system that weighs five factors, decides whether to buy, sell or stay out, and backtest it. A smaller system that works is better than a bigger one that does not. Explain what was left out and why.

**Required**
1. Five factors of our choice, with the reason for each, and backtest evidence of whether each helped.
2. A decision engine giving a clear decision and a reason for each trade.
3. A strategy with entry, exit and position size rules.
4. A daily, weekly or monthly profit target, and a maximum loss per trade and overall.
5. A backtest with trading costs, keeping some data unseen until the final test.

**Data:** one product and one market, at least two years of daily data.

**Bonus (tie-breaker only):** one factor of our own or from an unusual data source, with where the idea came from.

**Submit:** working code with setup instructions; backtest report (profit by period, win rate, largest drawdown, results against targets); a short demo; one page covering design, limits, what was left out and why, and an AI log (what AI was used for, what it got wrong, what was changed or rejected).

| Scored on | Points |
|---|---|
| Decision system and factors, with reasons | 25 |
| Backtest quality | 25 |
| Code quality | 20 |
| Risk management | 15 |
| Demo and explanation, with AI log | 15 |

**Final round:** explain the code and make a small change during a 15-minute live call.

**Rules:** AI tools allowed. Historical or simulated data only, no real money. Missing the profit target costs nothing if testing is honest and explained.

## 2. Scope

- NSE India cash equities, daily bars, **long only**, no leverage.
- BUY opens a position, SELL closes it, HOLD keeps it, STAY OUT does nothing.
- Tickers: `RELIANCE.NS, TCS.NS, HDFCBANK.NS, ICICIBANK.NS, INFY.NS, ITC.NS, LT.NS, SBIN.NS, BHARTIARTL.NS, HINDUNILVR.NS`
- These are today's large companies, so results have **survivorship bias**. State this in the report.

## 3. Stack and structure

Python 3.11+, pandas, numpy, yfinance, PyYAML, Streamlit, Plotly, pytest. No backtesting framework. Pin installed versions in `requirements.txt`.

```text
src/
  config.py
  data/      downloader.py  loader.py  validator.py
  factors/   trend.py  momentum.py  volume.py  volatility.py  session.py  registry.py
  engine/    decision.py
  risk/      rules.py
  backtest/  runner.py
  report/    metrics.py  benchmark.py  analysis.py  writer.py
tests/  data/  reports/  docs/
app.py  run.py  config.yaml  requirements.txt
README.md  AI_LOG.md  ONE_PAGE.md  DEMO_SCRIPT.md
```

Each package folder has an `__init__.py`.

Commands: `python -m src.data.downloader`, `python run.py`, `python run.py --final`, `pytest`, `streamlit run app.py`.

## 4. config.yaml

All parameters live here. No magic numbers in code.

```yaml
tickers: [RELIANCE.NS, TCS.NS, HDFCBANK.NS, ICICIBANK.NS, INFY.NS,
          ITC.NS, LT.NS, SBIN.NS, BHARTIARTL.NS, HINDUNILVR.NS]
data:
  start_date: "2016-01-01"
  end_date: "2026-12-24"      # inclusive
  auto_adjust: true
periods:
  train:      ["2018-01-01", "2022-12-31"]
  validation: ["2023-01-01", "2024-12-31"]
  test:       ["2025-01-01", "2026-12-24"]
factors:
  trend:      {fast: 50, slow: 200, weight: 1.0}
  momentum:   {lookback: 126, skip: 21, threshold: 0.05, weight: 1.0}
  volume:     {window: 20, threshold: 0.1, weight: 1.0}
  volatility: {atr_window: 14, rank_window: 252, low_pct: 0.40, high_pct: 0.80, weight: 1.0}
  session:    {window: 20, weight: 1.0}
engine:
  buy_threshold: 3
  exit_threshold: 0
risk:
  capital: 1000000
  risk_per_trade: 0.01
  max_position_pct: 0.20
  max_positions: 5
  atr_stop_multiple: 2.0
  monthly_target: 0.02
  max_drawdown: 0.10
costs:
  charges_per_side: 0.0015
  slippage_per_side: 0.0005
```

Costs are a flat assumption, not verified broker rates. Say so in the report.

## 5. Data rules

- Download with `auto_adjust=True` so open, high, low and close are adjusted alike. yfinance treats `end` as exclusive, so request one day past `end_date`.
- Save one CSV per ticker in `data/` and commit them. Backtests read only these files.
- Data from 2016 is for indicator warm-up. No trades before 2018.
- Report duplicate dates, missing values, zero volume, high < low, days missing compared with other tickers, and daily moves above 20%. Do not silently drop or change rows. Ask how to handle problems.
- **Test lock:** the loader excludes rows from 2025 onwards unless `final=True`. The quality table, plots, tests and dashboard follow the same lock. Tests of the lock use synthetic data.

## 6. Factors

Each returns -1, 0 or +1 per stock per day, using only data up to that day. If there is not enough history, the score is 0.

| Factor | +1 | -1 | Why |
|---|---|---|---|
| Trend | close > SMA200 and SMA50 > SMA200 | close < SMA200 and SMA50 < SMA200 | Trade with the long-term direction |
| Momentum: `close[t-21] / close[t-126] - 1` | above +5% | below -5% | Recent winners may keep winning |
| Volume: sum(sign(close change) × volume) / sum(volume), 20 days | above +0.1 | below -0.1 | Moves backed by volume |
| Volatility: percentile of ATR14/close within past 252 days | percentile <= 0.40 | percentile >= 0.80 | Avoid unusually wild periods |
| Session tug-of-war | intraday > 0 and > overnight | intraday < 0 and < overnight | Separates market-hours moves from opening gaps |

- All other cases score 0.
- ATR14 is the 14-day simple mean of true range.
- Intraday = 20-day sum of `ln(close/open)`. Overnight = 20-day sum of `ln(open/previous close)`.
- Session is our own construction, prompted by published research on overnight and intraday returns. It is a hypothesis to test, not a new discovery or a proven edge.

## 7. Decision engine

- `total` = weighted sum of the five scores.
- No position: BUY if `total >= 3`, otherwise STAY OUT.
- Position held: SELL if `total <= 0`, otherwise HOLD.
- Every decision stores the five scores, total and a plain-English reason.

## 8. Risk and backtest rules

**Daily order**
1. At the open: drawdown-halt liquidation, signal exits, then stops already gapped through (open <= stop, fill at open).
2. At the open: new entries from the previous close's BUY signals.
3. During the day: if low <= stop, exit at the stop. This includes the entry day.
4. At the close: value positions, update the monthly target and drawdown.
5. Compute signals for the next day.

**Fills and costs:** buy price = open × (1 + slippage). Sell price = market or stop price × (1 - slippage). Charges apply to each side's traded value.

**Entry**
- Stop = buy price - 2 × ATR14 from the signal day. It does not trail.
- Risk per share = (buy price - stop) + buy charge per share + estimated sell charge and slippage at the stop.
- Shares = floor(1% × previous close equity / risk per share).
- Also limit to 20% of equity, 5 open positions and available cash. Skip if shares < 1.
- Rank competing signals by total score, then momentum return, then ticker.
- Cash from open exits can be used at the same open. Cash from intraday stops is usable next day.
- Do not re-enter a stock on the day it was exited.

**Monthly target:** +2% measured at the close against the previous month's closing equity (starting capital for the first month). Once hit, no new entries for the rest of that calendar month, even if equity falls back. Open positions keep their exit rules.

**Overall limit:** if closing equity is 10% or more below its peak, sell everything at the next open and halt for the rest of that run.

**Periods:** train, validation and test are separate runs, each starting with Rs 10,00,000, no positions and a fresh peak. Close open positions at the period's last close, with costs.

**Missing bar:** no trade in that stock that day; value it at its last close.

**Exit labels:** SIGNAL, STOP, GAP_STOP, DRAWDOWN_HALT, PERIOD_END.

**Limits that are not guarantees:** gaps can push a loss past 1%, and drawdown past 10%. Report when this happens.

## 9. Evaluation

- Total return, CAGR, Sharpe (daily, × sqrt(252), 0% risk-free), max drawdown, win rate (net P&L > 0), average win and loss, profit factor, trade count, exposure, costs paid.
- Profit by month and year; months that hit and missed 2%; largest single-trade loss.
- Benchmark: equal rupee amounts in all 10 stocks, whole shares, bought at the first open and sold at the last close, with costs.
- Ablation: remove one factor at a time. Buy threshold = ceil(0.6 × number of factors); exit stays <= 0.
- Sensitivity: buy threshold 2, 3, 4 and stop 1.5, 2, 2.5 ATR.
- Do not pick parameters by searching for the best validation result. Report weak factors honestly.

## 10. Tasks

**Task 1: Setup and data.** Structure, config loader, downloader, loader, validator.
Done when: all 10 tickers load, the quality table is shown, the test-lock test passes.

**Task 2: Factors.** Section 6, with a docstring per factor and tests on hand-made data.
Done when: tests pass, including one showing that scores up to date D do not change when later data is removed.

**Task 3: Decision engine.** Section 7.
Done when: any date and ticker can be queried with a reason.

**Task 4: Risk and backtester.** Section 8. Output a trade log and daily equity curve.
Done when: tests cover position size, gap stop, costs, non-negative cash, monthly target and drawdown halt, and 3 trades are shown for hand checking.

**Task 5: Evaluation.** Section 9, train and validation only. `python run.py` writes CSVs, charts and a markdown summary to `reports/`.
Done when: the report says which factors helped, with numbers.

**Task 6: Dashboard.** Streamlit, no trading logic of its own. Pages: Today (scores, decision, reason), Backtest (equity vs benchmark, drawdown, monthly returns, metrics), Trades (filterable), Factors (ablation, sensitivity). Label the data period and "historical simulation". Show nothing after 2024-12-31 until the final run exists. *(Streamlit was later replaced by the React UI in `web/`.)*
Done when: it runs from a fresh clone.

**Task 7: Final test.** The owner approves settings and commits with tag `frozen`. Run `python run.py --final` once. Report train, validation and test side by side. No parameter changes afterwards. If a real bug is found, fix it, rerun and disclose it.

**Task 8: Submission.** README; `reports/BACKTEST.md`; `ONE_PAGE.md` (one page); `DEMO_SCRIPT.md` (3 minutes). Test setup from a clean folder.
- Limits to state: survivorship bias, daily bars hide intraday order, gap risk, drawdown overshoot, assumed costs, only 10 stocks.
- Left out, with reasons: short selling, options, news sentiment, machine learning, live trading, parameter optimisation.
- AI log section uses only real entries from `AI_LOG.md`.

## 11. Time plan (IST)

| Time | Tasks |
|---|---|
| 27 Dec, until 8:30 PM | 1 |
| 8:30 to 10:30 PM | 2, 3 |
| 10:30 PM to 1:30 AM | 4 |
| 1:30 to 7:00 AM | Sleep |
| 28 Dec, 7:00 to 10:00 AM | 5 |
| 10:00 AM to 12:00 PM | 6 |
| 12:00 to 1:00 PM | 7 |
| 1:00 to 5:00 PM | 8 and submit |

If running late, cut in this order: sensitivity, dashboard Factors page, extra chart styling. Never cut tests of look-ahead, the test lock, costs or risk rules.

## 12. Progress

- [x] Task 1: Setup and data
- [x] Task 2: Factors
- [x] Task 3: Decision engine
- [x] Task 4: Risk and backtester
- [x] Task 5: Evaluation
- [x] Task 6: Dashboard
- [x] Task 7: Final test
- [x] Task 8: Submission
