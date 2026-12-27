"""Unit tests for risk rules and the event-by-event daily backtester."""

from __future__ import annotations

import pandas as pd
import pytest

from src.backtest.runner import run_backtest
from src.config import AppConfig, CostsConfig, RiskConfig, load_config
from src.factors.registry import FACTOR_NAMES
from src.risk.rules import (
    apply_buy_slippage,
    apply_sell_slippage,
    compute_position_size,
    compute_risk_per_share,
    compute_stop_price,
    drawdown_limit_breached,
    monthly_target_reached,
)


def _synthetic_config(
    *,
    capital: float = 100_000.0,
    risk_per_trade: float = 0.01,
    max_position_pct: float = 0.20,
    max_positions: int = 5,
    atr_stop_multiple: float = 2.0,
    monthly_target: float = 0.02,
    max_drawdown: float = 0.10,
    charges: float = 0.0015,
    slippage: float = 0.0005,
    buy_threshold: float = 3.0,
) -> AppConfig:
    base = load_config()
    return AppConfig(
        tickers=("AAA.NS", "BBB.NS"),
        data=base.data,
        periods=base.periods,
        factors=base.factors,
        engine=base.engine.__class__(
            buy_threshold=buy_threshold,
            exit_threshold=0.0,
        ),
        risk=RiskConfig(
            capital=capital,
            risk_per_trade=risk_per_trade,
            max_position_pct=max_position_pct,
            max_positions=max_positions,
            atr_stop_multiple=atr_stop_multiple,
            monthly_target=monthly_target,
            max_drawdown=max_drawdown,
        ),
        costs=CostsConfig(
            charges_per_side=charges,
            slippage_per_side=slippage,
        ),
        evaluation=base.evaluation,
        data_dir=base.data_dir,
        reports_dir=base.reports_dir,
    )


def _make_bundle(
    dates: pd.DatetimeIndex,
    scores: list[int],
    atr: float = 5.0,
    mom: float = 0.10,
) -> pd.DataFrame:
    data = {name: scores for name in FACTOR_NAMES}
    data["momentum_return"] = [mom] * len(dates)
    data["atr"] = [atr] * len(dates)
    return pd.DataFrame(data, index=dates)


def _make_bars(
    dates: pd.DatetimeIndex,
    opens: list[float],
    highs: list[float],
    lows: list[float],
    closes: list[float],
) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "open": opens,
            "high": highs,
            "low": lows,
            "close": closes,
            "volume": [10_000] * len(dates),
        },
        index=dates,
    )


def test_hand_calculated_position_size_and_risk_per_share() -> None:
    buy_price = 100.0
    atr = 5.0
    stop = compute_stop_price(buy_price, atr, 2.0)
    assert stop == pytest.approx(90.0)

    # Hand check:
    # (100 - 90) + 100*0.0015 + 90*0.0005 + 90*0.9995*0.0015
    # = 10 + 0.15 + 0.045 + 0.1349325 = 10.3299325
    rps = compute_risk_per_share(buy_price, stop, 0.0015, 0.0005)
    assert rps == pytest.approx(10.3299325)

    risk_cfg = RiskConfig(
        capital=1_000_000,
        risk_per_trade=0.01,
        max_position_pct=0.20,
        max_positions=5,
        atr_stop_multiple=2.0,
        monthly_target=0.02,
        max_drawdown=0.10,
    )
    costs_cfg = CostsConfig(charges_per_side=0.0015, slippage_per_side=0.0005)

    # Risk-limited: floor(10,000 / 10.3299325) = 968 shares (cap allows 1,997).
    shares, stop_out, _ = compute_position_size(
        equity=1_000_000,
        available_cash=1_000_000,
        buy_price=buy_price,
        atr=atr,
        risk_cfg=risk_cfg,
        costs_cfg=costs_cfg,
    )
    assert shares == 968
    assert stop_out == pytest.approx(90.0)

    # Cap-limited when ATR is very tight (atr=1.0 -> risk allows ~4,650 shares).
    shares_cap, _, _ = compute_position_size(
        equity=1_000_000,
        available_cash=1_000_000,
        buy_price=buy_price,
        atr=1.0,
        risk_cfg=risk_cfg,
        costs_cfg=costs_cfg,
    )
    # floor(200,000 / 100.15) = 1997
    assert shares_cap == 1997

    # Cash-limited when only Rs 5,000 cash is available.
    shares_cash, _, _ = compute_position_size(
        equity=1_000_000,
        available_cash=5_000,
        buy_price=buy_price,
        atr=5.0,
        risk_cfg=risk_cfg,
        costs_cfg=costs_cfg,
    )
    # floor(5,000 / 100.15) = 49
    assert shares_cash == 49


