"""Unit tests for the 5-factor decision engine."""

from __future__ import annotations

import pandas as pd
import pytest

from src.config import EngineConfig, load_config
from src.engine.decision import decide_row, get_factor_weights, query_decision


def _equal_weights() -> dict[str, float]:
    return {
        "trend": 1.0,
        "momentum": 1.0,
        "volume": 1.0,
        "volatility": 1.0,
        "session": 1.0,
    }


def test_buy_and_stay_out_when_no_position() -> None:
    cfg = EngineConfig(buy_threshold=3.0, exit_threshold=0.0)
    weights = _equal_weights()
    date = pd.Timestamp("2024-06-03")

    scores_buy = {
        "trend": 1,
        "momentum": 1,
        "volume": 0,
        "volatility": 0,
        "session": 1,
    }
    d_buy = decide_row(date, "TCS.NS", scores_buy, False, weights, cfg)
    assert d_buy.action == "BUY"
    assert d_buy.total == 3.0
    assert d_buy.max_score == 5.0
    assert d_buy.reason == (
        "BUY TCS.NS: score 3/5. Trend +1, Momentum +1, Volume 0, "
        "Volatility 0, Session +1"
    )

    scores_out = {
        "trend": 1,
        "momentum": 1,
        "volume": 0,
        "volatility": 0,
        "session": 0,
    }
    d_out = decide_row(date, "TCS.NS", scores_out, False, weights, cfg)
    assert d_out.action == "STAY OUT"
    assert d_out.total == 2.0


def test_sell_and_hold_when_position_held() -> None:
    cfg = EngineConfig(buy_threshold=3.0, exit_threshold=0.0)
    weights = _equal_weights()
    date = pd.Timestamp("2024-06-04")

    scores_sell = {
        "trend": 1,
        "momentum": 0,
        "volume": -1,
        "volatility": 0,
        "session": 0,
    }
    d_sell = decide_row(date, "INFY.NS", scores_sell, True, weights, cfg)
    assert d_sell.action == "SELL"
    assert d_sell.total == 0.0
    assert d_sell.reason.startswith("SELL INFY.NS: score 0/5.")

    scores_hold = {
        "trend": 1,
        "momentum": 1,
        "volume": -1,
        "volatility": 0,
        "session": 0,
    }
    d_hold = decide_row(date, "INFY.NS", scores_hold, True, weights, cfg)
    assert d_hold.action == "HOLD"
    assert d_hold.total == 1.0


def test_custom_weights_and_ablation_subset() -> None:
    cfg = EngineConfig(buy_threshold=3.0, exit_threshold=0.0)
    weights = {
        "trend": 2.0,
        "momentum": 1.0,
        "volume": 0.5,
        "volatility": 0.5,
    }
    scores = {
        "trend": 1,
        "momentum": 1,
        "volume": 0,
        "volatility": 0,
        "session": -1,  # excluded because not in weights
    }
    d = decide_row(pd.Timestamp("2024-01-02"), "LT.NS", scores, False, weights, cfg)
    assert d.action == "BUY"
    assert d.total == 3.0
    assert d.max_score == 4.0


def test_query_decision_respects_test_lock_and_returns_reason() -> None:
    cfg = load_config()
    weights = get_factor_weights(cfg.factors)
    assert sum(weights.values()) == 5.0

    with pytest.raises(ValueError, match="locked test period"):
        query_decision("TCS.NS", "2025-01-02", config=cfg, final=False)

    d = query_decision("TCS.NS", "2024-12-31", config=cfg, has_position=False, final=False)
    assert d.ticker == "TCS.NS"
    assert d.action in {"BUY", "STAY OUT"}
    assert set(d.scores.keys()) == {"trend", "momentum", "volume", "volatility", "session"}
    assert f"{d.action} TCS.NS:" in d.reason
