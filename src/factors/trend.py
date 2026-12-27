"""Trend factor: align trades with the long-term moving-average direction."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import TrendFactorConfig


def compute_trend(df: pd.DataFrame, cfg: TrendFactorConfig) -> pd.Series:
    """Score long-term trend as +1, 0, or -1 using fast and slow SMAs.

    Why chosen: Trading in the direction of the long-term trend avoids fighting
    persistent bull or bear regimes. Scores +1 when close > SMA(slow) and
    SMA(fast) > SMA(slow), -1 when both are below SMA(slow), else 0 (including
    when there is not enough history).
    """
    close = df["close"]
    sma_fast = close.rolling(cfg.fast, min_periods=cfg.fast).mean()
    sma_slow = close.rolling(cfg.slow, min_periods=cfg.slow).mean()

    bullish = (close > sma_slow) & (sma_fast > sma_slow)
    bearish = (close < sma_slow) & (sma_fast < sma_slow)

    score = np.where(bullish, 1, np.where(bearish, -1, 0))
    return pd.Series(score, index=df.index, name="trend", dtype=int)
