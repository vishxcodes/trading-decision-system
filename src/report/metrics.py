"""Performance metrics, period breakdowns, and risk-limit checks."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252
DAYS_PER_YEAR = 365.25


def compute_monthly_returns(
    equity_curve: pd.DataFrame,
    start_capital: float,
    monthly_target: float,
) -> pd.DataFrame:
    """Compute calendar-month profit, return %, and target hit/miss status."""
    eq = equity_curve.copy()
    eq["year_month"] = eq.index.to_period("M")

    rows: list[dict[str, Any]] = []
    prev_end_equity = float(start_capital)
    for ym, group in eq.groupby("year_month", sort=True):
        end_equity = float(group["equity"].iloc[-1])
        pnl = end_equity - prev_end_equity
        ret_pct = pnl / prev_end_equity if prev_end_equity > 0.0 else 0.0
        target_hit_intramonth = (
            bool(group["monthly_target_hit"].any())
            if "monthly_target_hit" in group.columns
            else ret_pct >= monthly_target
        )
        rows.append(
            {
                "month": str(ym),
                "start_equity": prev_end_equity,
                "end_equity": end_equity,
                "pnl": pnl,
                "return_pct": ret_pct,
                "hit_target_month_end": ret_pct >= monthly_target,
                "hit_target_intramonth": target_hit_intramonth,
            }
        )
        prev_end_equity = end_equity

    return pd.DataFrame(rows)


def compute_yearly_returns(
    equity_curve: pd.DataFrame,
    start_capital: float,
) -> pd.DataFrame:
    """Compute calendar-year profit and return %."""
    eq = equity_curve.copy()
    eq["year"] = eq.index.year

    rows: list[dict[str, Any]] = []
    prev_end_equity = float(start_capital)
    for year, group in eq.groupby("year", sort=True):
        end_equity = float(group["equity"].iloc[-1])
        pnl = end_equity - prev_end_equity
        ret_pct = pnl / prev_end_equity if prev_end_equity > 0.0 else 0.0
        rows.append(
            {
                "year": int(year),
                "start_equity": prev_end_equity,
                "end_equity": end_equity,
                "pnl": pnl,
                "return_pct": ret_pct,
            }
        )
        prev_end_equity = end_equity

    return pd.DataFrame(rows)


def compute_metrics(
    equity_curve: pd.DataFrame,
    trades: pd.DataFrame,
    start_capital: float,
    monthly_target: float,
    risk_per_trade: float,
    label: str,
    halted: bool = False,
    halt_date: str | None = None,
) -> dict[str, Any]:
    """Compute headline backtest metrics per ROADMAP Section 9."""
    final_equity = float(equity_curve["equity"].iloc[-1])
    total_return = final_equity / start_capital - 1.0 if start_capital > 0.0 else 0.0

    days = (equity_curve.index[-1] - equity_curve.index[0]).days
    years = days / DAYS_PER_YEAR if days > 0 else 0.0
    if years > 0.0 and final_equity > 0.0 and start_capital > 0.0:
        cagr = (final_equity / start_capital) ** (1.0 / years) - 1.0
    else:
        cagr = 0.0

    daily_returns = equity_curve["equity"].pct_change().dropna()
    if len(daily_returns) >= 2 and daily_returns.std(ddof=1) > 0.0:
        sharpe = float(
            (daily_returns.mean() / daily_returns.std(ddof=1))
            * math.sqrt(TRADING_DAYS_PER_YEAR)
        )
    else:
        sharpe = 0.0

    max_drawdown = float(equity_curve["drawdown"].min())
    avg_exposure = (
        float(equity_curve["exposure"].mean())
        if "exposure" in equity_curve.columns
        else 1.0
    )

    trade_count = len(trades)
    if trade_count > 0:
        net_pnls = trades["net_pnl"].astype(float)
        wins = net_pnls[net_pnls > 0.0]
        losses = net_pnls[net_pnls <= 0.0]
        win_rate = float(len(wins) / trade_count)
        avg_win = float(wins.mean()) if len(wins) > 0 else 0.0
        avg_loss = float(losses.mean()) if len(losses) > 0 else 0.0
        gross_wins = float(wins.sum())
        gross_losses = abs(float(losses.sum()))
        if gross_losses > 0.0:
            profit_factor = gross_wins / gross_losses
        elif gross_wins > 0.0:
            profit_factor = float("inf")
        else:
            profit_factor = 0.0
        costs_paid = float(trades["total_costs"].sum())

        worst_idx = net_pnls.idxmin()
        largest_loss = float(trades.loc[worst_idx, "net_pnl"])
        planned_risk = float(trades.loc[worst_idx, "risk_amount_planned"])
        largest_loss_vs_capital_pct = largest_loss / start_capital
        largest_loss_ratio_to_limit = (
            abs(largest_loss) / planned_risk if planned_risk > 0.0 else np.nan
        )
        largest_loss_ticker = str(trades.loc[worst_idx, "ticker"])
        largest_loss_exit_date = str(trades.loc[worst_idx, "exit_date"])
        largest_loss_exit_label = str(trades.loc[worst_idx, "exit_label"])
    else:
        win_rate = 0.0
        avg_win = 0.0
        avg_loss = 0.0
        profit_factor = 0.0
        costs_paid = 0.0
        largest_loss = 0.0
        largest_loss_vs_capital_pct = 0.0
        largest_loss_ratio_to_limit = 0.0
        largest_loss_ticker = "N/A"
        largest_loss_exit_date = "N/A"
        largest_loss_exit_label = "N/A"

    monthly = compute_monthly_returns(equity_curve, start_capital, monthly_target)
    months_total = len(monthly)
    months_hit_end = (
        int(monthly["hit_target_month_end"].sum()) if months_total > 0 else 0
    )
    months_missed_end = months_total - months_hit_end
    months_hit_intra = (
        int(monthly["hit_target_intramonth"].sum()) if months_total > 0 else 0
    )

    return {
        "label": label,
        "start_date": equity_curve.index[0].strftime("%Y-%m-%d"),
        "end_date": equity_curve.index[-1].strftime("%Y-%m-%d"),
        "start_capital": float(start_capital),
        "final_equity": final_equity,
        "total_return": total_return,
        "cagr": cagr,
        "sharpe": sharpe,
        "max_drawdown": max_drawdown,
        "trade_count": trade_count,
        "win_rate": win_rate,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "profit_factor": profit_factor,
        "avg_exposure": avg_exposure,
        "costs_paid": costs_paid,
        "largest_loss": largest_loss,
        "largest_loss_vs_capital_pct": largest_loss_vs_capital_pct,
        "largest_loss_ratio_to_limit": largest_loss_ratio_to_limit,
        "largest_loss_ticker": largest_loss_ticker,
        "largest_loss_exit_date": largest_loss_exit_date,
        "largest_loss_exit_label": largest_loss_exit_label,
        "risk_per_trade_limit": float(risk_per_trade),
        "months_total": months_total,
        "months_hit_2pct_end": months_hit_end,
        "months_missed_2pct_end": months_missed_end,
        "months_hit_2pct_intramonth": months_hit_intra,
        "halted": halted,
        "halt_date": halt_date or "",
    }
