"""Volume confirmation factor: signed volume balance over a rolling window."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import VolumeFactorConfig


def compute_volume_ratio(df: pd.DataFrame, cfg: VolumeFactorConfig) -> pd.Series:
    """Compute sum(sign(close change) * volume) / sum(volume) over window days."""
    close_change = df["close"].diff()
    signed_volume = np.sign(close_change) * df["volume"]

    signed_sum = signed_volume.rolling(cfg.window, min_periods=cfg.window).sum()
    total_volume = df["volume"].rolling(cfg.window, min_periods=cfg.window).sum()

    return signed_sum / total_volume.replace(0.0, np.nan)


def compute_volume(df: pd.DataFrame, cfg: VolumeFactorConfig) -> pd.Series:
    """Score volume confirmation as +1, 0, or -1.

    Why chosen: Price moves backed by heavier volume on up-days than down-days
    reflect stronger conviction than thin-volume rallies. Scores +1 above
    +threshold, -1 below -threshold, else 0 (including insufficient history or
    zero total volume).
    """
    ratio = compute_volume_ratio(df, cfg)
    score = np.where(ratio > cfg.threshold, 1, np.where(ratio < -cfg.threshold, -1, 0))
    return pd.Series(score, index=df.index, name="volume", dtype=int)
