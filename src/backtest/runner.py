"""Event-by-event daily backtester following strict ROADMAP Section 8 rules."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

import pandas as pd

from src.config import AppConfig, EngineConfig
from src.engine.decision import decide_row, get_factor_weights
from src.factors.registry import FACTOR_NAMES, compute_factor_bundle
from src.risk.rules import (
    apply_buy_slippage,
    apply_sell_slippage,
    compute_position_size,
    drawdown_limit_breached,
    monthly_target_reached,
)

TRADE_COLUMNS = [
    "period",
    "ticker",
    "entry_date",
    "exit_date",
    "shares",
    "entry_open",
    "entry_price",
    "stop_price",
    "exit_raw_price",
    "exit_price",
    "entry_charge",
    "exit_charge",
    "entry_slippage_cost",
    "exit_slippage_cost",
    "total_costs",
    "gross_pnl",
    "net_pnl",
    "return_pct",
    "risk_amount_planned",
    "holding_days",
    "entry_reason",
    "exit_label",
    "exit_reason",
]


@dataclass
class _Position:
    ticker: str
    entry_date: pd.Timestamp
    entry_day_idx: int
    shares: int
    entry_open: float
    entry_price: float
    entry_charge: float
    stop_price: float
    risk_amount_planned: float
    entry_reason: str
    last_close: float


@dataclass(frozen=True)
class _PendingEntry:
    ticker: str
    total: float
    momentum_return: float
    atr: float
    reason: str


@dataclass(frozen=True)
class BacktestResult:
    period_name: str
    start_date: str
    end_date: str
    trades: pd.DataFrame
    equity_curve: pd.DataFrame
    halted: bool
    halt_date: str | None


def _close_trade(
    pos: _Position,
    exit_date: pd.Timestamp,
    exit_day_idx: int,
    raw_exit_price: float,
    exit_label: str,
    exit_reason: str,
    charges_per_side: float,
    slippage_per_side: float,
    period_name: str,
) -> tuple[float, dict[str, Any]]:
    """Compute exit fill, net proceeds, and trade-log record."""
    exit_price = apply_sell_slippage(raw_exit_price, slippage_per_side)
    exit_charge = exit_price * pos.shares * charges_per_side
    net_proceeds = exit_price * pos.shares - exit_charge

    entry_slippage_cost = (pos.entry_price - pos.entry_open) * pos.shares
    exit_slippage_cost = (raw_exit_price - exit_price) * pos.shares
    total_costs = (
        pos.entry_charge + exit_charge + entry_slippage_cost + exit_slippage_cost
    )

    gross_pnl = (raw_exit_price - pos.entry_open) * pos.shares
    entry_total_out = pos.entry_price * pos.shares + pos.entry_charge
    net_pnl = net_proceeds - entry_total_out
    return_pct = net_pnl / entry_total_out if entry_total_out > 0.0 else 0.0

    record: dict[str, Any] = {
        "period": period_name,
        "ticker": pos.ticker,
        "entry_date": pos.entry_date.strftime("%Y-%m-%d"),
        "exit_date": exit_date.strftime("%Y-%m-%d"),
        "shares": pos.shares,
        "entry_open": pos.entry_open,
        "entry_price": pos.entry_price,
        "stop_price": pos.stop_price,
        "exit_raw_price": raw_exit_price,
        "exit_price": exit_price,
        "entry_charge": pos.entry_charge,
        "exit_charge": exit_charge,
        "entry_slippage_cost": entry_slippage_cost,
        "exit_slippage_cost": exit_slippage_cost,
        "total_costs": total_costs,
        "gross_pnl": gross_pnl,
        "net_pnl": net_pnl,
        "return_pct": return_pct,
        "risk_amount_planned": pos.risk_amount_planned,
        "holding_days": exit_day_idx - pos.entry_day_idx,
        "entry_reason": pos.entry_reason,
        "exit_label": exit_label,
        "exit_reason": exit_reason,
    }
    return net_proceeds, record


def _entry_sort_key(entry: _PendingEntry) -> tuple[float, float, str]:
    """Rank competing BUY signals: highest total, highest momentum, then ticker."""
    mom = -math.inf if math.isnan(entry.momentum_return) else entry.momentum_return
    return (-entry.total, -mom, entry.ticker)


def _trading_calendar(
    data: dict[str, pd.DataFrame],
    start_ts: pd.Timestamp,
    end_ts: pd.Timestamp,
) -> list[pd.Timestamp]:
    dates = sorted(
        {
            ts
            for df in data.values()
            for ts in df.index
            if start_ts <= ts <= end_ts
        }
    )
    return list(dates)


def _prepare_bundles(
    data: dict[str, pd.DataFrame],
    config: AppConfig,
) -> dict[str, pd.DataFrame]:
    return {
        ticker: compute_factor_bundle(df, config.factors)
        for ticker, df in data.items()
    }


def run_backtest(
    data: dict[str, pd.DataFrame],
    period_start: str,
    period_end: str,
    config: AppConfig,
    period_name: str = "run",
    active_weights: dict[str, float] | None = None,
    buy_threshold: float | None = None,
    stop_multiple: float | None = None,
    factor_bundles: dict[str, pd.DataFrame] | None = None,
    disable_drawdown_halt: bool = False,
) -> BacktestResult:
    """Run a self-contained daily simulation for [period_start, period_end]."""
    start_ts = pd.Timestamp(period_start)
    end_ts = pd.Timestamp(period_end)
    calendar = _trading_calendar(data, start_ts, end_ts)
    if not calendar:
        raise ValueError(f"No trading dates found in [{period_start}, {period_end}].")

    weights = (
        dict(active_weights)
        if active_weights is not None
        else get_factor_weights(config.factors)
    )
    engine_cfg = EngineConfig(
        buy_threshold=(
            config.engine.buy_threshold if buy_threshold is None else float(buy_threshold)
        ),
        exit_threshold=config.engine.exit_threshold,
    )
    stop_mult = (
        config.risk.atr_stop_multiple if stop_multiple is None else float(stop_multiple)
    )
    bundles = factor_bundles if factor_bundles is not None else _prepare_bundles(data, config)

    charges = config.costs.charges_per_side
    slippage = config.costs.slippage_per_side

    cash = config.risk.capital
    prev_close_equity = cash
    peak_equity = cash
    month_start_equity = cash
    current_month: tuple[int, int] | None = None
    monthly_target_hit = False

    halted = False
    halt_date: str | None = None

    positions: dict[str, _Position] = {}
    pending_exits: dict[str, str] = {}
    pending_entries: list[_PendingEntry] = []

    trades: list[dict[str, Any]] = []
    equity_rows: list[dict[str, Any]] = []

    for day_idx, date in enumerate(calendar):
        is_last_day = day_idx == len(calendar) - 1
        month_key = (date.year, date.month)
        if current_month is None:
            current_month = month_key
            month_start_equity = prev_close_equity
            monthly_target_hit = False
        elif month_key != current_month:
            current_month = month_key
            month_start_equity = prev_close_equity
            monthly_target_hit = False

        exited_today: set[str] = set()

        # --- 1. At the open: drawdown-halt, signal exits, then gap stops ---
        if halted:
            for ticker in list(positions.keys()):
                df = data[ticker]
                if date not in df.index:
                    continue
                bar_open = float(df.loc[date, "open"])
                if pd.isna(bar_open) or bar_open <= 0.0:
                    continue
                pos = positions.pop(ticker)
                proceeds, rec = _close_trade(
                    pos=pos,
                    exit_date=date,
                    exit_day_idx=day_idx,
                    raw_exit_price=bar_open,
                    exit_label="DRAWDOWN_HALT",
                    exit_reason=f"Drawdown halt triggered on {halt_date}",
                    charges_per_side=charges,
                    slippage_per_side=slippage,
                    period_name=period_name,
                )
                cash += proceeds
                trades.append(rec)
                exited_today.add(ticker)
        else:
            # 1a. Signal exits queued at previous close
            for ticker, reason in list(pending_exits.items()):
                if ticker not in positions:
                    continue
                df = data[ticker]
                if date not in df.index:
                    continue
                bar_open = float(df.loc[date, "open"])
                if pd.isna(bar_open) or bar_open <= 0.0:
                    continue
                pos = positions.pop(ticker)
                proceeds, rec = _close_trade(
                    pos=pos,
                    exit_date=date,
                    exit_day_idx=day_idx,
                    raw_exit_price=bar_open,
                    exit_label="SIGNAL",
                    exit_reason=reason,
                    charges_per_side=charges,
                    slippage_per_side=slippage,
                    period_name=period_name,
                )
                cash += proceeds
                trades.append(rec)
                exited_today.add(ticker)

            # 1b. Gap stops (open <= stop -> exit at open)
            for ticker in list(positions.keys()):
                df = data[ticker]
                if date not in df.index:
                    continue
                bar_open = float(df.loc[date, "open"])
                if pd.isna(bar_open) or bar_open <= 0.0:
                    continue
                pos = positions[ticker]
                if bar_open <= pos.stop_price:
                    positions.pop(ticker)
                    proceeds, rec = _close_trade(
                        pos=pos,
                        exit_date=date,
                        exit_day_idx=day_idx,
                        raw_exit_price=bar_open,
                        exit_label="GAP_STOP",
                        exit_reason=(
                            f"Open {bar_open:.2f} gapped below stop {pos.stop_price:.2f}"
                        ),
                        charges_per_side=charges,
                        slippage_per_side=slippage,
                        period_name=period_name,
                    )
                    cash += proceeds
                    trades.append(rec)
                    exited_today.add(ticker)

        # --- 2. At the open: new entries from previous close BUY signals ---
        if not halted and not monthly_target_hit and pending_entries:
            ranked = sorted(pending_entries, key=_entry_sort_key)
            for cand in ranked:
                if len(positions) >= config.risk.max_positions:
                    break
                if cand.ticker in positions or cand.ticker in exited_today:
                    continue
                df = data[cand.ticker]
                if date not in df.index:
                    continue
                bar_open = float(df.loc[date, "open"])
                if pd.isna(bar_open) or bar_open <= 0.0:
                    continue

                buy_price = apply_buy_slippage(bar_open, slippage)
                shares, stop_price, _ = compute_position_size(
                    equity=prev_close_equity,
                    available_cash=cash,
                    buy_price=buy_price,
                    atr=cand.atr,
                    risk_cfg=config.risk,
                    costs_cfg=config.costs,
                    atr_stop_multiple=stop_mult,
                )
                if shares < 1:
                    continue

                entry_charge = buy_price * shares * charges
                total_cost = buy_price * shares + entry_charge
                cash -= total_cost
                # Guard against tiny floating-point negative zero.
                if cash < 0.0 and cash > -1e-9:
                    cash = 0.0

                positions[cand.ticker] = _Position(
                    ticker=cand.ticker,
                    entry_date=date,
                    entry_day_idx=day_idx,
                    shares=shares,
                    entry_open=bar_open,
                    entry_price=buy_price,
                    entry_charge=entry_charge,
                    stop_price=stop_price,
                    risk_amount_planned=config.risk.risk_per_trade * prev_close_equity,
                    entry_reason=cand.reason,
                    last_close=bar_open,
                )

        # --- 3. During the day: intraday stops (includes entry day) ---
        intraday_exit_cash = 0.0
        for ticker in list(positions.keys()):
            df = data[ticker]
            if date not in df.index:
                continue
            bar_low = float(df.loc[date, "low"])
            if pd.isna(bar_low):
                continue
            pos = positions[ticker]
            if bar_low <= pos.stop_price:
                positions.pop(ticker)
                proceeds, rec = _close_trade(
                    pos=pos,
                    exit_date=date,
                    exit_day_idx=day_idx,
                    raw_exit_price=pos.stop_price,
                    exit_label="STOP",
                    exit_reason=(
                        f"Low {bar_low:.2f} touched stop {pos.stop_price:.2f}"
                    ),
                    charges_per_side=charges,
                    slippage_per_side=slippage,
                    period_name=period_name,
                )
                intraday_exit_cash += proceeds
                trades.append(rec)
                exited_today.add(ticker)

        # Credit settled intraday stop proceeds after open entries are finished.
        cash += intraday_exit_cash

        # --- 4. At the close: update marks, handle period end, target & drawdown ---
        for ticker, pos in positions.items():
            df = data[ticker]
            if date in df.index:
                bar_close = float(df.loc[date, "close"])
                if not pd.isna(bar_close) and bar_close > 0.0:
                    pos.last_close = bar_close

        if is_last_day and positions:
            for ticker in list(positions.keys()):
                pos = positions.pop(ticker)
                proceeds, rec = _close_trade(
                    pos=pos,
                    exit_date=date,
                    exit_day_idx=day_idx,
                    raw_exit_price=pos.last_close,
                    exit_label="PERIOD_END",
                    exit_reason=f"Closed at end of {period_name} period",
                    charges_per_side=charges,
                    slippage_per_side=slippage,
                    period_name=period_name,
                )
                cash += proceeds
                trades.append(rec)

        invested = sum(pos.shares * pos.last_close for pos in positions.values())
        equity = cash + invested
        peak_equity = max(peak_equity, equity)
        drawdown = equity / peak_equity - 1.0 if peak_equity > 0.0 else 0.0
        month_return = (
            equity / month_start_equity - 1.0 if month_start_equity > 0.0 else 0.0
        )

        if not monthly_target_hit and monthly_target_reached(
            equity=equity,
            month_start_equity=month_start_equity,
            monthly_target=config.risk.monthly_target,
        ):
            monthly_target_hit = True

        if (
            not disable_drawdown_halt
            and not halted
            and drawdown_limit_breached(
                equity=equity,
                peak_equity=peak_equity,
                max_drawdown=config.risk.max_drawdown,
            )
        ):
            halted = True
            halt_date = date.strftime("%Y-%m-%d")

        exposure = invested / equity if equity > 0.0 else 0.0
        equity_rows.append(
            {
                "date": date,
                "cash": cash,
                "invested": invested,
                "equity": equity,
                "peak_equity": peak_equity,
                "drawdown": drawdown,
                "month_return": month_return,
                "monthly_target_hit": monthly_target_hit,
                "halted": halted,
                "open_positions": len(positions),
                "exposure": exposure,
            }
        )

        prev_close_equity = equity

        # --- 5. Compute signals at close for the next trading day ---
        pending_exits = {}
        pending_entries = []
        if not halted and not is_last_day:
            for ticker in config.tickers:
                df = data[ticker]
                if date not in df.index:
                    continue
                bundle = bundles[ticker]
                row = bundle.loc[date]
                scores = {name: int(row[name]) for name in FACTOR_NAMES}
                decision = decide_row(
                    date=date,
                    ticker=ticker,
                    scores=scores,
                    has_position=(ticker in positions),
                    weights=weights,
                    engine_cfg=engine_cfg,
                )
                if decision.action == "SELL":
                    pending_exits[ticker] = decision.reason
                elif decision.action == "BUY":
                    pending_entries.append(
                        _PendingEntry(
                            ticker=ticker,
                            total=decision.total,
                            momentum_return=float(row["momentum_return"]),
                            atr=float(row["atr"]),
                            reason=decision.reason,
                        )
                    )

    trades_df = pd.DataFrame(trades, columns=TRADE_COLUMNS)
    equity_df = pd.DataFrame(equity_rows).set_index("date")
    return BacktestResult(
        period_name=period_name,
        start_date=period_start,
        end_date=period_end,
        trades=trades_df,
        equity_curve=equity_df,
        halted=halted,
        halt_date=halt_date,
    )
