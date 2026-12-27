"""Smoke tests verifying the read-only Streamlit dashboard and test lock."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from app import LOCK_CUTOFF_STR, available_periods, final_run_exists


def test_dashboard_locks_test_period_before_final_run() -> None:
    if not final_run_exists():
        assert "test" not in available_periods()
        assert LOCK_CUTOFF_STR == "2024-12-31"


def test_dashboard_renders_all_four_pages_without_exceptions() -> None:
    for page_name in ("Today", "Backtest", "Trades", "Factors"):
        at = AppTest.from_file("app.py", default_timeout=20)
        at.run()
        assert not at.exception, f"Initial load failed: {at.exception}"
        at.sidebar.radio[0].set_value(page_name).run()
        assert not at.exception, f"Page '{page_name}' failed: {at.exception}"
