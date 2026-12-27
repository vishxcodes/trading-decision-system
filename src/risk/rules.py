"""Risk management rules: slippage, stops, position sizing, targets, and limits."""

from __future__ import annotations

import math

from src.config import CostsConfig, RiskConfig


def apply_buy_slippage(open_price: float, slippage_per_side: float) -> float:
    """Return effective buy fill price after adverse slippage."""
    return open_price * (1.0 + slippage_per_side)


def apply_sell_slippage(raw_price: float, slippage_per_side: float) -> float:
    """Return effective sell fill price after adverse slippage."""
    return raw_price * (1.0 - slippage_per_side)


def compute_stop_price(
    buy_price: float,
    atr: float,
    atr_stop_multiple: float,
) -> float:
    """Return fixed initial stop loss price below the buy fill price."""
    return buy_price - atr_stop_multiple * atr


def compute_risk_per_share(
    buy_price: float,
    stop_price: float,
    charges_per_side: float,
    slippage_per_side: float,
) -> float:
    """Compute worst-case non-gap loss per share at the stop, including costs.

    Includes:
    - Price distance: buy_price - stop_price
    - Buy charge per share: buy_price * charges_per_side
    - Estimated sell slippage at stop: stop_price * slippage_per_side
    - Estimated sell charge at stop: stop_price * (1 - slippage) * charges_per_side
    """
    buy_charge = buy_price * charges_per_side
    stop_fill = apply_sell_slippage(stop_price, slippage_per_side)
    sell_slippage = stop_price - stop_fill
    sell_charge = stop_fill * charges_per_side
    return (buy_price - stop_price) + buy_charge + sell_slippage + sell_charge


def compute_position_size(
    equity: float,
    available_cash: float,
    buy_price: float,
    atr: float,
    risk_cfg: RiskConfig,
    costs_cfg: CostsConfig,
    atr_stop_multiple: float | None = None,
) -> tuple[int, float, float]:
    """Return (shares, stop_price, risk_per_share) respecting all position caps."""
    if (
        equity <= 0.0
        or available_cash <= 0.0
        or buy_price <= 0.0
        or math.isnan(atr)
        or atr <= 0.0
    ):
        return 0, 0.0, 0.0

    stop_mult = (
        risk_cfg.atr_stop_multiple if atr_stop_multiple is None else atr_stop_multiple
    )
    stop_price = compute_stop_price(buy_price, atr, stop_mult)
    if stop_price <= 0.0 or buy_price <= stop_price:
        return 0, 0.0, 0.0

    risk_per_share = compute_risk_per_share(
        buy_price=buy_price,
        stop_price=stop_price,
        charges_per_side=costs_cfg.charges_per_side,
        slippage_per_side=costs_cfg.slippage_per_side,
    )
    if risk_per_share <= 0.0:
        return 0, 0.0, 0.0

    cost_per_share = buy_price * (1.0 + costs_cfg.charges_per_side)
    risk_budget = risk_cfg.risk_per_trade * equity
    cap_budget = risk_cfg.max_position_pct * equity

    shares_by_risk = math.floor(risk_budget / risk_per_share)
    shares_by_cap = math.floor(cap_budget / cost_per_share)
    shares_by_cash = math.floor(available_cash / cost_per_share)

    shares = max(0, min(shares_by_risk, shares_by_cap, shares_by_cash))
    return shares, stop_price, risk_per_share


def monthly_target_reached(
    equity: float,
    month_start_equity: float,
    monthly_target: float,
) -> bool:
    """Return True if equity is up by at least monthly_target vs month start."""
    if month_start_equity <= 0.0:
        return False
    return (equity / month_start_equity - 1.0) >= monthly_target


def drawdown_limit_breached(
    equity: float,
    peak_equity: float,
    max_drawdown: float,
) -> bool:
    """Return True if equity has fallen by at least max_drawdown from peak."""
    if peak_equity <= 0.0:
        return False
    return (peak_equity - equity) / peak_equity >= max_drawdown
