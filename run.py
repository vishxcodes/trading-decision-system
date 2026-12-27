"""CLI entry point: runs evaluation on train/validation (test locked unless --final)."""

from __future__ import annotations

import argparse

from src.config import load_config
from src.data.loader import load_all_tickers
from src.report.writer import generate_reports


def main() -> None:
    parser = argparse.ArgumentParser(description="5-Factor Trading Decision System")
    parser.add_argument(
        "--final",
        action="store_true",
        help="Unlock and evaluate the 2025+ test period (use ONLY once after freezing).",
    )
    args = parser.parse_args()

    cfg = load_config()
    data = load_all_tickers(config=cfg, final=args.final)
    summary_path = generate_reports(data=data, config=cfg, final=args.final)

    scope = "FINAL (train + validation + test)" if args.final else "train + validation (test locked)"
    print(f"Completed evaluation [{scope}].")
    print(f"Reports written to: {cfg.reports_dir}")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