def test_gap_below_stop_fills_at_open_and_deducts_costs() -> None:
    cfg = _synthetic_config(charges=0.0015, slippage=0.0005, max_drawdown=0.50)
    dates = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"])
    # Day 0: BUY signal on AAA.NS (all +1).
    # Day 1: Enter at open 100, stop ~= 100.05 - 10 = 90.05.
    # Day 2: Gaps open to 80 (well below stop!) -> GAP_STOP filled at open 80 with slippage.
    data = {
        "AAA.NS": _make_bars(
            dates,
            opens=[100.0, 100.0, 80.0, 80.0],
            highs=[101.0, 101.0, 82.0, 82.0],
            lows=[99.0, 99.0, 78.0, 78.0],
            closes=[100.0, 100.0, 80.0, 80.0],
        ),
        "BBB.NS": _make_bars(
            dates,
            opens=[50.0, 50.0, 50.0, 50.0],
            highs=[50.0, 50.0, 50.0, 50.0],
            lows=[50.0, 50.0, 50.0, 50.0],
            closes=[50.0, 50.0, 50.0, 50.0],
        ),
    }
    bundles = {
        "AAA.NS": _make_bundle(dates, [1, 1, 0, 0], atr=5.0),
        "BBB.NS": _make_bundle(dates, [0, 0, 0, 0], atr=2.0),
    }
    res = run_backtest(
        data,
        "2024-01-01",
        "2024-01-04",
        cfg,
        period_name="gap_test",
        factor_bundles=bundles,
    )
    assert len(res.trades) == 1
    tr = res.trades.iloc[0]
    assert tr["exit_label"] == "GAP_STOP"
    assert tr["exit_raw_price"] == pytest.approx(80.0)
    assert tr["entry_price"] == pytest.approx(apply_buy_slippage(100.0, 0.0005))
    assert tr["exit_price"] == pytest.approx(apply_sell_slippage(80.0, 0.0005))
    assert tr["net_pnl"] == pytest.approx(tr["gross_pnl"] - tr["total_costs"])
    assert tr["total_costs"] > 0.0
    assert (res.equity_curve["cash"] >= 0.0).all()


def test_entry_day_intraday_stop_triggers_and_cash_not_negative() -> None:
    cfg = _synthetic_config(max_drawdown=0.50)
    dates = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"])
    data = {
        "AAA.NS": _make_bars(
            dates,
            opens=[100.0, 100.0, 100.0],
            highs=[101.0, 101.0, 101.0],
            lows=[99.0, 88.0, 99.0],   # Day 1 dips below stop (~90.05) on entry day!
            closes=[100.0, 98.0, 100.0],
        ),
        "BBB.NS": _make_bars(
            dates,
            opens=[50.0, 50.0, 50.0],
            highs=[50.0, 50.0, 50.0],
            lows=[50.0, 50.0, 50.0],
            closes=[50.0, 50.0, 50.0],
        ),
    }
    bundles = {
        "AAA.NS": _make_bundle(dates, [1, 0, 0], atr=5.0),
        "BBB.NS": _make_bundle(dates, [0, 0, 0], atr=2.0),
    }
    res = run_backtest(
        data,
        "2024-01-01",
        "2024-01-03",
        cfg,
        period_name="stop_test",
        factor_bundles=bundles,
    )
    assert len(res.trades) == 1
    tr = res.trades.iloc[0]
    assert tr["entry_date"] == "2024-01-02"
    assert tr["exit_date"] == "2024-01-02"
    assert tr["exit_label"] == "STOP"
    assert (res.equity_curve["cash"] >= 0.0).all()


def test_monthly_target_blocks_new_entries_until_next_month() -> None:
    cfg = _synthetic_config(
        capital=100_000.0,
        risk_per_trade=0.05,
        max_position_pct=0.50,
        monthly_target=0.02,
        max_drawdown=0.50,
        charges=0.0,
        slippage=0.0,
    )
    dates = pd.to_datetime(
        ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-02-01", "2024-02-02"]
    )
    # AAA enters Jan 2 at 100 and jumps to 120 (+20% on position -> +10% portfolio > +2% target!).
    # BBB signals BUY on Jan 2 and Jan 3 (same month -> BLOCKED) and Feb 1 (next month -> ALLOWED).
    data = {
        "AAA.NS": _make_bars(
            dates,
            opens=[100.0, 100.0, 120.0, 120.0, 120.0, 120.0],
            highs=[100.0, 121.0, 121.0, 121.0, 121.0, 121.0],
            lows=[100.0, 100.0, 120.0, 120.0, 120.0, 120.0],
            closes=[100.0, 120.0, 120.0, 120.0, 120.0, 120.0],
        ),
        "BBB.NS": _make_bars(
            dates,
            opens=[100.0, 100.0, 100.0, 100.0, 100.0, 100.0],
            highs=[100.0, 100.0, 100.0, 100.0, 100.0, 100.0],
            lows=[100.0, 100.0, 100.0, 100.0, 100.0, 100.0],
            closes=[100.0, 100.0, 100.0, 100.0, 100.0, 100.0],
        ),
    }
    bundles = {
        "AAA.NS": _make_bundle(dates, [1, 1, 1, 1, 1, 1], atr=5.0),
        "BBB.NS": _make_bundle(dates, [0, 1, 1, 1, 1, 1], atr=5.0),
    }
    res = run_backtest(
        data,
        "2024-01-01",
        "2024-02-02",
        cfg,
        period_name="target_test",
        factor_bundles=bundles,
    )
    bbb_trades = res.trades[res.trades["ticker"] == "BBB.NS"]
    assert len(bbb_trades) == 1
    assert bbb_trades.iloc[0]["entry_date"] == "2024-02-01"
    assert bool(res.equity_curve.loc["2024-01-02", "monthly_target_hit"]) is True
    assert bool(res.equity_curve.loc["2024-02-01", "monthly_target_hit"]) is False


