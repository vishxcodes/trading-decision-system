"""Unit tests for all five factors plus strict no-look-ahead verification."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import (
    MomentumFactorConfig,
    SessionFactorConfig,
    TrendFactorConfig,
    VolatilityFactorConfig,
    VolumeFactorConfig,
    load_config,
)
from src.data.loader import load_ticker
from src.factors.momentum import compute_momentum
from src.factors.registry import FACTOR_NAMES, compute_all_factors
from src.factors.session import compute_session
from src.factors.trend import compute_trend
from src.factors.volatility import compute_atr, compute_volatility
from src.factors.volume import compute_volume


def _make_ohlcv(
    opens: list[float],
    highs: list[float],
    lows: list[float],
    closes: list[float],
    volumes: list[float],
) -> pd.DataFrame:
    dates = pd.date_range("2020-01-01", periods=len(closes), freq="B")
    return pd.DataFrame(
        {
            "open": opens,
            "high": highs,
            "low": lows,
            "close": closes,
            "volume": volumes,
        },
        index=dates,
    )


def test_trend_factor_on_hand_made_data() -> None:
    cfg = TrendFactorConfig(fast=2, slow=4, weight=1.0)
    closes = [10.0, 10.0, 10.0, 10.0, 20.0, 30.0, 5.0, 4.0]
    df = _make_ohlcv(closes, closes, closes, closes, [100.0] * len(closes))

    scores = compute_trend(df, cfg)
    # First 3 rows lack 4-day SMA -> must be 0.
    assert (scores.iloc[:3] == 0).all()
    # Row 3: SMA4=10, close=10 -> 0.
    assert scores.iloc[3] == 0
    # Row 4: SMA4=12.5, SMA2=15, close=20 -> +1.
    assert scores.iloc[4] == 1
    # Row 5: SMA4=17.5, SMA2=25, close=30 -> +1.
    assert scores.iloc[5] == 1
    # Row 7: SMA4=14.75, SMA2=4.5, close=4 -> -1.
    assert scores.iloc[7] == -1


def test_momentum_factor_skips_recent_window() -> None:
    cfg = MomentumFactorConfig(lookback=4, skip=1, threshold=0.05, weight=1.0)
    # Row 4: close[t-1]/close[t-4] - 1 = 110/100 - 1 = +0.10 -> +1 (ignores close[4]=1.0!)
    # Row 5: close[4]/close[1] - 1 = 1/100 - 1 = -0.99 -> -1
    # Row 6: close[5]/close[2] - 1 = 102/100 - 1 = +0.02 -> 0
    closes = [100.0, 100.0, 100.0, 110.0, 1.0, 102.0, 100.0]
    df = _make_ohlcv(closes, closes, closes, closes, [100.0] * len(closes))

    scores = compute_momentum(df, cfg)
    assert (scores.iloc[:4] == 0).all()
    assert scores.iloc[4] == 1
    assert scores.iloc[5] == -1
    assert scores.iloc[6] == 0


def test_volume_factor_on_hand_made_data() -> None:
    cfg = VolumeFactorConfig(window=3, threshold=0.1, weight=1.0)
    # Price changes: [NaN, +1, +1, -1, 0, -1, -1]
    closes = [10.0, 11.0, 12.0, 11.0, 11.0, 10.0, 9.0]
    volumes = [100.0, 100.0, 100.0, 50.0, 100.0, 100.0, 100.0]
    df = _make_ohlcv(closes, closes, closes, closes, volumes)

    scores = compute_volume(df, cfg)
    # Rows 0..2 lack 3 valid price changes -> 0.
    assert (scores.iloc[:3] == 0).all()
    # Row 3: (+100 +100 -50) / 250 = +0.60 -> +1.
    assert scores.iloc[3] == 1
    # Row 4: (+100 -50 +0) / 250 = +0.20 -> +1.
    assert scores.iloc[4] == 1
    # Row 5: (-50 +0 -100) / 250 = -0.60 -> -1.
    assert scores.iloc[5] == -1
    # Row 6: (0 -100 -100) / 300 = -0.667 -> -1.
    assert scores.iloc[6] == -1


def test_volume_factor_handles_zero_total_volume() -> None:
    cfg = VolumeFactorConfig(window=2, threshold=0.1, weight=1.0)
    closes = [10.0, 11.0, 12.0]
    volumes = [0.0, 0.0, 0.0]
    df = _make_ohlcv(closes, closes, closes, closes, volumes)

    scores = compute_volume(df, cfg)
    assert (scores == 0).all()


def test_volatility_factor_and_atr_simple_mean() -> None:
    cfg = VolatilityFactorConfig(
        atr_window=2,
        rank_window=5,
        low_pct=0.40,
        high_pct=0.80,
        weight=1.0,
    )
    # Build deterministic true ranges with constant close = 100.
    # Day 0 has no prev_close -> TR[0] is NaN.
    # TR values from day 1 onward: 2, 2, 4, 6, 8, 10, 1, 20
    spreads = [0.0, 2.0, 2.0, 4.0, 6.0, 8.0, 10.0, 1.0, 20.0]
    closes = [100.0] * len(spreads)
    highs = [100.0 + s for s in spreads]
    lows = [100.0] * len(spreads)
    df = _make_ohlcv(closes, highs, lows, closes, [100.0] * len(spreads))

    atr = compute_atr(df, window=2)
    assert np.isnan(atr.iloc[0])
    assert np.isnan(atr.iloc[1])
    assert atr.iloc[2] == 2.0   # (2 + 2) / 2
    assert atr.iloc[3] == 3.0   # (2 + 4) / 2
    assert atr.iloc[4] == 5.0   # (4 + 6) / 2
    assert atr.iloc[5] == 7.0   # (6 + 8) / 2
    assert atr.iloc[6] == 9.0   # (8 + 10) / 2
    assert atr.iloc[7] == 5.5   # (10 + 1) / 2
    assert atr.iloc[8] == 10.5  # (1 + 20) / 2

    scores = compute_volatility(df, cfg)
    # Need 2 days for ATR + 4 more days for 5-day rank -> first valid at index 6.
    assert (scores.iloc[:6] == 0).all()
    # Index 6: window [2, 3, 5, 7, 9], current 9 -> rank 1.0 >= 0.80 -> -1.
    assert scores.iloc[6] == -1
    # Index 7: window [3, 5, 7, 9, 5.5], current 5.5 -> rank 0.6 -> 0.
    assert scores.iloc[7] == 0
    # Index 8: window [5, 7, 9, 5.5, 10.5], current 10.5 -> rank 1.0 >= 0.80 -> -1.
    assert scores.iloc[8] == -1


def test_volatility_factor_scores_plus_one_in_calm_regime() -> None:
    cfg = VolatilityFactorConfig(
        atr_window=1,
        rank_window=5,
        low_pct=0.40,
        high_pct=0.80,
        weight=1.0,
    )
    spreads = [0.0, 10.0, 9.0, 8.0, 7.0, 1.0]
    closes = [100.0] * len(spreads)
    highs = [100.0 + s for s in spreads]
    lows = [100.0] * len(spreads)
    df = _make_ohlcv(closes, highs, lows, closes, [100.0] * len(spreads))

    scores = compute_volatility(df, cfg)
    # Index 5: window [10, 9, 8, 7, 1], current 1 -> rank 0.2 <= 0.40 -> +1.
    assert scores.iloc[5] == 1


def test_session_factor_on_hand_made_data() -> None:
    cfg = SessionFactorConfig(window=2, weight=1.0)
    # Day 0: close=100 (seed)
    # Day 1: open=100 (overnight 0), close=110 (intraday > 0)
    # Day 2: open=110 (overnight 0), close=121 (intraday > 0) -> sum intraday > 0 > overnight -> +1
    # Day 3: open=140 (big +overnight), close=141 (tiny +intraday) -> intraday < overnight -> 0
    # Day 4: open=141 (overnight 0), close=100 (big -intraday) -> intraday < 0 < overnight -> -1
    opens = [100.0, 100.0, 110.0, 140.0, 141.0]
    closes = [100.0, 110.0, 121.0, 141.0, 100.0]
    df = _make_ohlcv(opens, closes, opens, closes, [100.0] * len(closes))

    scores = compute_session(df, cfg)
    assert (scores.iloc[:2] == 0).all()
    assert scores.iloc[2] == 1
    assert scores.iloc[3] == 0
    assert scores.iloc[4] == -1


def test_no_lookahead_when_future_data_is_removed() -> None:
    cfg = load_config()
    full_df = load_ticker("TCS.NS", config=cfg, final=False)
    cutoff_date = pd.Timestamp("2022-06-30")

    full_scores = compute_all_factors(full_df, cfg.factors)
    truncated_df = full_df.loc[full_df.index <= cutoff_date].copy()
    truncated_scores = compute_all_factors(truncated_df, cfg.factors)

    assert tuple(full_scores.columns) == FACTOR_NAMES
    pd.testing.assert_frame_equal(
        full_scores.loc[full_scores.index <= cutoff_date],
        truncated_scores,
    )


def test_factor_scores_are_always_minus_one_zero_or_plus_one() -> None:
    cfg = load_config()
    df = load_ticker("RELIANCE.NS", config=cfg, final=False)
    scores = compute_all_factors(df, cfg.factors)

    assert set(scores.to_numpy().ravel()).issubset({-1, 0, 1})
    assert not scores.isna().any().any()
