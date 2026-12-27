# AI Log

Tracks what AI generated, any mistake found, and what the user changed or rejected after each task.  
No entries are invented.

---

## Task 1 — Setup and Data
- **AI generated:** Created project structure (`src/{data,factors,engine,risk,backtest,report}`, `tests/`, `data/`, `reports/`), `config.yaml`, pinned `requirements.txt`, `README.md`, `app.py` and `run.py` stubs, `src/config.py`, `src/data/{downloader,loader,validator}.py`, and `tests/test_data.py`. Downloaded split/dividend-adjusted daily OHLCV (`auto_adjust=True`, `2016-01-01` to `2026-12-24` inclusive via exclusive `end="2026-12-25"`) for all 10 NSE `.NS` tickers into `data/<ticker>.csv`.
- **Mistakes / issues found:**
  - Initially built Task 1 against an earlier draft roadmap (`2017` start, `matplotlib`, slightly different `config.yaml` schema). Caught the mismatch after reading the updated `ROADMAP.md` and aligned `config.yaml`, `src/config.py`, `src/data/*`, `requirements.txt` (`plotly==7.3.0`, pinned versions), and `tests/test_data.py` to match `ROADMAP.md` exactly; removed superseded 2017 CSVs and re-downloaded from `2016-01-01`.
  - `yfinance` and `plotly` were missing in the local Python 3.13 environment (`pytest` failed initial collection before `yfinance` was installed). Installed `yfinance==1.9.0` and `plotly==7.3.0`.
  - First `yfinance` download failed inside the offline sandbox (DNS error); succeeded once run with network permission.
- **Verification & data notes:**
  - `pytest`: 5/5 passed (`config.yaml` schema, exclusive end date, synthetic test-period lock, validator anomaly checks incl. missing peer days, MultiIndex normalization).
  - Locked quality table (`2016-01-01` to `2024-12-31`, test period excluded): all 10 tickers have 2,221 rows, 0 duplicate dates, 0 missing values, 0 zero-volume days, 0 `high < low`, 0 missing days vs peers, 0 non-positive OHLC prices.
  - 1 flagged `>20%` move: `SBIN.NS` on `2017-10-25` (`+27.69%`, volume `262.68M` vs `17.20M` prior day — warm-up period, retained untouched as a real market event).
- **User changes / rejections:** User replaced `ROADMAP.md` with the finalized single-source-of-truth specification before/during Task 1. Approved moving to Task 2 (retaining `SBIN.NS` 2017-10-25 row as-is).

---

## Task 2 — Factors
- **AI generated:** Created `src/factors/{trend,momentum,volume,volatility,session,registry}.py` and `tests/test_factors.py`. Every factor returns integer scores in `{-1, 0, +1}`, uses only config parameters from `config.yaml`, includes a docstring explaining why it was chosen, and defaults to `0` when history is insufficient. `registry.py` also exposes raw `momentum_return` and `atr` (14-day simple mean of true range) for reuse by the backtester.
- **Mistakes / issues found:** None. All 5 factors matched hand-calculated expectations on the first run; verified zero look-ahead by truncating `TCS.NS` at `2022-06-30` and confirming identical scores up to that date.
- **Verification & notes:**
  - `pytest`: 14/14 passed (5 data tests + 9 factor tests incl. hand-made data, zero-volume edge case, ATR simple mean, no-look-ahead truncation test, and output range check).
  - Locked distribution check (`2018-2024`, test period excluded): all 5 factors vary cleanly; `volatility` sits close to its theoretical `20% / 40% / 40%` split; `session` leans negative (`52.6%` `-1`, `18.4%` `0`, `29.0%` `+1`), which is consistent with overnight gaps often outperforming intraday returns — its real value will be measured honestly in Task 5's ablation.
- **User changes / rejections:** Approved moving to Task 3.

---

