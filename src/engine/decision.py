"""Decision engine combining five factor scores into an explained action."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd

from src.config import AppConfig, EngineConfig, FactorsConfig, load_config
from src.data.loader import load_ticker
from src.factors.registry import FACTOR_NAMES, compute_all_factors

Action = Literal["BUY", "SELL", "HOLD", "STAY OUT"]

DISPLAY_LABELS: dict[str, str] = {
    "trend": "Trend",
    "momentum": "Momentum",
    "volume": "Volume",
    "volatility": "Volatility",
    "session": "Session",
}


@dataclass(frozen=True)
class Decision:
    date: pd.Timestamp
    ticker: str
    action: Action
    scores: dict[str, int]
    total: float
    max_score: float
    reason: str


def get_factor_weights(cfg: FactorsConfig) -> dict[str, float]:
    """Return configured weight for each of the five factors."""
    return {
        "trend": cfg.trend.weight,
        "momentum": cfg.momentum.weight,
        "volume": cfg.volume.weight,
        "volatility": cfg.volatility.weight,
        "session": cfg.session.weight,
    }


def _fmt_num(value: float) -> str:
    """Format whole numbers without trailing .0 and keep decimals otherwise."""
    return f"{int(value)}" if float(value).is_integer() else f"{value:.2f}"


def _fmt_signed(value: int) -> str:
    return f"+{value}" if value > 0 else f"{value}"


def format_reason(
    action: Action,
    ticker: str,
    total: float,
    max_score: float,
    scores: dict[str, int],
) -> str:
    """Build a plain-English explanation showing every factor score."""
    parts = [
        f"{DISPLAY_LABELS.get(name, name.title())} {_fmt_signed(int(scores[name]))}"
        for name in FACTOR_NAMES
        if name in scores
    ]
    return (
        f"{action} {ticker}: score {_fmt_num(total)}/{_fmt_num(max_score)}. "
        + ", ".join(parts)
    )


def compute_weighted_total(
    scores: dict[str, int],
    weights: dict[str, float],
) -> float:
    """Compute weighted sum over all active factors."""
    return float(sum(scores[name] * weights[name] for name in weights if name in scores))


def decide_row(
    date: pd.Timestamp,
    ticker: str,
    scores: dict[str, int],
    has_position: bool,
    weights: dict[str, float],
    engine_cfg: EngineConfig,
) -> Decision:
    """Convert one day's factor scores into BUY, SELL, HOLD, or STAY OUT."""
    clean_scores = {name: int(scores[name]) for name in FACTOR_NAMES if name in weights and name in scores}
    total = compute_weighted_total(clean_scores, weights)
    max_score = float(sum(abs(w) for w in weights.values()))

    if has_position:
        action: Action = "SELL" if total <= engine_cfg.exit_threshold else "HOLD"
    else:
        action = "BUY" if total >= engine_cfg.buy_threshold else "STAY OUT"

    reason = format_reason(action, ticker, total, max_score, clean_scores)
    return Decision(
        date=pd.Timestamp(date),
        ticker=ticker,
        action=action,
        scores=clean_scores,
        total=total,
        max_score=max_score,
        reason=reason,
    )


def query_decision(
    ticker: str,
    query_date: str | pd.Timestamp,
    config: AppConfig | None = None,
    has_position: bool = False,
    final: bool = False,
) -> Decision:
    """Query the decision and plain-English reason for any allowed date and ticker."""
    cfg = config or load_config()
    target_date = pd.Timestamp(query_date).normalize()

    if not final and target_date >= pd.Timestamp(cfg.periods.test_start):
        raise ValueError(
            f"Date {target_date.date()} is in the locked test period. "
            "Pass final=True only for the final evaluation."
        )

    df = load_ticker(ticker, config=cfg, final=final)
    if target_date not in df.index:
        raise ValueError(f"{target_date.date()} is not a trading day in {ticker} data.")

    factor_scores = compute_all_factors(df, cfg.factors)
    row_scores = {name: int(factor_scores.loc[target_date, name]) for name in FACTOR_NAMES}
    weights = get_factor_weights(cfg.factors)
    return decide_row(
        date=target_date,
        ticker=ticker,
        scores=row_scores,
        has_position=has_position,
        weights=weights,
        engine_cfg=cfg.engine,
    )
