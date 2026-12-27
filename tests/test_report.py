"""Unit tests for evaluation metrics, benchmark accounting, and ablation scaling."""

from __future__ import annotations

import pandas as pd
import pytest

from src.config import AppConfig, CostsConfig, RiskConfig, load_config
from src.report.analysis import ablation_buy_threshold
from src.report.benchmark import run_benchmark
from src.report.metrics import compute_metrics, compute_monthly_returns


def test_ablation_buy_threshold_formula() -> None:
    cfg = load_config()
    frac = cfg.evaluation.ablation_threshold_fraction
    assert ablation_buy_threshold(5, frac) == 3
    assert ablation_buy_threshold(4, frac) == 3
    assert ablation_buy_threshold(3, frac) == 2


def test_compute_metrics_and_monthly_returns_on_synthetic_data() -> None:
    dates = pd.to_datetime(
        ["2024-01-01", "2024-01-31", "2024-02-01", "2024-02-29"]
    )
    eq = pd.DataFrame(
        {
            "equity": [100_000.0, 103_000.0, 103_000.0, 101_000.0],
            "drawdown": [0.0, 0.0, 0.0, 101_000.0 / 103_000.0 - 1.0],
            "exposure": [0.5, 0.5, 0.5, 0.0],
            "monthly_target_hit": [False, True, False, False],
        },
        index=dates,
    )
    trades = pd.DataFrame(
        {
            "ticker": ["AAA.NS", "BBB.NS"],
            "net_pnl": [4_000.0, -1_500.0],
            "total_costs": [100.0, 80.0],
            "risk_amount_planned": [1_000.0, 1_000.0],
            "exit_date": ["2024-01-20", "2024-02-15"],
            "exit_label": ["SIGNAL", "STOP"],
        }
    )

    monthly = compute_monthly_returns(eq, start_capital=100_000.0, monthly_target=0.02)
    assert list(monthly["month"]) == ["2024-01", "2024-02"]
    assert monthly.loc[0, "return_pct"] == pytest.approx(0.03)
    assert bool(monthly.loc[0, "hit_target_month_end"]) is True
    assert monthly.loc[1, "return_pct"] == pytest.approx(101_000.0 / 103_000.0 - 1.0)
    assert bool(monthly.loc[1, "hit_target_month_end"]) is False

    m = compute_metrics(
        equity_curve=eq,
        trades=trades,
        start_capital=100_000.0,
        monthly_target=0.02,
        risk_per_trade=0.01,
        label="synth",
    )
    assert m["total_return"] == pytest.approx(0.01)
    assert m["trade_count"] == 2
    assert m["win_rate"] == pytest.approx(0.5)
    assert m["avg_win"] == pytest.approx(4_000.0)
    assert m["avg_loss"] == pytest.approx(-1_500.0)
    assert m["profit_factor"] == pytest.approx(4_000.0 / 1_500.0)
    assert m["costs_paid"] == pytest.approx(180.0)
    assert m["largest_loss"] == pytest.approx(-1_500.0)
    assert m["largest_loss_ratio_to_limit"] == pytest.approx(1.5)
    assert m["months_hit_2pct_end"] == 1
    assert m["months_missed_2pct_end"] == 1


def test_benchmark_buys_first_open_and_sells_last_close_with_costs() -> None:
    base = load_config()
    cfg = AppConfig(
        tickers=("AAA.NS", "BBB.NS"),
        data=base.data,
        periods=base.periods,
        factors=base.factors,
        engine=base.engine,
        risk=RiskConfig(
            capital=100_000.0,
            risk_per_trade=0.01,
            max_position_pct=0.20,
            max_positions=5,
            atr_stop_multiple=2.0,
            monthly_target=0.02,
            max_drawdown=0.10,
        ),
        costs=CostsConfig(charges_per_side=0.0015, slippage_per_side=0.0005),
        evaluation=base.evaluation,
        data_dir=base.data_dir,
        reports_dir=base.reports_dir,
    )
    dates = pd.to_datetime(["2024-01-01", "2024-01-02"])
    data = {
        "AAA.NS": pd.DataFrame(
            {"open": [100.0, 110.0], "high": [105.0, 112.0], "low": [99.0, 108.0], "close": [100.0, 110.0], "volume": [1000, 1000]},
            index=dates,
        ),
        "BBB.NS": pd.DataFrame(
            {"open": [100.0, 100.0], "high": [101.0, 101.0], "low": [99.0, 99.0], "close": [100.0, 100.0], "volume": [1000, 1000]},
            index=dates,
        ),
    }

    bench = run_benchmark(data, "2024-01-01", "2024-01-02", cfg, period_name="bench")
    # Flat BBB + +10% AAA = +5% gross minus round-trip costs (~0.40%).
    final_eq = float(bench.equity_curve["equity"].iloc[-1])
    assert 104_400.0 < final_eq < 104_700.0
    assert bench.total_costs > 0.0
    assert (bench.equity_curve["cash"] >= 0.0).all()
