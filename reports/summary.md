# Evaluation Summary — Historical Simulation

**Scope:** FINAL RUN (train, validation, and locked test)

## Headline Metrics vs Equal-Weight Benchmark

| Run | Period | Total Return | CAGR | Sharpe | Max DD | Trades | Win Rate | Profit Factor | Avg Exposure | Costs Paid | Months Hit +2% | Halted |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| train | 2018-01-01 to 2022-12-30 | 8.54% | 1.66% | 0.29 | -10.32% | 63 | 41.27% | 1.31 | 24.59% | Rs 52,710.26 | 6/60 | Yes (2019-09-19) |
| train_benchmark | 2018-01-01 to 2022-12-30 | 125.08% | 17.64% | 0.99 | -33.81% | 0 | 0.00% | 0.00 | 99.78% | Rs 6,497.88 | 28/60 | No |
| validation | 2023-01-02 to 2024-12-31 | 6.44% | 3.18% | 0.35 | -11.16% | 76 | 38.16% | 1.21 | 67.15% | Rs 63,425.69 | 8/24 | Yes (2024-11-04) |
| validation_benchmark | 2023-01-02 to 2024-12-31 | 37.71% | 17.39% | 1.40 | -9.16% | 0 | 0.00% | 0.00 | 99.16% | Rs 4,725.50 | 9/24 | No |
| test | 2025-01-01 to 2026-12-24 | -2.72% | -1.39% | -0.16 | -10.35% | 41 | 29.27% | 0.85 | 44.04% | Rs 31,929.38 | 4/24 | Yes (2026-09-08) |
| test_benchmark | 2025-01-01 to 2026-12-24 | 0.47% | 0.24% | 0.08 | -19.50% | 0 | 0.00% | 0.00 | 99.01% | Rs 3,978.07 | 9/24 | No |

## Largest Single-Trade Loss vs 1% Limit

- **train**: Rs -12,721.89 (ICICIBANK.NS, 2019-08-23, GAP_STOP) — -1.27% of starting capital (1.13× the 1% planned trade risk).
- **validation**: Rs -13,038.27 (INFY.NS, 2024-11-04, SIGNAL) — -1.30% of starting capital (1.19× the 1% planned trade risk).
- **test**: Rs -11,661.62 (INFY.NS, 2026-02-04, GAP_STOP) — -1.17% of starting capital (1.13× the 1% planned trade risk).

## Profit by Calendar Year

### Train
| Year | Start Equity | End Equity | P&L | Return |
|---:|---:|---:|---:|---:|
| 2018 | Rs 1,000,000.00 | Rs 1,151,222.47 | Rs 151,222.47 | 15.12% |
| 2019 | Rs 1,151,222.47 | Rs 1,085,432.55 | Rs -65,789.91 | -5.71% |
| 2020 | Rs 1,085,432.55 | Rs 1,085,432.55 | Rs 0.00 | 0.00% |
| 2021 | Rs 1,085,432.55 | Rs 1,085,432.55 | Rs 0.00 | 0.00% |
| 2022 | Rs 1,085,432.55 | Rs 1,085,432.55 | Rs 0.00 | 0.00% |

### Validation
| Year | Start Equity | End Equity | P&L | Return |
|---:|---:|---:|---:|---:|
| 2023 | Rs 1,000,000.00 | Rs 1,092,465.02 | Rs 92,465.02 | 9.25% |
| 2024 | Rs 1,092,465.02 | Rs 1,064,424.66 | Rs -28,040.36 | -2.57% |

### Test
| Year | Start Equity | End Equity | P&L | Return |
|---:|---:|---:|---:|---:|
| 2025 | Rs 1,000,000.00 | Rs 1,071,488.33 | Rs 71,488.33 | 7.15% |
| 2026 | Rs 1,071,488.33 | Rs 972,788.07 | Rs -98,700.26 | -9.21% |

## Factor Ablation (Leave-One-Out)

### Train
| Variant | Factors | Buy Thr | Return | Delta vs ALL_5 | Sharpe | Max DD | Win Rate | Trades | Halted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ALL_5 | 5 | 3 | 8.54% | 0.00% | 0.29 | -10.32% | 41.27% | 63 | Yes |
| WITHOUT_trend | 4 | 3 | 3.22% | -5.32% | 0.18 | -10.22% | 40.48% | 42 | Yes |
| WITHOUT_momentum | 4 | 3 | 1.87% | -6.67% | 0.10 | -10.16% | 38.81% | 67 | Yes |
| WITHOUT_volume | 4 | 3 | 9.64% | 1.09% | 0.42 | -10.03% | 28.57% | 28 | Yes |
| WITHOUT_volatility | 4 | 3 | -0.13% | -8.67% | 0.00 | -10.28% | 25.00% | 8 | Yes |
| WITHOUT_session | 4 | 3 | 2.69% | -5.86% | 0.14 | -10.31% | 31.82% | 22 | Yes |

