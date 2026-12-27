# Complete Project Guide — 5-Factor Trading Decision System

This document explains everything built in this repository from start to finish: the problem, tools and libraries used, architecture, every module and formula, exact backtest rules, real results, mistakes caught along the way, how to run everything, and how to modify the code live on a call.

> **Status:** Tasks 0–7 are complete, git-frozen (`frozen` tag `57137a3`), evaluated once on the locked test set (`5803433`), and pushed to https://github.com/vishxcodes/trading-decision-system. **Task 8 (Submission files & clean-folder test)** is the remaining roadmap task.

---

## 1. Project Overview & Scope

- **Event:** Dumroo Hackathon 2026 — Problem 1 (Finance), 24 hours.
- **Goal:** Design a transparent system that weighs **five factors**, decides `BUY`, `SELL`, `HOLD`, or `STAY OUT`, enforces explicit risk limits and profit targets, and honestly backtests performance with trading costs and an unseen test set.
- **Product & Market:** Cash equities on **NSE India**, daily OHLCV bars, **long-only** (no short selling, no leverage, no options, no live trading, no real money).
- **Universe (10 `.NS` tickers):**  
  `RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`, `ICICIBANK.NS`, `INFY.NS`, `ITC.NS`, `LT.NS`, `SBIN.NS`, `BHARTIARTL.NS`, `HINDUNILVR.NS`
  *(These are today's large companies, so historical results have survivorship bias.)*
- **Data Splits:**

| Split | Date Range | Purpose |
|---|---|---|
| Warm-up | `2016-01-01` to `2017-12-31` | Indicators only (SMA200, 252-day vol rank, momentum). Zero trades. |
| Train | `2018-01-01` to `2022-12-31` | Strategy verification & evaluation. |
| Validation | `2023-01-02` to `2024-12-31` | Out-of-sample check (**no parameter tuning performed**). |
| Test | `2025-01-01` to `2026-12-24` | Strictly locked until `git tag frozen` and one-time `python3 run.py --final`. |

### Non-Negotiable Engineering Rules Followed
1. **No look-ahead bias:** Signals at the close of day `t` use only data `<= t`, and fill at the open of day `t+1`.
2. **Test-period lock:** Loader rejects rows `>= 2025-01-01` unless `final=True`. Dashboard hides everything after `2024-12-31` unless `reports/equity_test.csv` exists.
3. **Config-driven:** Every ticker, date split, window, threshold, weight, capital limit, stop multiple, and cost lives in `config.yaml` — no magic numbers in code.
4. **Simple, typed Python:** Small, readable functions with type hints and no heavy backtesting framework so every line can be explained and edited in a 15-minute live call.
5. **Tests with every module:** 30 automated tests covering data, test lock, factors, no-look-ahead truncation, decision engine, risk/backtest rules, reporting, and web JSON export locking.
6. **Honest reporting:** Weak results, data quirks, and AI mistakes are documented plainly without tuning or cherry-picking.

---

## 2. Tools, Tech Stack & Libraries Used

**No backtesting framework** (like Backtrader, VectorBT, or Zipline) was used — the entire simulator is custom, auditable Python.

| Tool / Library | Version | Purpose |
|---|---|---|
| **Python** | `3.13.3` (3.11+ compatible) | Runtime language |
| **pandas** | `2.3.2` | Time-series OHLCV tables, rolling indicators, CSV I/O, trade logs |
| **numpy** | `2.5.5` | Vectorized math (`sign`, `log`, `where`, NaN-safe ops) |
| **yfinance** | `1.9.0` | Downloading split/dividend-adjusted daily NSE `.NS` OHLCV data |
| **PyYAML** | `6.0.3` | Loading all settings from `config.yaml` |
| **React / Vite / TS** | `web/` (Node.js 20+) | Offline 6-page research terminal (`Overview`, `Signals`, `Stock detail`, `Trades`, `Factors`, `Risk & Method`) |
| **Plotly** | `7.3.0` | Interactive equity, drawdown, monthly bar, ablation, and sensitivity HTML reports |
| **pytest** | `9.1.1` | Unit, integration, no-look-ahead, test-lock, and web exporter lock tests |
| **Git & GitHub** | standard | Version control, immutable `frozen` tag (`57137a3`), remote hosting |

---

## 3. Step-by-Step Build Summary (What We Did)

1. **Task 0 — Context & Roadmap:** Read the Dumroo Hackathon problem statement PDF and initial brief, flagged ambiguities (price adjustments, same-day cash reuse, monthly latch, drawdown halt, period resets, test lock), and aligned on `ROADMAP.md` as the single source of truth.
2. **Task 1 — Setup & Data:** Scaffolded the repository, wrote `config.yaml` (exact roadmap schema), pinned `requirements.txt`, installed missing `yfinance` and `plotly`, downloaded all 10 stocks from `2016-01-01` to `2026-12-24` inclusive (via exclusive `end="2026-12-25"`), built the split-locked CSV loader and non-destructive data validator, and passed 5 data tests.
3. **Task 2 — Five Factors:** Built 5 causal factor modules (`trend`, `momentum`, `volume`, `volatility`, `session`) plus `registry.py`, each returning `-1`, `0`, or `+1`, with rationales in docstrings, hand-made unit tests, and a strict truncation no-look-ahead test (`14/14` tests passing).
4. **Task 3 — Decision Engine:** Built `src/engine/decision.py` combining weighted scores into `BUY` / `SELL` / `HOLD` / `STAY OUT` with plain-English explanations and `query_decision(ticker, date)` respecting the test lock (`18/18` tests passing).
5. **Task 4 — Risk & Backtester:** Built `src/risk/rules.py` and the daily event-by-event simulator in `src/backtest/runner.py`. Verified position sizing, gap stops, entry-day stops, costs, non-negative cash, monthly target latch, and drawdown halt via tests (`24/24` passing) and manually checked 3 real Train trades against cached CSV OHLC values.
6. **Task 5 — Evaluation & Reporting:** Built `metrics.py`, `benchmark.py`, `analysis.py` (leave-one-out ablation + `3×3` sensitivity grid), and `writer.py` (CSVs, labeled Plotly HTML charts, `reports/summary.md`). Wired `run.py` and ran Train + Validation only (`27/27` tests passing).
7. **Task 6 — Dashboard (later replaced by React UI):** Originally built a read-only 4-page prototype dashboard; later removed and replaced by the offline 6-page React research terminal in `web/` fed by `src/report/export_web.py`.
8. **Task 7 — Git Freeze & One-Time Final Test:** Added `.gitignore`, initialized git, committed `57137a3`, tagged `frozen`, kept **all `config.yaml` parameters unchanged**, ran `python3 run.py --final` **once**, recorded Train/Validation/Test side by side, and ran a read-only post-run quality check on `2025–2026`.
9. **GitHub Push:** Committed Task 7 outputs (`5803433`) on top of `frozen` (`57137a3`), added remote `origin`, and pushed both `master` and tag `frozen` to `https://github.com/vishxcodes/trading-decision-system`.

---

## 4. Complete File-by-File Map

```text
TradingWeb/
├── config.yaml                  # Single source of truth for all parameters
├── requirements.txt             # Exact pinned library versions
├── .gitignore                   # Ignores caches/venvs & regenerable reports/*.html; commits data/*.csv
├── ROADMAP.md                   # Project specification & task checklist (Tasks 1–7 ticked)
├── AI_LOG.md                    # Honest log of what AI generated, mistakes found, & user decisions
├── PROJECT_GUIDE.md             # This detailed reference guide
├── README.md                    # Quick start commands (to be expanded in Task 8)
├── run.py                       # CLI runner (train+val by default; --final unlocks 2025+)
├── web/                         # React research terminal (offline JSON + local Inter font)
├── data/                        # 10 cached split/dividend-adjusted OHLCV CSVs (2016-01-01 to 2026-12-24)
│   └── <TICKER>.csv
├── reports/                     # Generated CSVs, Plotly HTML charts, and summary.md
│   ├── summary.md
│   ├── metrics_summary.csv
│   ├── factors_snapshot.csv
│   ├── trades_{train,validation,test}.csv
│   ├── equity_{train,validation,test}.csv
│   ├── benchmark_equity_{train,validation,test}.csv
│   ├── monthly_{train,validation,test}.csv
│   ├── yearly_{train,validation,test}.csv
│   ├── ablation_{train,validation}.csv
│   ├── sensitivity_{train,validation}.csv
│   └── {equity_vs_benchmark,drawdown,monthly_returns}_{train,validation,test}.html (gitignored)
├── src/
│   ├── config.py                # Typed dataclass loader for config.yaml
│   ├── data/
│   │   ├── downloader.py        # yfinance downloader (auto_adjust=True, exclusive end_date+1, flattens MultiIndex)
│   │   ├── loader.py            # CSV loader enforcing test_start lock unless final=True
│   │   └── validator.py         # Non-destructive quality checks + peer date alignment table
│   ├── factors/
│   │   ├── trend.py             # SMA50 / SMA200 regime score
│   │   ├── momentum.py          # Skip-month momentum (t-126 to t-21) + raw return helper
│   │   ├── volume.py            # 20-day signed volume balance (zero-volume safe)
│   │   ├── volatility.py        # Simple-mean ATR14 + 252-day ATR/close percentile rank
│   │   ├── session.py           # Custom factor: 20-day intraday vs overnight log returns
│   │   └── registry.py          # Computes all 5 scores + raw momentum_return & atr
│   ├── engine/
│   │   └── decision.py          # Weighted sum, BUY/SELL/HOLD/STAY OUT, plain-English reason, query_decision
│   ├── risk/
│   │   └── rules.py             # Slippage, fixed stop, cost-inclusive risk/share, sizing, target & DD checks
│   ├── backtest/
│   │   └── runner.py            # Daily event-by-event simulator, trade log & equity curve
│   └── report/
│       ├── metrics.py           # Return, CAGR, Sharpe, DD, win rate, PF, monthly/yearly, worst loss vs 1%
│       ├── benchmark.py         # Whole-share equal-weight buy & hold with costs
│       ├── analysis.py          # Leave-one-out ablation & 3x3 sensitivity grid
│       └── writer.py            # Writes CSVs, labeled Plotly HTMLs, and summary.md
└── tests/
    ├── test_data.py             # 5 tests: config schema, end date, test lock, anomalies, MultiIndex
    ├── test_factors.py          # 9 tests: hand-made checks, ATR mean, zero volume, range, no look-ahead
    ├── test_engine.py           # 4 tests: BUY/STAY OUT, SELL/HOLD, custom weights/ablation, locked query
    ├── test_risk_backtest.py    # 6 tests: sizing math, gap stop, entry-day stop, costs, target, halt
    ├── test_report.py           # 3 tests: ablation scaling, metrics/monthly returns, benchmark costs
    └── test_app_smoke.py        # 2 tests: dashboard test lock & rendering all 4 pages cleanly
```

---

## 5. Data Pipeline & Quality Findings

- **Download:** `src/data/downloader.py` calls `yfinance.download(ticker, start="2016-01-01", end="2026-12-25", interval="1d", auto_adjust=True)`.
  - `auto_adjust=True` ensures Open, High, Low, and Close are all consistently adjusted for splits and dividends (critical for Factor 5's `ln(close/open)` and `ln(open/prev_close)`).
  - `end="2026-12-25"` is used because `yfinance` treats `end` as exclusive, giving inclusive coverage through `2026-12-24`.
  - Flattens `yfinance` MultiIndex columns cleanly and saves `date,open,high,low,close,volume` with tz-naive normalized dates.
- **Test Lock:** `src/data/loader.py` drops rows where `date >= 2025-01-01` whenever `final=False`. Nothing in development, validation, plotting, or testing touches `2025+` unless explicitly unlocked.
- **Quality Findings (nothing silently dropped or altered):**
  - **Locked view (`2016-01-01` to `2024-12-31`):** Every ticker has exactly `2,221` rows, `0` duplicates, `0` NaNs, `0` zero-volume days, `0` `high < low`, `0` missing days vs peers, `0` non-positive OHLC values.
  - **One flagged `>20%` move:** `SBIN.NS` on `2017-10-25` (`+27.69%`, volume `262.68M` vs `17.20M` day prior — warm-up period; genuine PSU bank recapitalization announcement, retained untouched).
  - **Full view (`2016-01-01` to `2026-12-24`, checked read-only after Task 7):** Every ticker has `2,712` rows, `0` duplicates, `0` NaNs, `0` `high < low`, `0` missing peer days, no new `>20%` moves. Two dates in the raw `yfinance` feed had `volume == 0`: `2025-03-18` (9 stocks; not `ITC.NS`) and `2026-01-15` (all 10 stocks). Our zero-volume guard in `src/factors/volume.py` handled both safely without crashing or creating NaNs.

---

## 6. How the Five Factors Work

Every factor returns an integer score in **`{-1, 0, +1}`** per stock per day, strictly using data up to day `t`. Insufficient history returns `0`.

| Factor | Formula / Rule | `+1` | `-1` | Rationale |
|---|---|---|---|---|
| **Trend** (`trend.py`) | `SMA50`, `SMA200` of `close` | `close > SMA200` and `SMA50 > SMA200` | `close < SMA200` and `SMA50 < SMA200` | Keep long trades aligned with long-term direction. |
| **Momentum** (`momentum.py`) | `close[t-21] / close[t-126] - 1` | `> +0.05` (`+5%`) | `< -0.05` (`-5%`) | Medium-term winners may keep winning; skipping 21 days avoids short-term reversal noise. |
| **Volume** (`volume.py`) | 20-day `sum(sign(Δclose) × volume) / sum(volume)` | `> +0.10` | `< -0.10` | Checks if price moves have heavier volume conviction on up-days vs down-days. Zero total volume safely returns `0`. |
| **Volatility** (`volatility.py`) | 252-day rolling percentile rank of `ATR14 / close` (`ATR14` = 14-day **simple mean** of True Range) | `<= 0.40` (calm) | `>= 0.80` (wild) | Favors calmer regimes and avoids turbulent periods where stops and gaps hurt most. |
| **Session tug-of-war** (`session.py`) | 20-day sum of `intraday = ln(close/open)` vs `overnight = ln(open/prev_close)` | `intraday > 0` and `intraday > overnight` | `intraday < 0` and `intraday < overnight` | **Own construction** prompted by published research on overnight vs intraday returns — a hypothesis to test, not a new discovery or proven edge. |

**Score distribution observed (`2018–2024`, locked):**

| Factor | `-1` | `0` | `+1` |
|---|---:|---:|---:|
| `trend` | 17.5% | 13.9% | 68.5% |
| `momentum` | 17.2% | 24.9% | 57.9% |
| `volume` | 28.3% | 27.9% | 43.8% |
| `volatility` | 19.8% | 38.9% | 41.3% |
| `session` | 52.6% | 18.4% | 29.0% |

Notice how `volatility` naturally tracks its `20% / 40% / 40%` percentile thresholds, while `session` leans negative because opening gaps often capture more cumulative return than intraday sessions on Indian large caps.

---

## 7. How the Decision Engine Works

Implemented in `src/engine/decision.py`:
- Computes `total = sum(score[f] * weight[f])` over active factors (default: all 5 weights = `1.0`).
- **When flat (no position held):** `BUY` if `total >= buy_threshold (3)`, else `STAY OUT`.
- **When holding a position:** `SELL` if `total <= exit_threshold (0)`, else `HOLD`.
- Produces a `Decision` object containing `date`, `ticker`, `action`, active `scores`, `total`, `max_score`, and a plain-English reason — e.g.:
  > `BUY ICICIBANK.NS: score 5/5. Trend +1, Momentum +1, Volume +1, Volatility +1, Session +1`
- Filters displayed factor names to active `weights` so ablation reasons accurately match `total / max_score`.

---

## 8. How Risk Rules & Event-by-Event Backtesting Work

Implemented in `src/risk/rules.py` and `src/backtest/runner.py`. Each period (`train`, `validation`, `test`) runs **independently** starting with `Rs 10,00,000`, zero positions, and a fresh equity peak (while indicators still use full prior OHLCV history up to day `t`).

### Exact Daily Loop Order (Day `t`)
1. **At the open — exits first:**
   - If `halted` triggered at the previous close → liquidate all open positions at today's open (`DRAWDOWN_HALT`).
   - Otherwise → execute queued `SELL` signals from previous close (`SIGNAL`), then check `open <= stop_price` (`GAP_STOP`, filled at open).
   - Freed cash from open exits is immediately usable at the same open; exited tickers cannot be re-entered the same day.
2. **At the open — new entries:**
   - Allowed only if not halted, `monthly_target_hit` is `False`, and `open_positions < 5`.
   - Competing `BUY` candidates ranked by `(-total_score, -momentum_return, ticker)`.
   - **Fill price:** `buy_price = open × (1 + 0.0005)`.
   - **Initial fixed stop (non-trailing):** `stop = buy_price − 2.0 × ATR14_signal_day`.
   - **Exact cost-inclusive risk per share:**
     $$\text{risk\_per\_share} = (\text{buy\_price} - \text{stop}) + \text{buy\_price}\cdot c + \text{stop}\cdot s + \text{stop}(1-s)\cdot c$$
     where charges `c = 0.0015` and slippage `s = 0.0005` per side.
   - **Position sizing:** `shares = min(floor(0.01 × prev_close_equity / risk_per_share), floor(0.20 × prev_close_equity / (buy_price × (1 + c))), floor(cash / (buy_price × (1 + c))))`. Skip if `shares < 1`.
3. **During the day — intraday stops:**
   - For all open positions (including newly entered ones today): if `low <= stop`, exit at `stop` (`STOP`).
   - Intraday stop proceeds settle into `cash` *after* open entries (usable next day).
4. **At the close — valuation & latches:**
   - Missing bar on a held stock → no trade, carry `last_close`.
   - On the period's final trading day → close remaining positions at `last_close` with costs (`PERIOD_END`).
   - **Monthly `+2%` target:** measured vs previous month-end close (or starting capital in month 1). Once hit, latched `True` for the rest of that calendar month even if equity drops back below `+2%`. Open positions keep normal exit rules.
   - **Overall `10%` drawdown limit:** if closing equity falls `>= 10%` below peak closing equity, set `halted = True` so all positions liquidate at the next open and no further trades occur in that run.
5. **At the close — next-day signals:** Compute factor decisions on day `t` to queue `BUY`/`SELL` orders for day `t+1` open.

### Exact Accounting Identity (Verified by Hand Against CSVs)
- `entry_charge = entry_price × shares × 0.0015`
- `exit_charge = exit_price × shares × 0.0015`
- `gross_pnl = (exit_raw_price − entry_open) × shares`
- `net_pnl = gross_pnl − total_costs` (where `total_costs` = both charges + both slippage costs)

*Example (Trade 1, `BHARTIARTL.NS`, `2018-01-02` → `2018-01-10`, `336` shares, `SIGNAL`):*
- Entry open `452.1783` → fill `452.4044`; Exit open `436.9898` → fill `436.7713`
- Gross P&L `-5,103.35` − Total costs `597.52` = **Net P&L `-5,700.88`** (exact match to CSV OHLC).

---

## 9. Evaluation & Dashboard

- **Metrics (`src/report/metrics.py`):** Total return, CAGR, Sharpe (`daily mean / std(ddof=1) × √252`, `0%` risk-free), max drawdown, win rate (`net_pnl > 0`), avg win/loss, profit factor, trade count, average exposure, total costs paid, largest single-trade loss vs 1% planned trade risk, monthly target hits/misses, and yearly P&L.
- **Benchmark (`src/report/benchmark.py`):** Equal rupee allocation across all 10 stocks (`Rs 1,00,000` each), whole shares bought at first open and sold at last close, with identical slippage and charges.
- **Ablation (`src/report/analysis.py`):** Runs `ALL_5` baseline, then drops 1 factor at a time using `buy_threshold = ceil(0.6 × num_factors)` (`3` for 4 factors) and `exit_threshold <= 0`. Run on Train and Validation only.
- **Sensitivity (`src/report/analysis.py`):** `buy_threshold ∈ {2, 3, 4} × stop_atr_multiple ∈ {1.5, 2.0, 2.5}` (9 combinations) on Train and Validation only. No tuning performed.
- **Dashboard (`web/`):** Offline React research terminal reading exported JSON from `web/public/data/` — zero trading logic inside. Pages: **Overview**, **Signals**, **Stock detail**, **Trades**, **Factors**, **Risk & Method**. Every view labels the period and `"Historical simulation"`.

---

## 10. Real Final Results & Honest Analysis

### Side-by-Side Performance (`Historical Simulation`)

| Metric | Train (`2018–2022`) | Validation (`2023–2024`) | **Test (`2025–2026`)** |
|---|---:|---:|---:|
| **Strategy Return** | **+8.54%** | **+6.44%** | **-2.72%** |
| Benchmark Return (eq-wt, w/ costs) | +125.08% | +37.71% | +0.47% |
| Strategy CAGR | 1.66% | 3.18% | -1.39% |
| Benchmark CAGR | 17.64% | 17.39% | 0.24% |
| Strategy Sharpe (`0%` rf) | 0.29 | 0.35 | -0.16 |
| Benchmark Sharpe (`0%` rf) | 0.99 | 1.40 | 0.08 |
| Strategy Max Drawdown | -10.32% | -11.16% | -10.35% |
| Benchmark Max Drawdown | -33.81% | -9.16% | -19.50% |
| Trades | 63 | 76 | 41 |
| Win Rate | 41.27% | 38.16% | 29.27% |
| Profit Factor | 1.31 | 1.21 | 0.85 |
| Avg Exposure | 24.59% | 67.15% | 44.04% |
| Costs Paid | Rs 52,710.26 | Rs 63,425.69 | Rs 31,929.38 |
| Months Hit `+2%` Target | 6 / 60 | 8 / 24 | 4 / 24 |
| Largest Loss vs 1% Limit | Rs -12,721.89 (`1.13×`) | Rs -13,038.27 (`1.19×`) | Rs -11,661.62 (`1.13×`) |
| Halted (`>=10%` DD) | Yes (`2019-09-19`) | Yes (`2024-11-04`) | Yes (`2026-09-08`) |

### Yearly Strategy Breakdown
- **Train:** `2018` `+15.12%`, `2019` `-5.71%` (halted Sept 19), `2020–2022` `0.00%` (cash).
- **Validation:** `2023` `+9.25%`, `2024` `-2.57%` (halted Nov 4).
- **Test:** `2025` `+7.15%`, `2026` `-9.21%` (halted Sept 8).

### Leave-One-Out Factor Ablation — Official vs Post-Test Diagnostic (Train & Validation Only)

The permanent `10%` drawdown halt triggered on `2019-09-19` in Train, leaving **`2020–2022` with zero trades**. A separate **post-test diagnostic** (`src/report/diagnostic.py`, `reports/diagnostic_ablation_no_halt_{train,validation}.csv`) re-runs leave-one-out ablation with the drawdown halt disabled (train and validation only; `2025+` untouched).

| Variant | Buy Thr | Official Train (Δ) | Diag Train, Halt Off (Δ) | Official Val (Δ) | Diag Val, Halt Off (Δ) | Combined Verdict |
|---|---:|---:|---:|---:|---:|---|
| `ALL_5` | 3 | 8.54% (0.00%) | 61.38% (0.00%) | 6.44% (0.00%) | 5.91% (0.00%) | Baseline |
| `WITHOUT_trend` | 3 | 3.22% (-5.32%) | 16.87% (-44.50%) | -6.06% (-12.50%) | -7.10% (-13.01%) | **Helped strongly in all views** |
| `WITHOUT_momentum` | 3 | 1.87% (-6.67%) | 48.74% (-12.64%) | -6.40% (-12.85%) | -6.40% (-12.31%) | **Helped consistently in all views** |
| `WITHOUT_volume` | 3 | 9.64% (+1.09%) | 51.66% (-9.72%) | 8.02% (+1.57%) | 3.32% (-2.59%) | **Helped once halt was off** (official halt masked it) |
| `WITHOUT_volatility` | 3 | -0.13% (-8.67%) | 38.05% (-23.33%) | 7.53% (+1.09%) | 7.53% (+1.63%) | **Protective in Train; slight drag in Val** |
| `WITHOUT_session` | 3 | 2.69% (-5.86%) | 63.94% (+2.56%) | 23.68% (+17.24%) | 21.72% (+15.82%) | **Did not improve returns in Val in either view; slightly negative in Train once halt was off** |

- **Trend:** strongest positive contributor across both official and post-test diagnostic views.
- **Momentum:** consistent positive contributor across both official and post-test diagnostic views.
- **Volume:** looked slightly negative under the official halt (`+1.09%` / `+1.57%` when removed), but **helped in both periods once the halt was off** (`-9.72%` Train / `-2.59%` Val when removed; Sharpe dropped `0.93→0.79` and `0.32→0.21`).
- **Volatility:** strongly protective in Train (`-8.67%` official, `-23.33%` diagnostic; DD widened to `-19.03%` when removed), slightly dragged Validation (`+1.09%` official, `+1.63%` diagnostic).
- **Session tug-of-war (own construction):** **did not improve returns in Validation in either view** (removing it jumped Validation to `23.68%` official / `21.72%` diagnostic, Sharpe `1.04` / `0.93`), and **was slightly negative in Train once the halt was off** (removing it raised Train return `+2.56%`, though Sharpe dipped `0.93→0.87`).

*(Caveat: keeping `buy_threshold = ceil(0.6 × 4) = 3` requires 3/4 agreement instead of 3/5, which also cuts trades and costs.)*

### Hypotheses for Weak Test Return *(Hypotheses — Not Proven Facts)*
1. **Sideways / choppy market:** Benchmark itself returned only `+0.47%` over 2025–2026 with a `-19.50%` drawdown. Trend/momentum rules whipsaw in choppy markets.
2. **Costs exceeded net loss:** `Rs 31,929.38` paid (`3.19%` of capital) exceeded the `-2.72%` net loss — gross trading P&L was slightly positive (`~+0.47%`).
3. **Weak/noisy factor retained untouched:** Out-of-sample drag from `session` was left enabled as planned rather than pruned using validation results.
4. **No re-entry after halt:** Halting on `2026-09-08` prevented rebound participation (though it cut max DD nearly in half vs benchmark: `-10.35%` vs `-19.50%`).
5. **Gap risk:** `INFY.NS` gapped down on `2026-02-04` (`GAP_STOP`), realizing `1.13×` planned 1% risk.

---

## 11. Honest AI Log Summary (from `AI_LOG.md`)

- **What AI generated:** Entire modular codebase, `config.yaml`, tests, React research terminal, web JSON exporter, data download/validation pipeline, evaluation reports, and documentation.
- **Real mistakes caught & fixed:**
  1. **Task 1 — Roadmap mismatch:** First draft followed an earlier brief (`2017` start, `matplotlib`, slightly different `config.yaml`). Replaced immediately to match finalized `ROADMAP.md` (`2016` start, `plotly`, exact schema), deleted old CSVs, and re-downloaded.
  2. **Task 1 — Missing dependencies / sandbox DNS:** `yfinance` and `plotly` weren't installed initially (causing `pytest` collection failure); installed `yfinance==1.9.0` and `plotly==7.3.0`. Download failed in offline sandbox and succeeded once granted network access.
  3. **Task 3 — Ablation reason leak:** `decide_row` originally filtered displayed factor scores by `name in scores` rather than `name in weights and name in scores`. Fixed before tests so excluded factors don't appear in ablation reasons.
  4. **Task 4 — Cleanup & 3 test fixture bugs:** Removed redundant `hasattr(config.risk, "initial_capital")` check; fixed 3 synthetic test fixtures in `test_risk_backtest.py` (score values causing `SIGNAL` before `GAP_STOP` and unwanted re-entry; asserting Feb 2 instead of Feb 1 for target reset; sizing only 25% of equity so `-20%` didn't trigger `-10%` DD halt). Backtester logic itself had zero bugs.
  5. **Task 5 — Typo:** `target_hit_intramth` instead of `target_hit_intramonth` in `src/report/metrics.py` raised `NameError` on first run; fixed immediately.
  6. **Task 7 — Post-run data note:** Raw `yfinance` feed had `volume == 0` on `2025-03-18` (9 stocks) and `2026-01-15` (all 10 stocks). Handled safely by zero-volume guard; left untouched.

---

## 12. Known Limits & What Was Intentionally Left Out

**Limits (disclose in report & live call):**
- Survivorship bias (10 of today's NSE large-caps).
- Daily bars cannot show intraday high/low ordering.
- Overnight gaps can exceed the 1% per-trade loss limit (observed `1.13×`–`1.19×`).
- Open positions can push drawdown past the 10% halt threshold (observed `-10.32%` to `-11.16%`).
- Flat cost/slippage figures (`0.15%` + `0.05%` per side) are assumptions, not verified broker rates.
- Small 10-stock universe; historical simulation only.

**Left out (and why):**
- **Short selling** — adds borrow/margin complexity and diverges from retail cash delivery rules.
- **Options** — requires Greeks, expiry rolls, and intraday chains beyond a 24-hour simple system.
- **News sentiment** — hard to source leak-free historical Indian equity timestamps reproducibly.
- **Machine learning** — easy to overfit on only 10 stocks and hard to explain line-by-line on a live call.
- **Live trading** — explicitly prohibited by hackathon rules (simulated/historical only).
- **Parameter optimization** — searching validation/test for peak returns creates curve-fit illusions.

---

## 13. Commands & Repository Reference

- **GitHub repo:** https://github.com/vishxcodes/trading-decision-system
- **Key commits:**
  - `57137a3` (**tag: `frozen`**) — frozen code, tests, config, and cached CSVs *before* final test.
  - `5803433` (`master`) — Task 7 final test outputs and updated logs.

From `/Users/vishesh/Desktop/TradingWeb`:
```bash
# Run all 30 automated tests
python3 -m pytest -v

# Launch the interactive React research terminal
cd web && npm run dev

# Check locked data quality (2016–2024)
python3 -m src.data.validator

# Query any stock/date decision & reason
python3 -c "from src.engine.decision import query_decision; print(query_decision('TCS.NS', '2024-12-31').reason)"

# Open saved interactive Plotly charts
open reports/equity_vs_benchmark_test.html
open reports/drawdown_test.html
open reports/monthly_returns_test.html

# Verify git freeze tag
git log --oneline --decorate -n 3
```

---

## 14. 15-Minute Live-Call Quick Modification Cheat Sheet

1. **Change a factor weight or `buy_threshold`:** edit `config.yaml` (`factors.<name>.weight` or `engine.buy_threshold`) — zero Python edits needed.
2. **Change stop distance from `2 ATR` to `3 ATR`:** edit `risk.atr_stop_multiple: 3.0` in `config.yaml`. Smaller share count automatically results because `risk_per_share` grows.
3. **Add a 6th factor (e.g., RSI):**
   - Add `src/factors/rsi.py` returning `pd.Series` in `{-1, 0, +1}`.
   - Add its config dataclass in `src/config.py` and section in `config.yaml`.
   - Register it in `FACTOR_NAMES` and `compute_all_factors()` in `src/factors/registry.py`, `get_factor_weights()` and `DISPLAY_LABELS` in `src/engine/decision.py`.
4. **Add a maximum holding period exit:**
   - Define `max_hold_days` under `risk:` in `config.yaml` and add `max_hold_days: int` to `RiskConfig` in `src/config.py`.
   - In `src/backtest/runner.py` inside the step 5 signal loop (for each `ticker`), before calling `decide_row(...)`:
     ```python
     if ticker in positions and day_idx - positions[ticker].entry_day_idx >= max_hold_days:
         pending_exits[ticker] = "Max holding period"
         continue
     ```
