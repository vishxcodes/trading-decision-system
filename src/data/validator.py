"""Data quality checks without silently dropping or modifying any rows."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.config import AppConfig, load_config
from src.data.loader import load_all_tickers

DAILY_MOVE_ALERT_PCT = 20.0


@dataclass(frozen=True)
class DataQualityReport:
    ticker: str
    rows: int
    start_date: str
    end_date: str
    duplicate_dates: int
    missing_values: int
    zero_volume_days: int
    high_lt_low_days: int
    missing_vs_peers: int
    large_move_days: int
    large_move_dates: tuple[str, ...]
    missing_peer_dates: tuple[str, ...]


def validate_ticker(
    ticker: str,
    df: pd.DataFrame,
    all_dates: pd.DatetimeIndex,
    large_move_pct: float = DAILY_MOVE_ALERT_PCT,
) -> DataQualityReport:
    """Inspect one ticker's OHLCV DataFrame without altering it."""
    duplicate_dates = int(df.index.duplicated().sum())
    missing_values = int(df.isna().sum().sum())
    zero_volume_days = int((df["volume"] == 0).sum())
    high_lt_low_days = int((df["high"] < df["low"]).sum())

    peer_diff = all_dates.difference(df.index.unique())
    missing_vs_peers = len(peer_diff)
    missing_peer_dates = tuple(ts.strftime("%Y-%m-%d") for ts in peer_diff)

    daily_pct_move = df["close"].pct_change(fill_method=None).abs() * 100.0
    large_move_mask = daily_pct_move > large_move_pct
    large_move_days = int(large_move_mask.sum())
    large_move_dates = tuple(
        ts.strftime("%Y-%m-%d") for ts in df.index[large_move_mask]
    )

    if len(df) > 0:
        start_date = df.index.min().strftime("%Y-%m-%d")
        end_date = df.index.max().strftime("%Y-%m-%d")
    else:
        start_date = "N/A"
        end_date = "N/A"

    return DataQualityReport(
        ticker=ticker,
        rows=len(df),
        start_date=start_date,
        end_date=end_date,
        duplicate_dates=duplicate_dates,
        missing_values=missing_values,
        zero_volume_days=zero_volume_days,
        high_lt_low_days=high_lt_low_days,
        missing_vs_peers=missing_vs_peers,
        large_move_days=large_move_days,
        large_move_dates=large_move_dates,
        missing_peer_dates=missing_peer_dates,
    )


def validate_all(
    data: dict[str, pd.DataFrame],
    large_move_pct: float = DAILY_MOVE_ALERT_PCT,
) -> list[DataQualityReport]:
    """Validate all loaded tickers, including missing days compared with peers."""
    all_dates = pd.DatetimeIndex(
        sorted({ts for df in data.values() for ts in df.index.unique()})
    )
    return [
        validate_ticker(
            ticker,
            df,
            all_dates=all_dates,
            large_move_pct=large_move_pct,
        )
        for ticker, df in data.items()
    ]


def quality_reports_to_frame(reports: list[DataQualityReport]) -> pd.DataFrame:
    """Convert quality report objects into a readable pandas table."""
    rows = [
        {
            "ticker": r.ticker,
            "rows": r.rows,
            "start": r.start_date,
            "end": r.end_date,
            "dup_dates": r.duplicate_dates,
            "missing": r.missing_values,
            "zero_vol": r.zero_volume_days,
            "high<low": r.high_lt_low_days,
            "miss_vs_peers": r.missing_vs_peers,
            "move>20%": r.large_move_days,
        }
        for r in reports
    ]
    return pd.DataFrame(rows)


def print_quality_table(reports: list[DataQualityReport], final: bool) -> None:
    """Print the data quality table and any flagged dates."""
    scope = (
        "ALL DATA (incl. test period)"
        if final
        else "LOCKED VIEW (2025+ test period excluded)"
    )
    print(f"\nData Quality Table — {scope}")
    print("=" * 102)
    table = quality_reports_to_frame(reports)
    print(table.to_string(index=False))
    print("=" * 102)

    flagged_moves = [r for r in reports if r.large_move_days > 0]
    if flagged_moves:
        print(f"\nDates with |daily close move| > {DAILY_MOVE_ALERT_PCT:.0f}%:")
        for r in flagged_moves:
            print(f"  {r.ticker}: {', '.join(r.large_move_dates)}")

    flagged_peers = [r for r in reports if r.missing_vs_peers > 0]
    if flagged_peers:
        print("\nDates missing compared with other tickers:")
        for r in flagged_peers:
            print(f"  {r.ticker}: {', '.join(r.missing_peer_dates)}")

    print("Note: No rows were silently dropped or modified.\n")


def main() -> None:
    cfg: AppConfig = load_config()
    data = load_all_tickers(config=cfg, final=False)
    reports = validate_all(data)
    print_quality_table(reports, final=False)


if __name__ == "__main__":
    main()
