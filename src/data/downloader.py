"""Download and cache split/dividend-adjusted daily OHLCV CSVs via yfinance."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf

from src.config import AppConfig, load_config

OHLCV_COLUMNS = ["open", "high", "low", "close", "volume"]


def _exclusive_end_date(inclusive_end: str) -> str:
    """Return one calendar day after end_date because yfinance treats end as exclusive."""
    return (date.fromisoformat(inclusive_end) + timedelta(days=1)).isoformat()


def _normalize_yfinance_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Flatten MultiIndex columns (if present) and standardize schema."""
    if isinstance(df.columns, pd.MultiIndex):
        df = df.copy()
        df.columns = df.columns.get_level_values(0)

    out = df.rename(columns={col: str(col).strip().lower() for col in df.columns})
    missing = [col for col in OHLCV_COLUMNS if col not in out.columns]
    if missing:
        raise ValueError(f"Downloaded data missing columns: {missing}")

    out = out[OHLCV_COLUMNS].copy()
    index = pd.to_datetime(out.index)
    if getattr(index, "tz", None) is not None:
        index = index.tz_localize(None)
    out.index = index.normalize()
    out.index.name = "date"
    return out


def download_ticker(
    ticker: str,
    start_date: str,
    end_date: str,
    output_dir: Path,
    auto_adjust: bool = True,
) -> Path:
    """Download one ticker's daily OHLCV and save it as data/<ticker>.csv."""
    yf_end = _exclusive_end_date(end_date)
    raw = yf.download(
        ticker,
        start=start_date,
        end=yf_end,
        interval="1d",
        auto_adjust=auto_adjust,
        progress=False,
        threads=False,
    )
    if raw is None or raw.empty:
        raise RuntimeError(f"yfinance returned no data for {ticker}")

    df = _normalize_yfinance_frame(raw)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / f"{ticker}.csv"
    df.to_csv(csv_path, index=True)
    return csv_path


def download_all(config: AppConfig | None = None) -> list[Path]:
    """Download and cache daily OHLCV CSVs for every ticker in config.yaml."""
    cfg = config or load_config()
    saved_paths: list[Path] = []
    for ticker in cfg.tickers:
        path = download_ticker(
            ticker=ticker,
            start_date=cfg.data.start_date,
            end_date=cfg.data.end_date,
            output_dir=cfg.data_dir,
            auto_adjust=cfg.data.auto_adjust,
        )
        saved_paths.append(path)
        print(f"Saved {ticker} -> {path.name}")
    return saved_paths


def main() -> None:
    download_all()


if __name__ == "__main__":
    main()