- **trend**: removing it gave 3.22% (vs 8.54% with all 5; Sharpe 0.18 vs 0.29) → helped (+5.32% return when included).
- **momentum**: removing it gave 1.87% (vs 8.54% with all 5; Sharpe 0.10 vs 0.29) → helped (+6.67% return when included).
- **volume**: removing it gave 9.64% (vs 8.54% with all 5; Sharpe 0.42 vs 0.29) → hurt (-1.09% return when included).
- **volatility**: removing it gave -0.13% (vs 8.54% with all 5; Sharpe 0.00 vs 0.29) → helped (+8.67% return when included).
- **session**: removing it gave 2.69% (vs 8.54% with all 5; Sharpe 0.14 vs 0.29) → helped (+5.86% return when included).

### Validation
| Variant | Factors | Buy Thr | Return | Delta vs ALL_5 | Sharpe | Max DD | Win Rate | Trades | Halted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ALL_5 | 5 | 3 | 6.44% | 0.00% | 0.35 | -11.16% | 38.16% | 76 | Yes |
| WITHOUT_trend | 4 | 3 | -6.06% | -12.50% | -0.40 | -10.66% | 36.47% | 85 | Yes |
| WITHOUT_momentum | 4 | 3 | -6.40% | -12.85% | -0.34 | -10.23% | 29.90% | 97 | Yes |
| WITHOUT_volume | 4 | 3 | 8.02% | 1.57% | 0.45 | -11.05% | 25.00% | 48 | Yes |
| WITHOUT_volatility | 4 | 3 | 7.53% | 1.09% | 0.37 | -9.56% | 39.74% | 78 | No |
| WITHOUT_session | 4 | 3 | 23.68% | 17.24% | 1.04 | -10.41% | 29.79% | 47 | Yes |

- **trend**: removing it gave -6.06% (vs 6.44% with all 5; Sharpe -0.40 vs 0.35) → helped (+12.50% return when included).
- **momentum**: removing it gave -6.40% (vs 6.44% with all 5; Sharpe -0.34 vs 0.35) → helped (+12.85% return when included).
- **volume**: removing it gave 8.02% (vs 6.44% with all 5; Sharpe 0.45 vs 0.35) → hurt (-1.57% return when included).
- **volatility**: removing it gave 7.53% (vs 6.44% with all 5; Sharpe 0.37 vs 0.35) → hurt (-1.09% return when included).
- **session**: removing it gave 23.68% (vs 6.44% with all 5; Sharpe 1.04 vs 0.35) → hurt (-17.24% return when included).

## Parameter Sensitivity (No Tuning Performed)

### Train
| Buy Thr | Stop ATR | Return | CAGR | Sharpe | Max DD | Win Rate | Trades | Halted |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 1.5 | 5.83% | 1.14% | 0.19 | -10.29% | 39.36% | 94 | Yes |
| 2 | 2.0 | 6.33% | 1.24% | 0.24 | -10.62% | 39.44% | 71 | Yes |
| 2 | 2.5 | 5.22% | 1.02% | 0.20 | -10.54% | 41.89% | 74 | Yes |
| 3 | 1.5 | 5.89% | 1.15% | 0.21 | -10.22% | 36.76% | 68 | Yes |
| 3 | 2.0 | 8.54% | 1.66% | 0.29 | -10.32% | 41.27% | 63 | Yes |
| 3 | 2.5 | 8.15% | 1.58% | 0.29 | -10.01% | 41.67% | 60 | Yes |
| 4 | 1.5 | 6.09% | 1.19% | 0.30 | -10.26% | 31.58% | 38 | Yes |
| 4 | 2.0 | 4.68% | 0.92% | 0.23 | -10.08% | 37.50% | 32 | Yes |
| 4 | 2.5 | 3.24% | 0.64% | 0.17 | -10.09% | 40.00% | 35 | Yes |

### Validation
| Buy Thr | Stop ATR | Return | CAGR | Sharpe | Max DD | Win Rate | Trades | Halted |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 1.5 | 17.72% | 8.52% | 0.74 | -10.19% | 36.05% | 86 | Yes |
| 2 | 2.0 | 14.68% | 7.10% | 0.62 | -10.98% | 37.23% | 94 | Yes |
| 2 | 2.5 | 17.37% | 8.35% | 0.75 | -10.18% | 39.44% | 71 | Yes |
| 3 | 1.5 | 16.28% | 7.85% | 0.73 | -10.58% | 38.16% | 76 | Yes |
| 3 | 2.0 | 6.44% | 3.18% | 0.35 | -11.16% | 38.16% | 76 | Yes |
| 3 | 2.5 | 11.72% | 5.71% | 0.56 | -10.52% | 41.18% | 68 | Yes |
| 4 | 1.5 | 5.12% | 2.53% | 0.33 | -9.29% | 28.33% | 60 | No |
| 4 | 2.0 | 5.01% | 2.48% | 0.32 | -10.29% | 35.09% | 57 | Yes |
| 4 | 2.5 | 4.09% | 2.03% | 0.26 | -11.08% | 37.04% | 54 | Yes |

## Assumptions & Key Limits

- **Costs:** flat `0.15%` charges + `0.05%` slippage per side (assumption, not verified broker rates).
- **Survivorship bias:** universe uses today's 10 large-cap NSE stocks.
- **Daily bars:** intraday high/low order is unknown; opening gaps can exceed the 1% stop loss limit and open positions can push drawdown past 10%.
- **Small universe:** only 10 stocks; results are historical simulations with no guarantee of future performance.