## Task 3 — Decision Engine
- **AI generated:** Created `src/engine/decision.py` (`Decision` dataclass, `get_factor_weights`, `compute_weighted_total`, `format_reason`, `decide_row`, `query_decision`) and `tests/test_engine.py`. Reads weights and thresholds from `config.yaml`, enforces test-period lock in `query_decision`, and emits plain-English explanations for every action (`BUY`, `SELL`, `HOLD`, `STAY OUT`).
- **Mistakes / issues found:** Initial `decide_row` filtered displayed `clean_scores` by `name in scores` rather than `name in weights and name in scores`, which would have printed excluded factors in ablation reasons even though they were omitted from `total` and `max_score`. Fixed before running tests.
- **Verification & notes:**
  - `pytest`: 18/18 passed (4 new decision-engine tests covering BUY/STAY OUT, SELL/HOLD, custom weights/ablation subset, and test-locked `query_decision`).
  - Sample query on `2024-12-31` returned clean reasons for every stock (e.g., `BUY ICICIBANK.NS: score 5/5. ...`, `STAY OUT RELIANCE.NS: score -3/5. ...`).
- **User changes / rejections:** Approved moving to Task 4.

---

## Task 4 — Risk and Backtester
- **AI generated:** Created `src/risk/rules.py` (slippage, fixed ATR stop, exact cost-inclusive risk-per-share, position sizing capped by 1% risk / 20% equity / cash, monthly target check, drawdown halt check), `src/backtest/runner.py` (event-by-event daily simulator following exact Section 8 open/intraday/close/signal order, missing-bar carry, intraday stop cash settlement next day, no same-day re-entry, all exit labels), and `tests/test_risk_backtest.py`.
- **Mistakes / issues found:**
  - Left a redundant `hasattr(config.risk, "initial_capital")` check in `src/backtest/runner.py`; simplified immediately to `config.risk.capital`.
  - Three synthetic test fixtures in `tests/test_risk_backtest.py` had setup errors on first run: (1) `test_gap_below_stop` fed score `0` on day 1 (triggering `SIGNAL` exit before `GAP_STOP`) and then score `1` on day 2 (triggering a second entry on day 3); (2) `test_monthly_target` asserted entry on `2024-02-02` instead of `2024-02-01` (first trading day of the new month, when the target resets); (3) `test_drawdown_halt` used `risk_per_trade=0.10` with `atr=20`, sizing only 25% of equity so the 20% drop was only -5% drawdown instead of >=10%. Fixed all three test fixtures — no bugs found in backtester logic.
- **Verification & notes:**
  - `pytest`: 24/24 passed (6 new risk/backtest tests covering hand-calculated sizing, gap stop, entry-day intraday stop, costs, non-negative cash, monthly target blocking, and drawdown halt).
  - First real Train run (`2018-01-01` to `2022-12-31`, test period locked): 63 trades (`SIGNAL` 36, `STOP` 22, `DRAWDOWN_HALT` 3, `GAP_STOP` 2), min cash ₹6.41, halted on `2019-09-19`, final equity ₹10,85,432.55. Verified first 3 trades against CSV OHLC prices and cost formulas.
- **User changes / rejections:** Approved moving to Task 5.

---

## Task 5 — Evaluation
- **AI generated:** Created `src/report/{metrics,benchmark,analysis,writer}.py`, wired `run.py` CLI (defaulting to train + validation only; `--final` wired but not executed), and created `tests/test_report.py`. Generated CSVs, labeled Plotly HTML charts (`"Historical Simulation"` + exact period), and `reports/summary.md`.
- **Mistakes / issues found:** Typo in `src/report/metrics.py` (`target_hit_intramth` instead of `target_hit_intramonth`) raised `NameError` on first run of both `pytest` and `python3 run.py`. Fixed immediately and re-verified.
- **Verification & honest findings (train + validation only, 2025+ locked):**
  - `pytest`: 27/27 passed (3 new report tests covering ablation threshold scaling, metrics/monthly returns, and benchmark costs).
  - `python3 run.py` completed cleanly, writing all CSVs, HTML charts, and `reports/summary.md` (no test files generated).
  - Strategy trailed equal-weight buy-and-hold in both Train (`+8.54%` vs `+125.08%`, halted `2019-09-19`) and Validation (`+6.44%` vs `+37.71%`, halted `2024-11-04`), largely due to drawdown halts and higher trading costs.
  - Ablation: `trend` and `momentum` helped consistently in both periods; `volume` hurt slightly in both; `volatility` helped in Train (`+8.67%`) and hurt slightly in Validation (`-1.09%`); `session` (own construction) helped in Train (`+5.86%`) but hurt sharply in Validation (`-17.24%`). No parameters were tuned.
