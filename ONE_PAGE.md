# One-Page Summary — 5-Factor Trading Decision System

**Dumroo Hackathon 2026 · Problem 1 (Finance)** · Historical Simulation Only · Repo: https://github.com/vishxcodes/trading-decision-system (`frozen`: `57137a3`)

## Design

- **Scope:** NSE India cash equities (10 large-cap `.NS` tickers), daily `auto_adjust=True` OHLCV (`2016-01-01` to `2026-12-24`), **long-only**, no leverage, custom Python backtester (no framework). All parameters live in `config.yaml`.
- **Splits:** Warm-up `2016–2017` | Train `2018–2022` | Validation `2023–2024` | Test `2025–2026` (locked until `git tag frozen` and one-time `python run.py --final`).
- **Five factors (`-1, 0, +1`, causal, zero look-ahead):**
  1. **Trend** (`close`/`SMA50` vs `SMA200`) — trade with long-term direction.
  2. **Momentum** (`close[t-21]/close[t-126]-1`, `±5%`) — capture medium-term winners while skipping last-month reversal.
  3. **Volume** (20-day signed volume ratio, `±0.1`) — confirm moves with volume.
  4. **Volatility** (252-day percentile of `ATR14/close`, `≤0.40`/`≥0.80`) — avoid wild regimes.
  5. **Session tug-of-war** *(own construction)* — 20-day sum of intraday vs overnight log returns, inspired by published research; treated as a testable hypothesis.
- **Decision engine:** Equal-weight sum (`BUY ≥ 3` flat, `SELL ≤ 0` held, else `HOLD`/`STAY OUT`) with a plain-English reason per decision.
- **Risk & execution:** Signal at close `t` fills at open `t+1`. `Rs 10,00,000` capital, `1%` equity risk/trade (`floor`, cost-inclusive), `20%` max position, max 5 positions, fixed `2×ATR14` stop (checked on entry day & gaps), `+2%` monthly target (blocks new entries), `10%` peak-to-trough drawdown halt (liquidates next open, halts run), flat `0.15%` charges + `0.05%` slippage/side.
- **Read-only UI:** 4-page Streamlit dashboard (`Today`, `Backtest`, `Trades`, `Factors`) reading CSVs only; warns on `Today` when the latest run is halted.

## Official Results (Historical Simulation, Unchanged Parameters)

| Period | Strategy Return | Benchmark | Sharpe | Max DD | Win Rate | Costs Paid | Months `+2%` | Halted |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Train (`2018–2022`) | **+8.54%** | +125.08% | 0.29 | -10.32% | 41.27% | Rs 52,710 | 6/60 | Yes (`2019-09-19`) |
| Validation (`2023–2024`) | **+6.44%** | +37.71% | 0.35 | -11.16% | 38.16% | Rs 63,426 | 8/24 | Yes (`2024-11-04`) |
| Test (`2025–2026`) | **-2.72%** | +0.47% | -0.16 | -10.35% | 29.27% | Rs 31,929 | 4/24 | Yes (`2026-09-08`) |

- **Post-test diagnostic** (halt disabled, train/val only): permanent halt left **`2020–2022` with zero trades**. Without the halt, Train `ALL_5` returned **+61.38%** (Sharpe `0.93`, DD `-14.59%`). Across both official and diagnostic ablation, **Trend** and **Momentum** consistently helped, **Volume** actually helped once the halt was removed (`-9.72%` Train / `-2.59%` Val without it), **Volatility** protected Train (`-23.33%` without it), and **Session** hurt Validation sharply (`+17.24%` official / `+15.82%` diagnostic when removed).
- **Test-loss hypotheses:** flat choppy market (`+0.47%` benchmark, `-19.50%` DD), costs (`3.19%`) exceeding net loss (`-2.72%`), weak factors left untuned, permanent halt blocking rebound, and gap risk (`INFY.NS`, `1.13×` planned 1% risk).

## Limits

Survivorship bias (today's 10 large caps); daily bars hide intraday order; overnight gaps exceed the 1% per-trade limit (`1.13×`–`1.19×`); open positions overshoot the 10% halt (`-10.32%` to `-11.16%`); flat cost/slippage figures are assumptions; only 10 stocks.

## What We Left Out (and Why)

- **Short selling** — adds borrow/margin complexity vs retail cash delivery.
- **Options** — requires Greeks, expiry rolls, and intraday chains beyond scope.
- **News sentiment** — hard to source leak-free historical Indian equity timestamps reproducibly.
- **Machine learning** — high overfit risk on 10 stocks and harder to explain live.
- **Live trading** — prohibited by hackathon rules (simulated data only).
- **Parameter optimisation** — tuning on validation/test risks curve-fitting.

## AI Log Summary (from `AI_LOG.md`)

- **Used for:** scaffolding, `config.yaml`, data pipeline, 5 factors, decision engine, risk/backtester, evaluation/diagnostic scripts, Streamlit dashboard, tests, and docs.
- **What AI got wrong & fixed:** (1) Initial Task 1 draft followed an older brief (`2017` start, `matplotlib`) — aligned to `ROADMAP.md` (`2016`, `plotly`) and re-downloaded; (2) `yfinance`/`plotly` missing initially — installed & pinned; (3) `decide_row` displayed excluded factors in ablation reasons — filtered to active `weights`; (4) redundant `hasattr` check + 3 synthetic test-fixture setup errors in `test_risk_backtest.py` (no backtester bugs); (5) `target_hit_intramth` typo in `metrics.py` (`NameError`) — fixed; (6) `PROJECT_GUIDE.md` max-hold snippet fixed; (7) raw `yfinance` `volume == 0` dates (`2025-03-18`, `2026-01-15`) noted and handled safely.
- **Changed / rejected:** Owner replaced initial brief with `ROADMAP.md`, kept `SBIN.NS` `2017-10-25` unchanged, froze `config.yaml` with no tuning, and requested the separate post-test no-halt diagnostic, `Today` halt warning, and config-driven evaluation grid.
