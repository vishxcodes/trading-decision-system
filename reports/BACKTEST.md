# Backtest Report — 5-Factor Trading Decision System

**Historical Simulation Only** · NSE India Cash Equities (10 `.NS` tickers) · Long-Only · Daily Bars  
**Frozen Tag:** `frozen` (`57137a3`, before unlocking `2025–2026` test data) · **No parameters changed after seeing validation or test results.**

---

## 1. Headline Results vs Equal-Weight Benchmark

Each period starts independently with `Rs 10,00,000`, zero positions, and a fresh equity peak. Benchmark buys equal rupee amounts (whole shares) of all 10 stocks at the first open and sells at the last close with identical costs.

| Run | Period | Total Return | CAGR | Sharpe (`0%` rf) | Max DD | Trades | Win Rate | Profit Factor | Avg Exposure | Costs Paid | Months Hit `+2%` | Halted |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **train** | `2018-01-01` to `2022-12-30` | **8.54%** | 1.66% | 0.29 | -10.32% | 63 | 41.27% | 1.31 | 24.59% | Rs 52,710.26 | 6 / 60 | Yes (`2019-09-19`) |
| train_benchmark | `2018-01-01` to `2022-12-30` | 125.08% | 17.64% | 0.99 | -33.81% | 0 | — | — | 99.78% | Rs 6,497.88 | 28 / 60 | No |
| **validation** | `2023-01-02` to `2024-12-31` | **6.44%** | 3.18% | 0.35 | -11.16% | 76 | 38.16% | 1.21 | 67.15% | Rs 63,425.69 | 8 / 24 | Yes (`2024-11-04`) |
| validation_benchmark | `2023-01-02` to `2024-12-31` | 37.71% | 17.39% | 1.40 | -9.16% | 0 | — | — | 99.16% | Rs 4,725.50 | 9 / 24 | No |
| **test** | `2025-01-01` to `2026-12-24` | **-2.72%** | -1.39% | -0.16 | -10.35% | 41 | 29.27% | 0.85 | 44.04% | Rs 31,929.38 | 4 / 24 | Yes (`2026-09-08`) |
| test_benchmark | `2025-01-01` to `2026-12-24` | 0.47% | 0.24% | 0.08 | -19.50% | 0 | — | — | 99.01% | Rs 3,978.07 | 9 / 24 | No |

---

## 2. Profit by Calendar Year

| Period | Year | Start Equity | End Equity | Net P&L | Return |
|---|---|---:|---:|---:|---:|
| Train | 2018 | Rs 1,000,000.00 | Rs 1,151,222.47 | Rs 151,222.47 | +15.12% |
| Train | 2019 | Rs 1,151,222.47 | Rs 1,085,432.55 | Rs -65,789.91 | -5.71% |
| Train | 2020 | Rs 1,085,432.55 | Rs 1,085,432.55 | Rs 0.00 | 0.00% *(halted)* |
| Train | 2021 | Rs 1,085,432.55 | Rs 1,085,432.55 | Rs 0.00 | 0.00% *(halted)* |
| Train | 2022 | Rs 1,085,432.55 | Rs 1,085,432.55 | Rs 0.00 | 0.00% *(halted)* |
| Validation | 2023 | Rs 1,000,000.00 | Rs 1,092,465.02 | Rs 92,465.02 | +9.25% |
| Validation | 2024 | Rs 1,092,465.02 | Rs 1,064,424.66 | Rs -28,040.36 | -2.57% |
| Test | 2025 | Rs 1,000,000.00 | Rs 1,071,488.33 | Rs 71,488.33 | +7.15% |
| Test | 2026 | Rs 1,071,488.33 | Rs 972,788.07 | Rs -98,700.26 | -9.21% |

---

## 3. Results Against Targets and Risk Limits

| Target / Limit | Configured | Train | Validation | Test | Result |
|---|---:|---|---|---|---:|
| Monthly profit target | `+2.0%` | 6 / 60 months hit | 8 / 24 months hit | 4 / 24 months hit | Missed in most months |
| Max loss per trade | `1.0%` equity | `Rs -12,721.89` (`1.13×`, `ICICIBANK.NS` `GAP_STOP`, `2019-08-23`) | `Rs -13,038.27` (`1.19×`, `INFY.NS` `SIGNAL`, `2024-11-04`) | `Rs -11,661.62` (`1.13×`, `INFY.NS` `GAP_STOP`, `2026-02-04`) | Slight gap/next-open overshoot |
| Max overall drawdown | `10.0%` peak-to-trough | `-10.32%` (halted `2019-09-19`) | `-11.16%` (halted `2024-11-04`) | `-10.35%` (halted `2026-09-08`) | Halted all 3; modest close-to-open overshoot |

