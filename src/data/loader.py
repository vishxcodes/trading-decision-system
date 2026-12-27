"""CSV loader that strictly enforces the locked test-period boundary."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import AppConfig, load_config

REQUIRED_COLUMNS = ("open", "high", "low", "close", "volume")


def load_ticker(
    ticker: str,
    config: AppConfig | None = None,
    final: bool = False,
    data_dir: Path | None = None,
) -> pd.DataFrame:
    """Load cached OHLCV for one ticker.

    Excludes all rows from ``periods.test[0]`` (2025-01-01) onwards unless ``final=True``.
    Does not silently drop duplicate, missing, or anomalous rows.
    """
    cfg = config or load_config()
    base_dir = data_dir or cfg.data_dir
    csv_path = base_dir / f"{ticker}.csv"
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Cached data not found for {ticker}: {csv_path}. "
            "Run `python -m src.data.downloader` first."
        )

    df = pd.read_csv(csv_path, parse_dates=["date"])
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"{csv_path.name} is missing required columns: {missing}")

    df = df.set_index("date").sort_index(kind="stable")
    df.index = pd.to_datetime(df.index).normalize()
    df.index.name = "date"
    df = df[list(REQUIRED_COLUMNS)].copy()

    if not final:
        test_start = pd.Timestamp(cfg.periods.test_start)
        df = df.loc[df.index < test_start].copy()

    return df


def load_all_tickers(
    config: AppConfig | None = None,
    final: bool = False,
    data_dir: Path | None = None,
) -> dict[str, pd.DataFrame]:
    """Load cached OHLCV for every ticker in config.yaml."""
    cfg = config or load_config()
    return {
        ticker: load_ticker(ticker, config=cfg, final=final, data_dir=data_dir)
        for ticker in cfg.tickers
    }