def test_drawdown_halt_liquidates_next_open_and_halts() -> None:
    cfg = _synthetic_config(
        capital=100_000.0,
        risk_per_trade=0.50,
        max_position_pct=0.80,
        monthly_target=0.50,
        max_drawdown=0.10,
        charges=0.0,
        slippage=0.0,
    )
    dates = pd.to_datetime(
        ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"]
    )
    # Use a wide stop (atr=20 -> stop=60) so the trade stays open through a 20% drop at close,
    # triggering the 10% portfolio drawdown halt (80% * -20% = -16%).
    data = {
        "AAA.NS": _make_bars(
            dates,
            opens=[100.0, 100.0, 80.0, 75.0, 90.0],
            highs=[100.0, 100.0, 80.0, 75.0, 90.0],
            lows=[100.0, 80.0, 75.0, 75.0, 90.0],
            closes=[100.0, 80.0, 75.0, 75.0, 90.0],
        ),
        "BBB.NS": _make_bars(
            dates,
            opens=[50.0, 50.0, 50.0, 50.0, 50.0],
            highs=[50.0, 50.0, 50.0, 50.0, 50.0],
            lows=[50.0, 50.0, 50.0, 50.0, 50.0],
            closes=[50.0, 50.0, 50.0, 50.0, 50.0],
        ),
    }
    bundles = {
        "AAA.NS": _make_bundle(dates, [1, 1, 1, 1, 1], atr=20.0),
        "BBB.NS": _make_bundle(dates, [0, 1, 1, 1, 1], atr=2.0),
    }
    res = run_backtest(
        data,
        "2024-01-01",
        "2024-01-05",
        cfg,
        period_name="halt_test",
        factor_bundles=bundles,
    )
    assert res.halted is True
    assert res.halt_date == "2024-01-02"
    assert len(res.trades) == 1
    tr = res.trades.iloc[0]
    assert tr["exit_label"] == "DRAWDOWN_HALT"
    assert tr["exit_date"] == "2024-01-03"
    assert tr["exit_raw_price"] == pytest.approx(80.0)
    # BBB must never be entered after the halt.
    assert (res.trades["ticker"] != "BBB.NS").all()


def test_disable_drawdown_halt_flag_allows_continuing_run() -> None:
    cfg = _synthetic_config(
        capital=100_000.0,
        risk_per_trade=0.50,
        max_position_pct=0.80,
        monthly_target=0.50,
        max_drawdown=0.10,
        charges=0.0,
        slippage=0.0,
    )
    dates = pd.to_datetime(
        ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"]
    )
    data = {
        "AAA.NS": _make_bars(
            dates,
            opens=[100.0, 100.0, 80.0, 75.0, 90.0],
            highs=[100.0, 100.0, 80.0, 75.0, 90.0],
            lows=[100.0, 80.0, 75.0, 75.0, 90.0],
            closes=[100.0, 80.0, 75.0, 75.0, 90.0],
        ),
        "BBB.NS": _make_bars(
            dates,
            opens=[50.0, 50.0, 50.0, 50.0, 50.0],
            highs=[50.0, 50.0, 50.0, 50.0, 50.0],
            lows=[50.0, 50.0, 50.0, 50.0, 50.0],
            closes=[50.0, 50.0, 50.0, 50.0, 50.0],
        ),
    }
    bundles = {
        "AAA.NS": _make_bundle(dates, [1, 1, 1, 1, 1], atr=20.0),
        "BBB.NS": _make_bundle(dates, [0, 1, 1, 1, 1], atr=2.0),
    }
    res = run_backtest(
        data,
        "2024-01-01",
        "2024-01-05",
        cfg,
        period_name="no_halt_diag",
        factor_bundles=bundles,
        disable_drawdown_halt=True,
    )
    assert res.halted is False
    assert res.halt_date is None
    assert (res.trades["exit_label"] != "DRAWDOWN_HALT").all()
    assert (res.trades["ticker"] == "BBB.NS").any()


def test_target_and_drawdown_helpers() -> None:
    assert monthly_target_reached(102.0, 100.0, 0.02) is True
    assert monthly_target_reached(101.99, 100.0, 0.02) is False
    assert drawdown_limit_breached(90.0, 100.0, 0.10) is True
    assert drawdown_limit_breached(90.01, 100.0, 0.10) is False
