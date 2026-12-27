# 5-Factor Trading Decision System — One-Page Summary

**Dumroo Hackathon 2026 · Problem 1 (Finance)** · Historical Simulation · Repo: `vishxcodes/trading-decision-system` (`frozen`: `57137a3`)

**Design.** Long-only NSE daily equities (10 `.NS` large caps, `auto_adjust=True`, `2016–2026`), custom Python backtester (no framework), all settings in `config.yaml`. Splits: warm-up `2016–17`, train `2018–22`, validation `2023–24`, test `2025–26` (locked until `frozen` tag, run once). Five causal `-1/0/+1` factors: **Trend** (`close`/`SMA50` vs `SMA200`), **Momentum** (`t-126` to `t-21`, `±5%`), **Volume** (20d signed ratio, `±0.1`), **Volatility** (252d `ATR14/close` pct, `≤0.40`/`≥0.80`), **Session tug-of-war** *(own construction from overnight/intraday research; 20d log sums)*. Equal-weight sum: `BUY ≥ 3`, `SELL ≤ 0`, with plain-English reasons. Signals at close `t` fill at open `t+1`; `₹10L` capital, `1%` risk/trade, `20%` cap, max 5 positions, fixed `2×ATR14` stop, `+2%` monthly target (blocks entries), `10%` drawdown halt (liquidates next open), flat `0.15%` charges + `0.05%` slippage/side. Main UI: **React terminal** (`web/`, offline JSON + local Inter font); **Streamlit** (`app.py`) fallback.

**Official Results (Unchanged Parameters)**

| Period | Return (Bench) | Sharpe | Max DD | Win Rate | Costs | `+2%` Mo | Halted |
|---|---:|---:|---:|---:|---:|---:|---|
| Train (`2018–22`) | **+8.54%** (+125.08%) | 0.29 | -10.32% | 41.3% | ₹52,710 | 6/60 | `2019-09-19` |
| Val (`2023–24`) | **+6.44%** (+37.71%) | 0.35 | -11.16% | 38.2% | ₹63,426 | 8/24 | `2024-11-04` |
| Test (`2025–26`) | **-2.72%** (+0.47%) | -0.16 | -10.35% | 29.3% | ₹31,929 | 4/24 | `2026-09-08` |

**Post-test diagnostic (halt OFF, train/val only):** Train's permanent halt left `2020–22` with zero trades; without it, `ALL_5` returned `+61.38%` (Sharpe `0.93`, DD `-14.59%`). **Trend** and **Momentum** helped in all views; **Volume** helped once halt was off (`-9.72%`/`-2.59%` without it); **Volatility** protected Train (`-23.33%` without it); **Session** did not improve Val in either view (`+17.24%`/`+15.82%` when removed) and was slightly negative in Train halt-off (`+2.56%`). **Test-loss hypotheses:** choppy market (`+0.47%` bench, `-19.50%` DD), costs (`3.19%`) exceeding net loss, untuned drag from `session`, permanent halt blocking rebound, gap risk (`INFY.NS`, `1.13×`).

**Limits:** survivorship bias (10 current large caps); daily bars hide intraday order; gaps exceed `1%` limit (`1.13×–1.19×`); open positions overshoot `10%` halt (`-10.32%` to `-11.16%`); flat costs are assumptions; small universe (10 stocks).

**Left out:** **short selling** (borrow/margin complexity); **options** (Greeks/chains); **news sentiment** (leak-free history unavailable); **ML** (overfits 10 stocks, hard to explain live); **live trading** (prohibited); **parameter optimisation** (curve-fit risk).

**AI Log (`AI_LOG.md`):** Used for scaffolding, data pipeline, factors, engine, backtester, evaluation/diagnostic, React & Streamlit UIs, tests (33), and docs. **Got wrong & fixed:** draft followed old brief (`2017`/`matplotlib`) → aligned to `ROADMAP.md` (`2016`/`plotly`); missing `yfinance`/`plotly` → installed/pinned; `decide_row` showed dropped factors → filtered to active weights; redundant `hasattr` + 3 test-fixture errors (no backtester bug); `target_hit_intramth` typo → fixed; `PROJECT_GUIDE.md` max-hold snippet & `DEMO_SCRIPT.md` test count fixed; clean-folder test caught missing `metrics_summary.csv` skip; `2025-03-18`/`2026-01-15` zero-volume feed handled safely. **Changed/rejected:** owner replaced brief with `ROADMAP.md`, kept `SBIN.NS` `2017-10-25`, froze `config.yaml` untuned, added separate no-halt diagnostic, `Today` halt warning, config-driven grid, and React UI with offline Inter.
