"""Volatility regime factor: rolling percentile of ATR / close."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import VolatilityFactorConfig


def compute_atr(df: pd.DataFrame, window: int) -> pd.Series:
    """Compute simple-mean Average True Range (ATR) over `window` days."""
    prev_close = df["close"].shift(1)
    true_range = pd.concat(
        [
            df["high"] - df["low"],
            (df["high"] - prev_close).abs(),
            (df["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1, skipna=False)
    return true_range.rolling(window, min_periods=window).mean()


def compute_volatility_percentile(
    df: pd.DataFrame,
    cfg: VolatilityFactorConfig,
) -> pd.Series:
    """Rank ATR / close as a percentile within the past `rank_window` days."""
    atr = compute_atr(df, window=cfg.atr_window)
    atr_pct = atr / df["close"].replace(0.0, np.nan)
    return atr_pct.rolling(cfg.rank_window, min_periods=cfg.rank_window).rank(pct=True)


def compute_volatility(df: pd.DataFrame, cfg: VolatilityFactorConfig) -> pd.Series:
    """Score volatility regime as +1, 0, or -1.

    Why chosen: Avoiding unusually wild volatility periods keeps risk and gap
    exposure manageable for a long-only equity strategy. Scores +1 when the
    252-day percentile of ATR14/close is <= low_pct (calm regime), -1 when
    >= high_pct (elevated volatility), else 0 (including insufficient history).
    """
    pct_rank = compute_volatility_percentile(df, cfg)
    score = np.where(
        pct_rank <= cfg.low_pct,
        1,
        np.where(pct_rank >= cfg.high_pct, -1, 0),
    )
    return pd.Series(score, index=df.index, name="volatility", dtype=int)