> **Important:** The permanent `10%` drawdown halt triggered on **`2019-09-19`** in Train, leaving **`2020–2022` (over 3 full years) with zero trades** and `0.00%` return. While it protected capital during crashes (`-10.32%` vs `-33.81%` in Train, `-10.35%` vs `-19.50%` in Test), it also prevented participation in subsequent bull recoveries and distorted the official Train ablation.

---

## 4. Hypotheses for Weak Test Performance *(Hypotheses — Not Proven Facts)*

1. **Flat, choppy regime:** Equal-weight buy-and-hold itself returned only `+0.47%` over `2025–2026` with a `-19.50%` drawdown. Trend/momentum rules whipsaw in sideways markets (`+7.15%` in 2025, `-9.21%` in 2026).
2. **Transaction costs consumed gross edge:** Test costs totaled `Rs 31,929.38` (`3.19%` of starting capital) across 41 trades — exceeding the `-2.72%` net loss, implying gross trading P&L was slightly positive (`~+0.47%`).
3. **Weak/noisy factors retained unchanged:** Out-of-sample drag from `session` was kept untouched because we did not tune after validation.
4. **No re-entry after drawdown halt:** Halting on `2026-09-08` locked in losses for the rest of the year.
5. **Gap risk past stops:** `INFY.NS` gapped past its stop on `2026-02-04` (`1.13×` planned 1% risk).

---

## 5. Factor Ablation — Official vs Post-Test Diagnostic (Train & Validation Only)

To avoid changing official results, a separate **post-test diagnostic** (`src/report/diagnostic.py`, saved to `reports/diagnostic_ablation_no_halt_{train,validation}.csv`) re-runs leave-one-out ablation with the drawdown halt **disabled** (`train` and `validation` only; `2025+` untouched). All 4-factor runs use `buy_threshold = ceil(0.6 × 4) = 3` and `exit_threshold <= 0`.

### Train (`2018–2022`) — Official (Halt ON) vs Post-Test Diagnostic (Halt OFF)

| Variant | Official Return (Δ vs ALL_5) | Official Trades | Official Sharpe | **Post-Test Diag Return (Δ vs ALL_5)** | **Diag Trades** | **Diag Sharpe** | **Diag Max DD** |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ALL_5` | 8.54% (0.00%) | 63 | 0.29 | **61.38% (0.00%)** | 145 | 0.93 | -14.59% |
| `WITHOUT_trend` | 3.22% (-5.32%) | 42 | 0.18 | **16.87% (-44.50%)** | 166 | 0.41 | -15.24% |
| `WITHOUT_momentum` | 1.87% (-6.67%) | 67 | 0.10 | **48.74% (-12.64%)** | 161 | 0.93 | -10.16% |
| `WITHOUT_volume` | 9.64% (+1.09%) | 28 | 0.42 | **51.66% (-9.72%)** | 96 | 0.79 | -14.31% |
| `WITHOUT_volatility` | -0.13% (-8.67%) | 8 | 0.00 | **38.05% (-23.33%)** | 157 | 0.68 | -19.03% |
| `WITHOUT_session` | 2.69% (-5.86%) | 22 | 0.14 | **63.94% (+2.56%)** | 76 | 0.87 | -16.79% |

### Validation (`2023–2024`) — Official (Halt ON) vs Post-Test Diagnostic (Halt OFF)

| Variant | Official Return (Δ vs ALL_5) | Official Trades | Official Sharpe | **Post-Test Diag Return (Δ vs ALL_5)** | **Diag Trades** | **Diag Sharpe** | **Diag Max DD** |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ALL_5` | 6.44% (0.00%) | 76 | 0.35 | **5.91% (0.00%)** | 85 | 0.32 | -12.39% |
| `WITHOUT_trend` | -6.06% (-12.50%) | 85 | -0.40 | **-7.10% (-13.01%)** | 87 | -0.47 | -11.40% |
| `WITHOUT_momentum` | -6.40% (-12.85%) | 97 | -0.34 | **-6.40% (-12.31%)** | 97 | -0.34 | -10.23% |
| `WITHOUT_volume` | 8.02% (+1.57%) | 48 | 0.45 | **3.32% (-2.59%)** | 69 | 0.21 | -14.64% |
| `WITHOUT_volatility` | 7.53% (+1.09%) | 78 | 0.37 | **7.53% (+1.63%)** | 78 | 0.37 | -9.56% |
| `WITHOUT_session` | 23.68% (+17.24%) | 47 | 1.04 | **21.72% (+15.82%)** | 54 | 0.93 | -12.53% |

