"""Export Python reports, cached OHLCV bars, and factor history as static JSON.

Reads existing outputs from `reports/` and cached CSVs from `data/` and writes
strict JSON (no NaN/Infinity) to `web/public/data/`.
Strictly excludes 2025+ data unless `reports/equity_test.csv` exists.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import AppConfig, load_config
from src.data.loader import load_ticker
from src.engine.decision import get_factor_weights
from src.factors.registry import FACTOR_NAMES, compute_factor_bundle

DEFAULT_WEB_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "web" / "public" / "data"

FACTOR_METADATA: list[dict[str, str]] = [
    {
        "key": "trend",
        "name": "Trend",
        "rule": "+1 if close > SMA200 and SMA50 > SMA200; -1 if both below; else 0.",
        "why": "Aligns long-only trades with the primary trend instead of fighting persistent downtrends.",
        "origin": "Standard moving-average regime filter.",
    },
    {
        "key": "momentum",
        "name": "Momentum",
        "rule": "Return from t-126 to t-21 (skips latest month). +1 > +5%, -1 < -5%, else 0.",
        "why": "Captures medium-term winners while skipping short-term reversal noise.",
        "origin": "Standard skip-month cross-sectional/time-series momentum.",
    },
    {
        "key": "volume",
        "name": "Volume confirmation",
        "rule": "20-day sum(sign(close change) * volume) / sum(volume). +1 > +0.1, -1 < -0.1, else 0.",
        "why": "Checks whether price moves are supported by heavier volume on up-days than down-days.",
        "origin": "Signed volume accumulation ratio.",
    },
    {
        "key": "volatility",
        "name": "Volatility regime",
        "rule": "252-day percentile of ATR14/close. +1 <= 0.40, -1 >= 0.80, else 0.",
        "why": "Favors calmer regimes and avoids turbulent periods where stops and gaps hurt most.",
        "origin": "ATR-based volatility regime percentile filter.",
    },
    {
        "key": "session",
        "name": "Session tug-of-war",
        "rule": "20-day sum of ln(close/open) vs ln(open/prev_close). +1 intraday > 0 and > overnight; -1 intraday < 0 and < overnight.",
        "why": "Separates market-hours buying/selling from opening gaps as a testable hypothesis.",
        "origin": "Own construction prompted by published research on overnight and intraday returns (not a new discovery or proven edge).",
    },
]

LIMITATIONS: list[str] = [
    "Survivorship bias: uses today's 10 large-cap NSE stocks, which inflates historical returns.",
    "Daily bars hide intraday order: when open > stop and low <= stop, exact sequence is unknown.",
    "Gap risk: overnight gaps can exceed the 1% per-trade loss limit (observed 1.13x to 1.19x).",
    "Drawdown overshoot: open positions can push closing equity past the 10% halt limit before next-open exit.",
    "Assumed costs: flat 0.15% charges + 0.05% slippage per side are assumptions, not verified broker rates.",
    "Small universe: only 10 stocks; results are historical simulations with no guarantee of future performance.",
]

EXCLUSIONS: list[dict[str, str]] = [
    {"item": "Short selling", "reason": "Adds borrow/margin complexity and diverges from retail cash delivery rules."},
    {"item": "Options", "reason": "Requires Greeks, expiry rolls, and intraday chains beyond a minimal 24-hour system."},
    {"item": "News sentiment", "reason": "Hard to source leak-free historical Indian equity timestamps reproducibly."},
    {"item": "Machine learning", "reason": "High overfit risk on 10 stocks and harder to explain line-by-line on a live call."},
    {"item": "Live trading", "reason": "Prohibited by hackathon rules (historical or simulated data only)."},
    {"item": "Parameter optimisation", "reason": "Searching validation or test for peak returns creates curve-fit illusions."},
]


def _clean_value(val: Any) -> Any:
    """Convert pandas/numpy scalars, NaN, and Inf into strict JSON-safe values."""
    if val is None:
        return None
    if isinstance(val, (bool, str)):
        return val
    if hasattr(val, "item"):
        val = val.item()
    if isinstance(val, float):
        if math.isnan(val) or math.isinf(val):
            return None
        return round(val, 6)
    return val


def _records_from_df(df: pd.DataFrame) -> list[dict[str, Any]]:
    return [
        {str(k): _clean_value(v) for k, v in row.items()}
        for row in df.to_dict(orient="records")
    ]


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, allow_nan=False, separators=(",", ":"))
    path.write_text(text, encoding="utf-8")


def _export_period(
    period: str,
    reports_dir: Path,
    strat_meta: dict[str, Any],
    lock_cutoff: pd.Timestamp,
    final_unlocked: bool,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    eq = pd.read_csv(reports_dir / f"equity_{period}.csv", parse_dates=["date"])
    bench = pd.read_csv(
        reports_dir / f"benchmark_equity_{period}.csv", parse_dates=["date"]
    )
    monthly = pd.read_csv(reports_dir / f"monthly_{period}.csv")
    yearly = pd.read_csv(reports_dir / f"yearly_{period}.csv")
    trades = pd.read_csv(reports_dir / f"trades_{period}.csv")

    if not final_unlocked:
        eq = eq.loc[eq["date"] <= lock_cutoff].copy()
        bench = bench.loc[bench["date"] <= lock_cutoff].copy()
        trades = trades.loc[pd.to_datetime(trades["exit_date"]) <= lock_cutoff].copy()

    merged = eq.merge(
        bench[["date", "equity", "drawdown"]].rename(
            columns={"equity": "benchmark", "drawdown": "benchmark_drawdown"}
        ),
        on="date",
        how="left",
    )
    merged["time"] = merged["date"].dt.strftime("%Y-%m-%d")
    eq_cols = [
        "time", "equity", "benchmark", "drawdown", "benchmark_drawdown",
        "cash", "invested", "exposure", "open_positions",
        "monthly_target_hit", "halted",
    ]
    trade_records = _records_from_df(trades)
    payload = {
        "period": period,
        "start_date": strat_meta["start_date"],
        "end_date": strat_meta["end_date"],
        "halted": bool(strat_meta["halted"]),
        "halt_date": strat_meta["halt_date"] or None,
        "equity": _records_from_df(merged[eq_cols]),
        "monthly": _records_from_df(monthly),
        "yearly": _records_from_df(yearly),
        "trades": trade_records,
    }
    return payload, trade_records


def _export_stocks(
    cfg: AppConfig,
    output_dir: Path,
    trades_all: list[dict[str, Any]],
    final_unlocked: bool,
) -> None:
    stocks_dir = output_dir / "stocks"
    stocks_dir.mkdir(parents=True, exist_ok=True)
    weights = get_factor_weights(cfg.factors)
    trade_start = pd.Timestamp(cfg.periods.train[0])

    for ticker in cfg.tickers:
        full_df = load_ticker(ticker, config=cfg, final=final_unlocked)
        bundle = compute_factor_bundle(full_df, cfg.factors)
        bars = full_df.loc[full_df.index >= trade_start].copy()
        scores = bundle.loc[bars.index].copy()
        scores["total"] = sum(scores[n] * weights[n] for n in FACTOR_NAMES)

        bars_out = bars.reset_index()
        bars_out["time"] = pd.to_datetime(bars_out["date"]).dt.strftime("%Y-%m-%d")
        scores_out = scores.reset_index()
        scores_out["time"] = pd.to_datetime(scores_out["date"]).dt.strftime("%Y-%m-%d")

        ticker_trades = [t for t in trades_all if t["ticker"] == ticker]
        _write_json(
            stocks_dir / f"{ticker}.json",
            {
                "ticker": ticker,
                "final_unlocked": final_unlocked,
                "bars": _records_from_df(bars_out[["time", "open", "high", "low", "close", "volume"]]),
                "factors": _records_from_df(scores_out[["time", *FACTOR_NAMES, "total", "atr"]]),
                "trades": ticker_trades,
            },
        )


def export_web_data(
    config: AppConfig | None = None,
    reports_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Export all web dashboard JSON datasets from saved reports and cached CSVs."""
    cfg = config or load_config()
    rep_dir = reports_dir or cfg.reports_dir
    out_dir = output_dir or DEFAULT_WEB_DATA_DIR
    lock_cutoff = pd.Timestamp(cfg.periods.validation[1])

    final_unlocked = (rep_dir / "equity_test.csv").exists()
    periods = ["train", "validation"] + (["test"] if final_unlocked else [])

    # Ensure stale unlocked test output is removed when test is locked.
    stale_test = out_dir / "periods" / "test.json"
    if not final_unlocked and stale_test.exists():
        stale_test.unlink()

    metrics_df = pd.read_csv(rep_dir / "metrics_summary.csv")
    metrics_by_period: dict[str, dict[str, Any]] = {}
    trades_all: list[dict[str, Any]] = []

    for period in periods:
        strat_row = _records_from_df(metrics_df.loc[metrics_df["label"] == period])[0]
        bench_row = _records_from_df(metrics_df.loc[metrics_df["label"] == f"{period}_benchmark"])[0]
        metrics_by_period[period] = {"strategy": strat_row, "benchmark": bench_row}
        payload, p_trades = _export_period(period, rep_dir, strat_row, lock_cutoff, final_unlocked)
        _write_json(out_dir / "periods" / f"{period}.json", payload)
        trades_all.extend(p_trades)

    latest_period = "test" if final_unlocked else "validation"
    latest_meta = metrics_by_period[latest_period]["strategy"]

    snap = pd.read_csv(rep_dir / "factors_snapshot.csv")
    if not final_unlocked:
        snap = snap.loc[pd.to_datetime(snap["date"]) <= lock_cutoff].copy()

    _write_json(out_dir / "metrics.json", metrics_by_period)
    _write_json(
        out_dir / "signals.json",
        {
            "date": str(snap["date"].iloc[0]) if not snap.empty else None,
            "final_unlocked": final_unlocked,
            "latest_run_label": latest_period,
            "latest_run_halted": bool(latest_meta["halted"]),
            "halt_date": latest_meta["halt_date"] or None,
            "signals": _records_from_df(snap),
        },
    )

    ab_diag: dict[str, list[dict[str, Any]]] = {}
    for p in ("train", "validation"):
        diag_path = rep_dir / f"diagnostic_ablation_no_halt_{p}.csv"
        if diag_path.exists():
            ab_diag[p] = _records_from_df(pd.read_csv(diag_path))

    _write_json(
        out_dir / "factors.json",
        {
            "ablation_official": {
                p: _records_from_df(pd.read_csv(rep_dir / f"ablation_{p}.csv"))
                for p in ("train", "validation")
            },
            "ablation_diagnostic_no_halt": ab_diag,
            "sensitivity": {
                p: _records_from_df(pd.read_csv(rep_dir / f"sensitivity_{p}.csv"))
                for p in ("train", "validation")
            },
            "diagnostic_label": "post-test diagnostic",
            "diagnostic_note": (
                "Train's permanent 10% drawdown halt triggered on 2019-09-19, leaving "
                "2020-2022 with zero trades. This post-test diagnostic disables the halt "
                "on train and validation only without changing official results."
            ),
        },
    )

    _export_stocks(cfg, out_dir, trades_all, final_unlocked)

    manifest = {
        "final_unlocked": final_unlocked,
        "lock_cutoff_date": cfg.periods.validation[1],
        "available_periods": periods,
        "tickers": list(cfg.tickers),
        "latest_run": {
            "label": latest_period,
            "halted": bool(latest_meta["halted"]),
            "halt_date": latest_meta["halt_date"] or None,
        },
        "config": {
            "data": {"start_date": cfg.data.start_date, "end_date": cfg.data.end_date, "auto_adjust": cfg.data.auto_adjust},
            "periods": {"train": list(cfg.periods.train), "validation": list(cfg.periods.validation), "test": list(cfg.periods.test)},
            "engine": {"buy_threshold": cfg.engine.buy_threshold, "exit_threshold": cfg.engine.exit_threshold},
            "risk": {
                "capital": cfg.risk.capital, "risk_per_trade": cfg.risk.risk_per_trade,
                "max_position_pct": cfg.risk.max_position_pct, "max_positions": cfg.risk.max_positions,
                "atr_stop_multiple": cfg.risk.atr_stop_multiple, "monthly_target": cfg.risk.monthly_target,
                "max_drawdown": cfg.risk.max_drawdown,
            },
            "costs": {"charges_per_side": cfg.costs.charges_per_side, "slippage_per_side": cfg.costs.slippage_per_side},
            "evaluation": {
                "ablation_threshold_fraction": cfg.evaluation.ablation_threshold_fraction,
                "sensitivity_buy_thresholds": list(cfg.evaluation.sensitivity_buy_thresholds),
                "sensitivity_stop_multipliers": list(cfg.evaluation.sensitivity_stop_multipliers),
            },
        },
        "factor_meta": FACTOR_METADATA,
        "limitations": LIMITATIONS,
        "exclusions": EXCLUSIONS,
    }
    _write_json(out_dir / "manifest.json", manifest)
    return manifest


def main() -> None:
    manifest = export_web_data()
    print(
        f"Exported web JSON to {DEFAULT_WEB_DATA_DIR} "
        f"[periods={manifest['available_periods']}, final_unlocked={manifest['final_unlocked']}]"
    )


if __name__ == "__main__":
    main()