- **User changes / rejections:** Approved moving to Task 6.

---

## Task 6 — Dashboard
- **AI generated:** Built read-only Streamlit dashboard in `app.py` (no factor/engine/backtest logic — reads only saved CSVs from `reports/`). Pages: `Today` (scores, decision, reason), `Backtest` (KPIs, halt banner, Plotly equity vs benchmark, drawdown, monthly returns, yearly table, largest loss vs 1% limit), `Trades` (filterable by period, ticker, exit label, outcome), and `Factors` (leave-one-out ablation bar chart + table, sensitivity heatmap + table). Every chart displays its exact data period and `"Historical Simulation"`. Enforces test lock so nothing after `2024-12-31` is shown unless `reports/equity_test.csv` exists. Added `tests/test_app_smoke.py`.
- **Mistakes / issues found:** None.
- **Verification & notes:**
  - `pytest`: 29/29 passed, including Streamlit `AppTest` rendering all four pages (`Today`, `Backtest`, `Trades`, `Factors`) with zero exceptions and confirming `test` is locked out when `equity_test.csv` is absent.
- **User changes / rejections:** Kept all `config.yaml` settings unchanged; authorized initializing git, tagging `frozen`, and running Task 7 (`--final`) once.

---

## Task 7 — Final Test
- **AI generated:** Created `.gitignore` (committing `data/*.csv` while ignoring caches and large regenerable `reports/*.html` bundles), initialized git, committed frozen state (`57137a3`), created tag `frozen`, and executed `python3 run.py --final` **once**. Did not modify any parameter afterwards.
- **Mistakes / issues found:** No code bugs. Post-run read-only quality check on the newly unlocked `2025–2026` data revealed `volume == 0` on `2025-03-18` (9 stocks; not `ITC.NS`) and `2026-01-15` (all 10 stocks) in the raw `yfinance` feed (0 duplicates, 0 NaNs, 0 `high < low`, 0 missing peer days, 0 `>20%` moves). Existing zero-volume guard in `src/factors/volume.py` handled these safely; data and frozen run were left untouched.
- **Verification & honest final results:**
  - `train` (`2018-01-01` to `2022-12-30`): `+8.54%` (Sharpe `0.29`, Max DD `-10.32%`, 63 trades, Win Rate `41.27%`, PF `1.31`, costs `Rs 52,710.26`, halted `2019-09-19`) vs benchmark `+125.08%` (`-33.81%` DD).
  - `validation` (`2023-01-02` to `2024-12-31`): `+6.44%` (Sharpe `0.35`, Max DD `-11.16%`, 76 trades, Win Rate `38.16%`, PF `1.21`, costs `Rs 63,425.69`, halted `2024-11-04`) vs benchmark `+37.71%` (`-9.16%` DD).
  - `test` (`2025-01-01` to `2026-12-24`): `-2.72%` (Sharpe `-0.16`, Max DD `-10.35%`, 41 trades, Win Rate `29.27%`, PF `0.85`, costs `Rs 31,929.38`, halted `2026-09-08`) vs benchmark `+0.47%` (`-19.50%` DD).
  - Note: Test costs (`Rs 31,929.38`, `3.19%` of capital) exceeded the entire net loss (`-2.72%`), and the drawdown halt cut max DD nearly in half vs benchmark (`-10.35%` vs `-19.50%`).
- **User changes / rejections:** Approved pushing frozen state (`57137a3`, tag `frozen`) and Task 7 results (`5803433`) to GitHub (`https://github.com/vishxcodes/trading-decision-system`). Requested post-test no-halt diagnostic, dashboard halt warning, config-driven evaluation grid, `PROJECT_GUIDE.md` max-hold fix, and Task 8 submission without changing strategy parameters, trading rules, or official results.