### Combined Factor Judgment (Official + Post-Test Diagnostic)

- **Trend:** **Strongest positive contributor.** Removing it cut return sharply in every test (`-5.32%` / `-44.50%` Train; `-12.50%` / `-13.01%` Val).
- **Momentum:** **Consistent positive contributor.** Removing it hurt every test (`-6.67%` / `-12.64%` Train; `-12.85%` / `-12.31%` Val).
- **Volume:** **Official halt masked its contribution.** Official (halt ON) looked slightly negative (`+1.09%` / `+1.57%` when dropped), but in the post-test diagnostic (halt OFF) removing it **hurt both periods** (`-9.72%` Train, `-2.59%` Val) and lowered Sharpe in both (`0.93→0.79`, `0.32→0.21`).
- **Volatility:** **Protective in Train, slightly drags Val.** Removing it dropped Train by `-8.67%` (official) / `-23.33%` (diagnostic, worst DD `-19.03%`), while slightly improving Val (`+1.09%` / `+1.63%`, avoiding the halt).
- **Session tug-of-war (own construction):** **Did not hold up cleanly.** Removing it hurt official Train (`-5.86%`, halted early at 22 trades), but in the post-test diagnostic Train return rose slightly (`+2.56%`, though Sharpe dipped `0.93→0.87`) and Validation surged (`+17.24%` official / `+15.82%` diagnostic). Hypothesis: opening gaps often deliver sustained gains in large-cap NSE stocks, so penalizing overnight-led rallies can filter out winners.

*(Selectivity caveat: dropping 1 factor keeps `buy_threshold = ceil(0.6 × 4) = 3`, requiring 3/4 agreement instead of 3/5, which also lowers trade count and costs.)*

---

## 6. Parameter Sensitivity (Official, Halt ON, No Tuning)

Configured in `config.yaml` (`evaluation.sensitivity_buy_thresholds: [2, 3, 4]`, `evaluation.sensitivity_stop_multipliers: [1.5, 2.0, 2.5]`).

- **Train (`2018–2022`):** All 9 combinations halted near `-10%` drawdown; returns ranged from `+3.24%` (`4 / 2.5 ATR`) to `+8.54%` (`3 / 2.0 ATR`, default).
- **Validation (`2023–2024`):** 8 of 9 combinations halted; returns ranged from `+4.09%` (`4 / 2.5 ATR`) to `+17.72%` (`2 / 1.5 ATR`). Default (`3 / 2.0 ATR`) returned `+6.44%` and was **not** adjusted.

Full tables are saved in [reports/sensitivity_train.csv](sensitivity_train.csv) and [reports/sensitivity_validation.csv](sensitivity_validation.csv).

---

## 7. Assumptions & Limits

- **Assumed costs:** flat `0.15%` charges + `0.05%` slippage per side (`0.40%` round-trip). This is a modeling assumption, not verified broker/STT/exchange rates.
- **Survivorship bias:** universe uses today's 10 large-cap NSE stocks, which inflates historical equity returns.
- **Daily bars hide intraday order:** when open > stop and low <= stop, the simulator assumes a stop fill without knowing exact intraday sequence.
- **Gap risk:** overnight gaps can exceed the `1%` per-trade loss limit (observed `1.13×`–`1.19×`).
- **Drawdown overshoot:** open positions can push closing equity past the `10%` halt limit before next-open liquidation (observed `-10.32%` to `-11.16%`).
- **Only 10 stocks:** small universe increases regime sensitivity; results are historical simulations with no guarantee of future performance.
- **Raw feed note (2025–2026):** `yfinance` contained `volume == 0` on `2025-03-18` (9 stocks; not `ITC.NS`) and `2026-01-15` (all 10 stocks); `SBIN.NS` on `2017-10-25` had a real `+27.69%` move on 15× volume. No rows were dropped or altered; zero-volume days are safely handled in `src/factors/volume.py`.
