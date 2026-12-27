"""Equal-weight buy-and-hold benchmark with realistic whole-share fills and costs."""

from __future__ import annotations

from dataclasses import dataclass
import math

import pandas as pd

from src.config import AppConfig
from src.risk.rules import apply_buy_slippage, apply_sell_slippage


@dataclass(frozen=True)
class BenchmarkResult:
    period_name: str
    start_date: str
    end_date: str
    equity_curve: pd.DataFrame
    total_costs: float
    shares_by_ticker: dict[str, int]


def run_benchmark(
    data: dict[str, pd.DataFrame],
    period_start: str,
    period_end: str,
    config: AppConfig,
    period_name: str = "benchmark",
) -> BenchmarkResult:
    """Buy equal rupee amounts of all tickers at first open, sell at last close."""
    start_ts = pd.Timestamp(period_start)
    end_ts = pd.Timestamp(period_end)
    calendar = sorted(
        {
            ts
            for df in data.values()
            for ts in df.index
            if start_ts <= ts <= end_ts
        }
    )
    if not calendar:
        raise ValueError(f"No benchmark trading dates in [{period_start}, {period_end}].")

    charges = config.costs.charges_per_side
    slippage = config.costs.slippage_per_side
    allocation = config.risk.capital / len(config.tickers)

    cash = float(config.risk.capital)
    shares_by_ticker: dict[str, int] = {}
    last_close: dict[str, float] = {}
    total_costs = 0.0
    bought: set[str] = set()

    peak_equity = cash
    rows: list[dict[str, float | pd.Timestamp]] = []

    for day_idx, date in enumerate(calendar):
        is_last_day = day_idx == len(calendar) - 1

        # Enter each ticker on its first available open in the period.
        for ticker in config.tickers:
            if ticker in bought:
                continue
            df = data[ticker]
            if date not in df.index:
                continue
            bar_open = float(df.loc[date, "open"])
            if pd.isna(bar_open) or bar_open <= 0.0:
                continue

            buy_price = apply_buy_slippage(bar_open, slippage)
            cost_per_share = buy_price * (1.0 + charges)
            budget = min(allocation, cash)
            shares = math.floor(budget / cost_per_share)
            if shares > 0:
                entry_charge = buy_price * shares * charges
                entry_slip_cost = (buy_price - bar_open) * shares
                cash -= buy_price * shares + entry_charge
                total_costs += entry_charge + entry_slip_cost
                shares_by_ticker[ticker] = shares
                last_close[ticker] = bar_open
            else:
                shares_by_ticker[ticker] = 0
            bought.add(ticker)

        # Mark open positions to close (carry last_close if bar missing).
        for ticker, shares in shares_by_ticker.items():
            if shares <= 0:
                continue
            df = data[ticker]
            if date in df.index:
                bar_close = float(df.loc[date, "close"])
                if not pd.isna(bar_close) and bar_close > 0.0:
                    last_close[ticker] = bar_close

        if is_last_day:
            for ticker, shares in list(shares_by_ticker.items()):
                if shares <= 0:
                    continue
                raw_exit = last_close[ticker]
                exit_price = apply_sell_slippage(raw_exit, slippage)
                exit_charge = exit_price * shares * charges
                exit_slip_cost = (raw_exit - exit_price) * shares
                cash += exit_price * shares - exit_charge
                total_costs += exit_charge + exit_slip_cost
                shares_by_ticker[ticker] = 0

        invested = sum(
            shares * last_close.get(ticker, 0.0)
            for ticker, shares in shares_by_ticker.items()
            if shares > 0
        )
        equity = cash + invested
        peak_equity = max(peak_equity, equity)
        drawdown = equity / peak_equity - 1.0 if peak_equity > 0.0 else 0.0
        exposure = invested / equity if equity > 0.0 else 0.0

        rows.append(
            {
                "date": date,
                "cash": cash,
                "invested": invested,
                "equity": equity,
                "peak_equity": peak_equity,
                "drawdown": drawdown,
                "exposure": exposure,
            }
        )

    equity_df = pd.DataFrame(rows).set_index("date")
    return BenchmarkResult(
        period_name=period_name,
        start_date=period_start,
        end_date=period_end,
        equity_curve=equity_df,
        total_costs=total_costs,
        shares_by_ticker=shares_by_ticker,
    )
