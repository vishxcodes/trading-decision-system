"""Registry running all five factors and returning scores plus helper series."""

from __future__ import annotations

import pandas as pd

from src.config import FactorsConfig
from src.factors.momentum import compute_momentum, compute_momentum_return
from src.factors.session import compute_session
from src.factors.trend import compute_trend
from src.factors.volatility import compute_atr, compute_volatility
from src.factors.volume import compute_volume

FACTOR_NAMES: tuple[str, ...] = (
    "trend",
    "momentum",
    "volume",
    "volatility",
    "session",
)


def compute_all_factors(df: pd.DataFrame, cfg: FactorsConfig) -> pd.DataFrame:
    """Compute all five daily factor scores (-1, 0, +1) for one ticker."""
    return pd.DataFrame(
        {
            "trend": compute_trend(df, cfg.trend),
            "momentum": compute_momentum(df, cfg.momentum),
            "volume": compute_volume(df, cfg.volume),
            "volatility": compute_volatility(df, cfg.volatility),
            "session": compute_session(df, cfg.session),
        },
        index=df.index,
    )


def compute_factor_bundle(df: pd.DataFrame, cfg: FactorsConfig) -> pd.DataFrame:
    """Compute all five scores plus raw momentum_return and atr for backtesting."""
    scores = compute_all_factors(df, cfg)
    scores["momentum_return"] = compute_momentum_return(df, cfg.momentum)
    scores["atr"] = compute_atr(df, window=cfg.volatility.atr_window)
    return scores
