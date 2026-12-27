"""Unit tests for web JSON export and strict 2025+ test-period locking."""

from __future__ import annotations

import json
from pathlib import Path
import shutil

import pandas as pd
import pytest

from src.config import load_config
from src.report.export_web import export_web_data


def _copy_locked_reports(src_reports: Path, dst_reports: Path) -> None:
    dst_reports.mkdir(parents=True, exist_ok=True)
    for item in src_reports.iterdir():
        if item.suffix != ".csv":
            continue
        if "test" in item.name and "post-test" not in item.name:
            # Skip official test CSVs (but keep diagnostic_ablation_no_halt_*).
            continue
        shutil.copy2(item, dst_reports / item.name)
    # Trim metrics_summary & snapshot to <= 2024-12-31 for locked simulation.
    metrics = pd.read_csv(src_reports / "metrics_summary.csv")
    metrics = metrics.loc[~metrics["label"].str.startswith("test")]
    metrics.to_csv(dst_reports / "metrics_summary.csv", index=False)

    snap = pd.read_csv(src_reports / "factors_snapshot.csv")
    snap["date"] = "2024-12-31"
    snap.to_csv(dst_reports / "factors_snapshot.csv", index=False)


def test_export_excludes_all_2025_plus_data_when_test_locked(tmp_path: Path) -> None:
    cfg = load_config()
    locked_reports = tmp_path / "reports"
    out_dir = tmp_path / "web_data"
    _copy_locked_reports(cfg.reports_dir, locked_reports)

    # Plant a stale test.json to confirm exporter removes it while locked.
    (out_dir / "periods").mkdir(parents=True, exist_ok=True)
    (out_dir / "periods" / "test.json").write_text("{}", encoding="utf-8")

    manifest = export_web_data(config=cfg, reports_dir=locked_reports, output_dir=out_dir)

    assert manifest["final_unlocked"] is False
    assert manifest["available_periods"] == ["train", "validation"]
    assert not (out_dir / "periods" / "test.json").exists()

    signals = json.loads((out_dir / "signals.json").read_text(encoding="utf-8"))
    assert signals["final_unlocked"] is False
    assert signals["date"] <= "2024-12-31"

    stock = json.loads((out_dir / "stocks" / "TCS.NS.json").read_text(encoding="utf-8"))
    assert max(b["time"] for b in stock["bars"]) <= "2024-12-31"
    assert max(f["time"] for f in stock["factors"]) <= "2024-12-31"
    assert all(t["exit_date"] <= "2024-12-31" for t in stock["trades"])


def test_export_includes_test_and_matches_official_csvs_when_unlocked(
    tmp_path: Path,
) -> None:
    cfg = load_config()
    out_dir = tmp_path / "web_data"
    manifest = export_web_data(config=cfg, reports_dir=cfg.reports_dir, output_dir=out_dir)

    assert manifest["final_unlocked"] is True
    assert manifest["available_periods"] == ["train", "validation", "test"]
    assert (out_dir / "periods" / "test.json").exists()

    metrics_json = json.loads((out_dir / "metrics.json").read_text(encoding="utf-8"))
    metrics_csv = pd.read_csv(cfg.reports_dir / "metrics_summary.csv")
    for period in ("train", "validation", "test"):
        row = metrics_csv.loc[metrics_csv["label"] == period].iloc[0]
        assert metrics_json[period]["strategy"]["total_return"] == pytest.approx(
            float(row["total_return"]), abs=1e-5
        )
        assert metrics_json[period]["strategy"]["trade_count"] == int(row["trade_count"])

    factors_json = json.loads((out_dir / "factors.json").read_text(encoding="utf-8"))
    diag_train = pd.read_csv(cfg.reports_dir / "diagnostic_ablation_no_halt_train.csv")
    assert factors_json["diagnostic_label"] == "post-test diagnostic"
    assert len(factors_json["ablation_diagnostic_no_halt"]["train"]) == len(diag_train)

    signals = json.loads((out_dir / "signals.json").read_text(encoding="utf-8"))
    assert signals["latest_run_halted"] is True

    # Ensure strict valid JSON with zero NaN/Infinity across all exported files.
    for json_path in out_dir.rglob("*.json"):
        raw = json_path.read_text(encoding="utf-8")
        json.loads(raw, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
