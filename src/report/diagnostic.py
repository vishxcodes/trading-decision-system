"""Post-test diagnostic: factor ablation with drawdown halt disabled.

Runs on train and validation ONLY (never touches the 2025+ test period).
Saves outputs separately so official backtest results remain untouched.
"""

from __future__ import annotations

from pathlib import Path

from src.config import AppConfig, load_config
from src.data.loader import load_all_tickers
from src.factors.registry import compute_factor_bundle
from src.report.analysis import run_ablation

DIAGNOSTIC_LABEL = "post-test diagnostic"


def run_no_halt_ablation_diagnostic(
    config: AppConfig | None = None,
) -> dict[str, Path]:
    """Run train and validation ablation with drawdown halt disabled."""
    cfg = config or load_config()
    # Strictly lock out test period (final=False).
    data = load_all_tickers(config=cfg, final=False)
    bundles = {
        ticker: compute_factor_bundle(df, cfg.factors)
        for ticker, df in data.items()
    }

    out_dir = cfg.reports_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: dict[str, Path] = {}

    for period_name in ("train", "validation"):
        start_date, end_date = getattr(cfg.periods, period_name)
        df = run_ablation(
            data=data,
            period_start=start_date,
            period_end=end_date,
            config=cfg,
            period_name=f"{period_name}_diag_no_halt",
            factor_bundles=bundles,
            disable_drawdown_halt=True,
        )
        df.insert(0, "diagnostic", DIAGNOSTIC_LABEL)
        out_path = out_dir / f"diagnostic_ablation_no_halt_{period_name}.csv"
        df.to_csv(out_path, index=False)
        saved[period_name] = out_path
        print(f"Saved {DIAGNOSTIC_LABEL} ({period_name}) -> {out_path.name}")

    return saved


def main() -> None:
    run_no_halt_ablation_diagnostic()


if __name__ == "__main__":
    main()
