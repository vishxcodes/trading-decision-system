"""Read-only Streamlit dashboard displaying saved outputs from `python run.py`.

Contains zero trading, factor, or backtest logic of its own.
Does not show any data after 2024-12-31 unless `reports/equity_test.csv` exists.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.config import load_config

CFG = load_config()
REPORTS_DIR: Path = CFG.reports_dir
LOCK_CUTOFF_STR = CFG.periods.validation[1]  # "2024-12-31"


def final_run_exists(reports_dir: Path = REPORTS_DIR) -> bool:
    """Return True only when the frozen final test output exists on disk."""
    return (reports_dir / "equity_test.csv").exists()


def available_periods(reports_dir: Path = REPORTS_DIR) -> list[str]:
    periods: list[str] = []
    for name in ("train", "validation"):
        if (reports_dir / f"equity_{name}.csv").exists():
            periods.append(name)
    if final_run_exists(reports_dir):
        periods.append("test")
    return periods


@st.cache_data(show_spinner=False)
def _read_csv(path_str: str, parse_dates: list[str] | None = None) -> pd.DataFrame:
    return pd.read_csv(path_str, parse_dates=parse_dates)


def _fmt_pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def _fmt_inr(value: float) -> str:
    return f"Rs {value:,.2f}"


def _enforce_date_lock(df: pd.DataFrame, date_col: str, unlocked: bool) -> pd.DataFrame:
    if unlocked or date_col not in df.columns:
        return df
    return df.loc[pd.to_datetime(df[date_col]) <= pd.Timestamp(LOCK_CUTOFF_STR)].copy()


def _render_today_page(unlocked: bool) -> None:
    st.subheader("Today — Latest Allowed Signals (Historical Simulation)")
    snap_path = REPORTS_DIR / "factors_snapshot.csv"
    if not snap_path.exists():
        st.warning("No snapshot found. Run `python3 run.py` first.")
        return

    snap = _enforce_date_lock(_read_csv(str(snap_path)), "date", unlocked)
    if snap.empty:
        st.info("No rows available before the test-period lock.")
        return

    snap_date = str(snap["date"].iloc[0])
    lock_note = "Final dataset (test unlocked)" if unlocked else f"Test locked (max {LOCK_CUTOFF_STR})"
    st.caption(f"Signal date: **{snap_date}** | {lock_note} | Historical Simulation")

    metrics_path = REPORTS_DIR / "metrics_summary.csv"
    if metrics_path.exists():
        metrics_df = _read_csv(str(metrics_path))
        latest_run = "test" if unlocked else "validation"
        latest_rows = metrics_df.loc[metrics_df["label"] == latest_run]
        if not latest_rows.empty and bool(latest_rows.iloc[0]["halted"]):
            halt_date = str(latest_rows.iloc[0]["halt_date"])
            st.warning(
                f"**{latest_run.title()} run is halted** (drawdown limit triggered on "
                f"**{halt_date}**). These signals are shown for inspection only — "
                "**signals would not be traded**."
            )

    buy_count = int((snap["action"] == "BUY").sum())
    stay_count = int((snap["action"] == "STAY OUT").sum())
    c1, c2, c3 = st.columns(3)
    c1.metric("Universe", f"{len(snap)} stocks")
    c2.metric("BUY Signals", buy_count)
    c3.metric("STAY OUT", stay_count)

    display_cols = [
        "ticker",
        "close",
        "trend",
        "momentum",
        "volume",
        "volatility",
        "session",
        "total",
        "action",
        "reason",
    ]
    st.dataframe(
        snap[display_cols].sort_values(["total", "ticker"], ascending=[False, True]),
        use_container_width=True,
        hide_index=True,
    )

    selected_ticker = st.selectbox("Inspect stock reason", snap["ticker"].tolist())
    row = snap.loc[snap["ticker"] == selected_ticker].iloc[0]
    st.info(f"**{row['date']} — {row['reason']}** (close: {_fmt_inr(float(row['close']))})")


def _render_backtest_page(periods: list[str], unlocked: bool) -> None:
    st.subheader("Backtest Performance vs Equal-Weight Benchmark")
    if not periods:
        st.warning("No backtest results found. Run `python3 run.py` first.")
        return

    period = st.selectbox("Select period", periods, format_func=str.title)
    eq_path = REPORTS_DIR / f"equity_{period}.csv"
    bench_path = REPORTS_DIR / f"benchmark_equity_{period}.csv"
    monthly_path = REPORTS_DIR / f"monthly_{period}.csv"
    yearly_path = REPORTS_DIR / f"yearly_{period}.csv"
    metrics_path = REPORTS_DIR / "metrics_summary.csv"

    eq = _enforce_date_lock(_read_csv(str(eq_path), ["date"]), "date", unlocked)
    bench = _enforce_date_lock(_read_csv(str(bench_path), ["date"]), "date", unlocked)
    monthly = _read_csv(str(monthly_path))
    yearly = _read_csv(str(yearly_path))
    metrics_df = _read_csv(str(metrics_path))

    strat_m = metrics_df.loc[metrics_df["label"] == period].iloc[0]
    bench_m = metrics_df.loc[metrics_df["label"] == f"{period}_benchmark"].iloc[0]
    period_label = f"{period.title()} ({strat_m['start_date']} to {strat_m['end_date']})"

    st.caption(f"**Period:** {period_label} | **Historical Simulation**")

    if bool(strat_m["halted"]):
        st.error(
            f"Drawdown halt triggered on **{strat_m['halt_date']}** "
            f"(>= {CFG.risk.max_drawdown * 100:.0f}% from peak). "
            "All positions liquidated at next open and halted for the rest of this period."
        )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Total Return",
        _fmt_pct(float(strat_m["total_return"])),
        delta=f"vs Bench {_fmt_pct(float(bench_m['total_return']))}",
        delta_color="off",
    )
    c2.metric("CAGR", _fmt_pct(float(strat_m["cagr"])))
    c3.metric("Sharpe (0% rf)", f"{float(strat_m['sharpe']):.2f}")
    c4.metric("Max Drawdown", _fmt_pct(float(strat_m["max_drawdown"])))

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Win Rate", _fmt_pct(float(strat_m["win_rate"])))
    pf_val = float(strat_m["profit_factor"])
    c6.metric("Profit Factor", "inf" if pf_val == float("inf") else f"{pf_val:.2f}")
    c7.metric("Costs Paid", _fmt_inr(float(strat_m["costs_paid"])))
    c8.metric(
        "Months Hit +2%",
        f"{int(strat_m['months_hit_2pct_end'])}/{int(strat_m['months_total'])}",
    )

    # Equity curve vs benchmark
    fig_eq = go.Figure()
    fig_eq.add_trace(
        go.Scatter(
            x=eq["date"],
            y=eq["equity"],
            mode="lines",
            name="5-Factor Strategy",
            line={"width": 2},
        )
    )
    fig_eq.add_trace(
        go.Scatter(
            x=bench["date"],
            y=bench["equity"],
            mode="lines",
            name="Equal-Weight Buy & Hold (with costs)",
            line={"width": 2, "dash": "dash"},
        )
    )
    if bool(strat_m["halted"]) and str(strat_m["halt_date"]):
        fig_eq.add_vline(x=str(strat_m["halt_date"]), line_dash="dot", line_color="red")
    fig_eq.update_layout(
        title=f"Equity Curve vs Benchmark — {period_label} | Historical Simulation",
        xaxis_title="Date",
        yaxis_title="Portfolio Value (Rs)",
        template="plotly_white",
        hovermode="x unified",
    )
    st.plotly_chart(fig_eq, use_container_width=True)

    # Drawdown chart
    fig_dd = go.Figure()
    fig_dd.add_trace(
        go.Scatter(
            x=eq["date"],
            y=eq["drawdown"] * 100.0,
            mode="lines",
            name="Strategy Drawdown (%)",
            fill="tozeroy",
        )
    )
    fig_dd.add_trace(
        go.Scatter(
            x=bench["date"],
            y=bench["drawdown"] * 100.0,
            mode="lines",
            name="Benchmark Drawdown (%)",
            line={"dash": "dash"},
        )
    )
    fig_dd.add_hline(y=-CFG.risk.max_drawdown * 100.0, line_dash="dot", line_color="red")
    fig_dd.update_layout(
        title=f"Drawdown — {period_label} | Historical Simulation",
        xaxis_title="Date",
        yaxis_title="Drawdown (%)",
        template="plotly_white",
        hovermode="x unified",
    )
    st.plotly_chart(fig_dd, use_container_width=True)

    # Monthly returns bar chart
    colors = ["#2ca02c" if float(r) >= 0 else "#d62728" for r in monthly["return_pct"]]
    fig_m = go.Figure(
        data=[
            go.Bar(
                x=monthly["month"],
                y=monthly["return_pct"] * 100.0,
                marker_color=colors,
                name="Monthly Return (%)",
            )
        ]
    )
    fig_m.add_hline(y=CFG.risk.monthly_target * 100.0, line_dash="dot", line_color="blue")
    fig_m.update_layout(
        title=f"Monthly Returns — {period_label} | Historical Simulation",
        xaxis_title="Month",
        yaxis_title="Return (%)",
        template="plotly_white",
    )
    st.plotly_chart(fig_m, use_container_width=True)

    st.markdown(f"#### Yearly Returns — {period_label} (Historical Simulation)")
    y_disp = yearly.copy()
    y_disp["return_pct"] = y_disp["return_pct"].map(_fmt_pct)
    y_disp["start_equity"] = y_disp["start_equity"].map(_fmt_inr)
    y_disp["end_equity"] = y_disp["end_equity"].map(_fmt_inr)
    y_disp["pnl"] = y_disp["pnl"].map(_fmt_inr)
    st.dataframe(y_disp, use_container_width=True, hide_index=True)

    st.info(
        f"Largest single-trade loss: **{_fmt_inr(float(strat_m['largest_loss']))}** "
        f"({strat_m['largest_loss_ticker']}, {strat_m['largest_loss_exit_date']}, "
        f"{strat_m['largest_loss_exit_label']}) — "
        f"{float(strat_m['largest_loss_ratio_to_limit']):.2f}× the 1% planned trade risk."
    )


def _render_trades_page(periods: list[str], unlocked: bool) -> None:
    st.subheader("Trades — Filterable Log (Historical Simulation)")
    if not periods:
        st.warning("No trade logs found. Run `python3 run.py` first.")
        return

    frames = []
    for p in periods:
        tpath = REPORTS_DIR / f"trades_{p}.csv"
        if tpath.exists():
            df = _read_csv(str(tpath))
            frames.append(_enforce_date_lock(df, "exit_date", unlocked))
    if not frames:
        st.info("No trades available.")
        return

    trades = pd.concat(frames, ignore_index=True)

    f1, f2, f3, f4 = st.columns(4)
    sel_periods = f1.multiselect("Period", periods, default=periods)
    tickers = sorted(trades["ticker"].unique().tolist())
    sel_tickers = f2.multiselect("Ticker", tickers, default=tickers)
    labels = sorted(trades["exit_label"].unique().tolist())
    sel_labels = f3.multiselect("Exit Label", labels, default=labels)
    outcome = f4.selectbox("Outcome", ["All", "Winners (Net > 0)", "Losers (Net <= 0)"])

    filtered = trades[
        trades["period"].isin(sel_periods)
        & trades["ticker"].isin(sel_tickers)
        & trades["exit_label"].isin(sel_labels)
    ].copy()
    if outcome == "Winners (Net > 0)":
        filtered = filtered[filtered["net_pnl"] > 0]
    elif outcome == "Losers (Net <= 0)":
        filtered = filtered[filtered["net_pnl"] <= 0]

    s1, s2, s3 = st.columns(3)
    s1.metric("Filtered Trades", len(filtered))
    s2.metric("Net P&L", _fmt_inr(float(filtered["net_pnl"].sum())))
    s3.metric("Total Costs", _fmt_inr(float(filtered["total_costs"].sum())))

    display_cols = [
        "period",
        "ticker",
        "entry_date",
        "exit_date",
        "shares",
        "entry_price",
        "stop_price",
        "exit_price",
        "total_costs",
        "net_pnl",
        "return_pct",
        "holding_days",
        "exit_label",
        "entry_reason",
        "exit_reason",
    ]
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)


def _render_factors_page() -> None:
    st.subheader("Factors — Ablation & Sensitivity (Train & Validation Only)")
    st.caption(
        "Test period (2025+) is excluded from ablation and sensitivity to prevent tuning. "
        "| Historical Simulation"
    )

    for period in ("train", "validation"):
        ab_path = REPORTS_DIR / f"ablation_{period}.csv"
        sens_path = REPORTS_DIR / f"sensitivity_{period}.csv"
        if not ab_path.exists() or not sens_path.exists():
            continue

        start_d, end_d = getattr(CFG.periods, period)
        label = f"{period.title()} ({start_d} to {end_d})"
        st.markdown(f"### {label}")

        ab_df = _read_csv(str(ab_path))
        fig_ab = go.Figure(
            data=[
                go.Bar(
                    x=ab_df["variant"],
                    y=ab_df["total_return"] * 100.0,
                    text=[f"{v * 100:.2f}%" for v in ab_df["total_return"]],
                    textposition="outside",
                )
            ]
        )
        fig_ab.update_layout(
            title=f"Leave-One-Out Ablation Return — {label} | Historical Simulation",
            xaxis_title="Variant (buy threshold = ceil(0.6 × active factors))",
            yaxis_title="Total Return (%)",
            template="plotly_white",
        )
        st.plotly_chart(fig_ab, use_container_width=True)
        st.dataframe(ab_df, use_container_width=True, hide_index=True)

        sens_df = _read_csv(str(sens_path))
        pivot = sens_df.pivot(
            index="buy_threshold",
            columns="stop_atr_multiple",
            values="total_return",
        ) * 100.0
        fig_sens = go.Figure(
            data=[
                go.Heatmap(
                    z=pivot.to_numpy(),
                    x=[f"{c:.1f} ATR" for c in pivot.columns],
                    y=[f"Buy >= {r}" for r in pivot.index],
                    text=[[f"{val:.2f}%" for val in row] for row in pivot.to_numpy()],
                    texttemplate="%{text}",
                    colorscale="RdYlGn",
                )
            ]
        )
        fig_sens.update_layout(
            title=f"Sensitivity: Total Return (%) — {label} | Historical Simulation",
            xaxis_title="Stop Multiple (ATR)",
            yaxis_title="Buy Threshold",
            template="plotly_white",
        )
        st.plotly_chart(fig_sens, use_container_width=True)
        st.dataframe(sens_df, use_container_width=True, hide_index=True)


def main() -> None:
    st.set_page_config(
        page_title="5-Factor Trading Decision System",
        layout="wide",
    )
    unlocked = final_run_exists()
    periods = available_periods()

    st.title("5-Factor Trading Decision System")
    st.caption(
        "NSE India Cash Equities · Long-Only · Daily Bars · **Historical Simulation Only** "
        "(no real money, no live trading)"
    )

    page = st.sidebar.radio("Navigate", ["Today", "Backtest", "Trades", "Factors"])
    if unlocked:
        st.sidebar.success("Final test results unlocked (`equity_test.csv` found).")
    else:
        st.sidebar.info(f"Test period locked (nothing after {LOCK_CUTOFF_STR} shown).")

    if page == "Today":
        _render_today_page(unlocked)
    elif page == "Backtest":
        _render_backtest_page(periods, unlocked)
    elif page == "Trades":
        _render_trades_page(periods, unlocked)
    elif page == "Factors":
        _render_factors_page()


if __name__ == "__main__":
    main()
