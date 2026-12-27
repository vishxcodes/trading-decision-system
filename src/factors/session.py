"""Session tug-of-war factor (own construction): intraday vs overnight returns."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import SessionFactorConfig


def compute_session_sums(
    df: pd.DataFrame,
    cfg: SessionFactorConfig,
) -> tuple[pd.Series, pd.Series]:
    """Return rolling sums of intraday and overnight log returns."""
    open_price = df["open"].where(df["open"] > 0.0, np.nan)
    close_price = df["close"].where(df["close"] > 0.0, np.nan)
    prev_close = close_price.shift(1)

    intraday_log = np.log(close_price / open_price)
    overnight_log = np.log(open_price / prev_close)

    intraday_sum = intraday_log.rolling(cfg.window, min_periods=cfg.window).sum()
    overnight_sum = overnight_log.rolling(cfg.window, min_periods=cfg.window).sum()
    return intraday_sum, overnight_sum


def compute_session(df: pd.DataFrame, cfg: SessionFactorConfig) -> pd.Series:
    """Score intraday vs overnight return dominance as +1, 0, or -1.

    Why chosen: This factor separates market-hours buying/selling from opening
    gaps. Scores +1 when 20-day intraday log return is positive and exceeds the
    20-day overnight log return, -1 when it is negative and below the overnight
    sum, else 0 (including insufficient history).

    Origin note: This is our own construction, prompted by published research on
    overnight and intraday returns. It is a hypothesis to test, not a new
    discovery or a proven edge.
    """
    intraday_sum, overnight_sum = compute_session_sums(df, cfg)
    bullish = (intraday_sum > 0.0) & (intraday_sum > overnight_sum)
    bearish = (intraday_sum < 0.0) & (intraday_sum < overnight_sum)

    score = np.where(bullish, 1, np.where(bearish, -1, 0))
    return pd.Series(score, index=df.index, name="session", dtype=int)