---

## Task 8 — Submission & Post-Test Diagnostic
- **AI generated:**
  - Added optional `disable_drawdown_halt: bool = False` flag in `src/backtest/runner.py` and `src/report/analysis.py` (default `False`; official behavior unchanged).
  - Created `src/report/diagnostic.py` (`python3 -m src.report.diagnostic`) running leave-one-out ablation with drawdown halt disabled on **train and validation only** (`final=False`), saved separately as `reports/diagnostic_ablation_no_halt_{train,validation}.csv` with `diagnostic="post-test diagnostic"`.
  - Moved `ablation_threshold_fraction`, `sensitivity_buy_thresholds`, and `sensitivity_stop_multipliers` into `evaluation:` in `config.yaml` and `EvaluationConfig` in `src/config.py` (identical values `0.6`, `[2, 3, 4]`, `[1.5, 2.0, 2.5]`).
  - Added a warning banner on the dashboard `Today` page (`app.py`) when the latest run is halted, stating **"signals would not be traded."**
  - Fixed the max-holding-period snippet in `PROJECT_GUIDE.md` (defining `max_hold_days` in config and checking inside the signal loop with `pending_exits[ticker] = "Max holding period"; continue`).
  - Created/updated submission deliverables: `README.md`, `reports/BACKTEST.md`, `ONE_PAGE.md`, and `DEMO_SCRIPT.md`.
  - Added tests for `evaluation` config loading, `disable_drawdown_halt=True`, and the `Today` page halt warning.
- **Mistakes / issues found:**
  - Initial `DEMO_SCRIPT.md` said `29 passing tests` instead of `31`; updated immediately.
  - First clean-folder test in `/tmp/trading_clean_check` (before running `python3 run.py`) caught that `test_today_page_warns_when_latest_run_is_halted` failed when `reports/metrics_summary.csv` did not exist yet; added `pytest.skip` guard so a clean checkout passes before and after `python3 run.py`.
  - Clean-folder test used the existing Python environment (fresh `pip install` into a brand-new venv was not run inside the offline sandbox).
- **Verification:**
  - SHA-256 hashes of all 12 official `reports/*.csv` files matched identically before and after all edits (`ALL OFFICIAL FILES UNCHANGED: True`).
  - Workspace `python3 -m pytest -v`: `31 passed in 2.04s`.
  - Clean-folder `/tmp/trading_clean_check`: `30 passed, 1 skipped` before `run.py`, `31 passed` after `run.py`, and exact `cmp` match on `ablation_{train,validation}.csv`, `sensitivity_{train,validation}.csv`, and `equity_{train,validation}.csv`.
- **User changes / rejections:** *(Pending user review of diff and Task 8 submission.)*

---

## Post-Submission Cleanup — Remove Streamlit
- **AI generated:** Deleted `app.py` and `tests/test_app_smoke.py`; removed `streamlit==1.50.0` from `requirements.txt` (kept `plotly==7.3.0` for `src/report/writer.py`). Updated `README.md` (Node.js 20+ prerequisite and exact 4-step setup: Python requirements, JSON export, `npm install`, `npm run dev`), `ONE_PAGE.md`, `DEMO_SCRIPT.md`, and `PROJECT_GUIDE.md` (test count updated from 33 to 30). Added a one-line note in `ROADMAP.md` and `UI_PROMPT.md` that Streamlit was later replaced by React.
- **Mistakes / issues found:** Fresh-clone test caught that bare `.venv/bin/pytest -v` (as originally written in `README.md` and `DEMO_SCRIPT.md`) failed collection with `ModuleNotFoundError: No module named 'src'` because pytest's console script does not add `.` to `sys.path`. Updated both docs to `python -m pytest -v` and re-verified.
- **User changes / rejections:** Requested removing Streamlit so React in `web/` is the sole UI, keeping `plotly` and leaving strategy code, config values, official results, and the `frozen` tag untouched.
