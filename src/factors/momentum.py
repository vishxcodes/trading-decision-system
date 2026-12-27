"""Momentum factor: skip-month medium-term return."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import MomentumFactorConfig


def compute_momentum_return(df: pd.DataFrame, cfg: MomentumFactorConfig) -> pd.Series:
    """Return close[t - skip] / close[t - lookback] - 1 using past closes only."""
    close = df["close"]
    return close.shift(cfg.skip) / close.shift(cfg.lookback) - 1.0


def compute_momentum(df: pd.DataFrame, cfg: MomentumFactorConfig) -> pd.Series:
    """Score medium-term momentum as +1, 0, or -1, skipping the most recent month.

    Why chosen: Recent medium-term winners tend to keep outperforming, while
    skipping the last 21 trading days avoids short-term reversal noise. Scores
    +1 above +threshold, -1 below -threshold, else 0 (including insufficient
    history).
    """
    ret = compute_momentum_return(df, cfg)
    score = np.where(ret > cfg.threshold, 1, np.where(ret < -cfg.threshold, -1, 0))
    return pd.Series(score, index=df.index, name="momentum", dtype=int)
