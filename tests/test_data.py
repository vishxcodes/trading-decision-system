"""Unit tests for config loading, split-locked CSV loading, and data validation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import load_config
from src.data.downloader import _exclusive_end_date, _normalize_yfinance_frame
from src.data.loader import load_ticker
from src.data.validator import validate_all


def _write_sample_csv(tmp_path: Path, ticker: str, df: pd.DataFrame) -> Path:
    path = tmp_path / f"{ticker}.csv"
    df.to_csv(path, index=True, index_label="date")
    return path


def test_config_matches_roadmap_schema() -> None:
    cfg = load_config()
    assert len(cfg.tickers) == 10
    assert cfg.tickers[0] == "RELIANCE.NS"
    assert cfg.data.start_date == "2016-01-01"
    assert cfg.data.end_date == "2026-12-24"
    assert cfg.periods.train == ("2018-01-01", "2022-12-31")
    assert cfg.periods.validation == ("2023-01-01", "2024-12-31")
    assert cfg.periods.test == ("2025-01-01", "2026-12-24")
    assert cfg.risk.capital == 1_000_000
    assert cfg.engine.buy_threshold == 3
    assert cfg.engine.exit_threshold == 0
    assert cfg.evaluation.ablation_threshold_fraction == 0.6
    assert cfg.evaluation.sensitivity_buy_thresholds == (2, 3, 4)
    assert cfg.evaluation.sensitivity_stop_multipliers == (1.5, 2.0, 2.5)


def test_exclusive_end_date_adds_one_day() -> None:
    assert _exclusive_end_date("2026-12-24") == "2026-12-25"
    assert _exclusive_end_date("2024-12-31") == "2025-01-01"


def test_loader_excludes_test_period_by_default(tmp_path: Path) -> None:
    cfg = load_config()
    dates = pd.to_datetime(
        ["2024-12-30", "2024-12-31", "2025-01-01", "2025-01-02"]
    )
    sample = pd.DataFrame(
        {
            "open": [100.0, 101.0, 102.0, 103.0],
            "high": [102.0, 103.0, 104.0, 105.0],
            "low": [99.0, 100.0, 101.0, 102.0],
            "close": [101.0, 102.0, 103.0, 104.0],
            "volume": [1000, 1100, 1200, 1300],
        },
        index=dates,
    )
    _write_sample_csv(tmp_path, "FAKE.NS", sample)

    locked = load_ticker("FAKE.NS", config=cfg, final=False, data_dir=tmp_path)
    assert locked.index.max() < pd.Timestamp(cfg.periods.test_start)
    assert len(locked) == 2

    unlocked = load_ticker("FAKE.NS", config=cfg, final=True, data_dir=tmp_path)
    assert unlocked.index.max() == pd.Timestamp("2025-01-02")
    assert len(unlocked) == 4


def test_validator_catches_all_anomalies_including_missing_peer_days() -> None:
    dates_a = pd.to_datetime(
        ["2024-01-01", "2024-01-02", "2024-01-02", "2024-01-03", "2024-01-04"]
    )
    df_a = pd.DataFrame(
        {
            "open": [100.0, 100.0, 100.0, np.nan, 130.0],
            "high": [105.0, 95.0, 105.0, 105.0, 135.0],   # row 1: high < low
            "low": [99.0, 100.0, 99.0, 99.0, 125.0],
            "close": [100.0, 100.0, 100.0, 100.0, 125.0],  # row 4: +25% move
            "volume": [1000, 0, 1000, 500, 1200],          # row 1: zero volume
        },
        index=dates_a,
    )

    dates_b = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-04"])
    df_b = pd.DataFrame(
        {
            "open": [50.0, 50.0, 50.0],
            "high": [51.0, 51.0, 51.0],
            "low": [49.0, 49.0, 49.0],
            "close": [50.0, 50.0, 50.0],
            "volume": [500, 500, 500],
        },
        index=dates_b,
    )

    reports = {r.ticker: r for r in validate_all({"A.NS": df_a, "B.NS": df_b})}
    ra = reports["A.NS"]
    rb = reports["B.NS"]

    assert ra.rows == 5
    assert ra.duplicate_dates == 1
    assert ra.missing_values == 1
    assert ra.zero_volume_days == 1
    assert ra.high_lt_low_days == 1
    assert ra.missing_vs_peers == 0
    assert ra.large_move_days == 1
    assert ra.large_move_dates == ("2024-01-04",)

    assert rb.missing_vs_peers == 1
    assert rb.missing_peer_dates == ("2024-01-03",)


def test_normalize_yfinance_flattens_multiindex() -> None:
    dates = pd.to_datetime(["2024-01-01", "2024-01-02"])
    cols = pd.MultiIndex.from_product(
        [["Open", "High", "Low", "Close", "Volume"], ["TCS.NS"]]
    )
    raw = pd.DataFrame(np.ones((2, 5)), index=dates, columns=cols)
    norm = _normalize_yfinance_frame(raw)

    assert list(norm.columns) == ["open", "high", "low", "close", "volume"]
    assert norm.index.name == "date"
    assert len(norm) == 2
