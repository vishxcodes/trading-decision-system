"""Factor ablation (leave-one-out) and parameter sensitivity analysis."""

from __future__ import annotations

import math
from typing import Any

import pandas as pd

from src.backtest.runner import run_backtest
from src.config import AppConfig
from src.engine.decision import get_factor_weights
from src.factors.registry import FACTOR_NAMES
from src.report.metrics import compute_metrics


def ablation_buy_threshold(num_factors: int, fraction: float) -> int:
    """Scale buy threshold as ceil(fraction * num_factors) from config.yaml."""
    return int(math.ceil(fraction * num_factors))


def run_ablation(
    data: dict[str, pd.DataFrame],
    period_start: str,
    period_end: str,
    config: AppConfig,
    period_name: str,
    factor_bundles: dict[str, pd.DataFrame] | None = None,
    disable_drawdown_halt: bool = False,
) -> pd.DataFrame:
    """Run baseline (all 5 factors) then remove one factor at a time."""
    full_weights = get_factor_weights(config.factors)
    fraction = config.evaluation.ablation_threshold_fraction

    runs: list[tuple[str, dict[str, float], int]] = [
        ("ALL_5", dict(full_weights), ablation_buy_threshold(len(FACTOR_NAMES), fraction))
    ]
    for dropped in FACTOR_NAMES:
        subset = {k: v for k, v in full_weights.items() if k != dropped}
        runs.append(
            (f"WITHOUT_{dropped}", subset, ablation_buy_threshold(len(subset), fraction))
        )

    rows: list[dict[str, Any]] = []
    baseline_ret: float | None = None
    baseline_sharpe: float | None = None
    baseline_dd: float | None = None

    for variant, weights, buy_thr in runs:
        res = run_backtest(
            data=data,
            period_start=period_start,
            period_end=period_end,
            config=config,
            period_name=f"{period_name}_{variant}",
            active_weights=weights,
            buy_threshold=buy_thr,
            factor_bundles=factor_bundles,
            disable_drawdown_halt=disable_drawdown_halt,
        )
        m = compute_metrics(
            equity_curve=res.equity_curve,
            trades=res.trades,
            start_capital=config.risk.capital,
            monthly_target=config.risk.monthly_target,
            risk_per_trade=config.risk.risk_per_trade,
            label=variant,
            halted=res.halted,
            halt_date=res.halt_date,
        )
        if baseline_ret is None:
            baseline_ret = m["total_return"]
            baseline_sharpe = m["sharpe"]
            baseline_dd = m["max_drawdown"]

        rows.append(
            {
                "variant": variant,
                "num_factors": len(weights),
                "buy_threshold": buy_thr,
                "total_return": m["total_return"],
                "return_delta_vs_all5": m["total_return"] - baseline_ret,
                "cagr": m["cagr"],
                "sharpe": m["sharpe"],
                "sharpe_delta_vs_all5": m["sharpe"] - (baseline_sharpe or 0.0),
                "max_drawdown": m["max_drawdown"],
                "dd_delta_vs_all5": m["max_drawdown"] - (baseline_dd or 0.0),
                "win_rate": m["win_rate"],
                "profit_factor": m["profit_factor"],
                "trade_count": m["trade_count"],
                "costs_paid": m["costs_paid"],
                "halted": m["halted"],
                "halt_date": m["halt_date"],
            }
        )

    return pd.DataFrame(rows)


def run_sensitivity(
    data: dict[str, pd.DataFrame],
    period_start: str,
    period_end: str,
    config: AppConfig,
    period_name: str,
    factor_bundles: dict[str, pd.DataFrame] | None = None,
    buy_thresholds: tuple[int, ...] | None = None,
    stop_multipliers: tuple[float, ...] | None = None,
) -> pd.DataFrame:
    """Evaluate buy_threshold x ATR stop multiple grid honestly (no tuning)."""
    thresholds = (
        config.evaluation.sensitivity_buy_thresholds
        if buy_thresholds is None
        else buy_thresholds
    )
    multipliers = (
        config.evaluation.sensitivity_stop_multipliers
        if stop_multipliers is None
        else stop_multipliers
    )

    rows: list[dict[str, Any]] = []
    for buy_thr in thresholds:
        for stop_mult in multipliers:
            res = run_backtest(
                data=data,
                period_start=period_start,
                period_end=period_end,
                config=config,
                period_name=f"{period_name}_b{buy_thr}_s{stop_mult}",
                buy_threshold=buy_thr,
                stop_multiple=stop_mult,
                factor_bundles=factor_bundles,
            )
            m = compute_metrics(
                equity_curve=res.equity_curve,
                trades=res.trades,
                start_capital=config.risk.capital,
                monthly_target=config.risk.monthly_target,
                risk_per_trade=config.risk.risk_per_trade,
                label=f"buy>={buy_thr}, stop={stop_mult}ATR",
                halted=res.halted,
                halt_date=res.halt_date,
            )
            rows.append(
                {
                    "buy_threshold": buy_thr,
                    "stop_atr_multiple": stop_mult,
                    "total_return": m["total_return"],
                    "cagr": m["cagr"],
                    "sharpe": m["sharpe"],
                    "max_drawdown": m["max_drawdown"],
                    "win_rate": m["win_rate"],
                    "profit_factor": m["profit_factor"],
                    "trade_count": m["trade_count"],
                    "costs_paid": m["costs_paid"],
                    "halted": m["halted"],
                    "halt_date": m["halt_date"],
                }
            )

    return pd.DataFrame(rows)
