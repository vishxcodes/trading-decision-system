"""Generate evaluation CSVs, labeled Plotly charts, and markdown summaries."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go

from src.backtest.runner import BacktestResult, run_backtest
from src.config import AppConfig
from src.engine.decision import decide_row, get_factor_weights
from src.factors.registry import FACTOR_NAMES, compute_factor_bundle
from src.report.analysis import run_ablation, run_sensitivity
from src.report.benchmark import BenchmarkResult, run_benchmark
from src.report.metrics import (
    compute_metrics,
    compute_monthly_returns,
    compute_yearly_returns,
)


def _fmt_pct(val: float) -> str:
    return f"{val * 100:.2f}%"


def _fmt_inr(val: float) -> str:
    return f"Rs {val:,.2f}"


def _chart_equity_vs_benchmark(
    result: BacktestResult,
    benchmark: BenchmarkResult,
) -> go.Figure:
    period_label = f"{result.period_name.title()} ({result.start_date} to {result.end_date})"
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=result.equity_curve.index,
            y=result.equity_curve["equity"],
            mode="lines",
            name="5-Factor Strategy",
            line={"width": 2},
        )
    )
    fig.add_trace(
        go.Scatter(
            x=benchmark.equity_curve.index,
            y=benchmark.equity_curve["equity"],
            mode="lines",
            name="Equal-Weight Buy & Hold (with costs)",
            line={"width": 2, "dash": "dash"},
        )
    )
    if result.halted and result.halt_date:
        fig.add_vline(
            x=result.halt_date,
            line_dash="dot",
            line_color="red",
        )
    fig.update_layout(
        title=f"Equity Curve vs Benchmark — {period_label} | Historical Simulation",
        xaxis_title="Date",
        yaxis_title="Portfolio Value (Rs)",
        template="plotly_white",
        hovermode="x unified",
    )
    return fig


def _chart_drawdown(result: BacktestResult, benchmark: BenchmarkResult) -> go.Figure:
    period_label = f"{result.period_name.title()} ({result.start_date} to {result.end_date})"
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=result.equity_curve.index,
            y=result.equity_curve["drawdown"] * 100.0,
            mode="lines",
            name="Strategy Drawdown (%)",
            fill="tozeroy",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=benchmark.equity_curve.index,
            y=benchmark.equity_curve["drawdown"] * 100.0,
            mode="lines",
            name="Benchmark Drawdown (%)",
            line={"dash": "dash"},
        )
    )
    fig.add_hline(y=-10.0, line_dash="dot", line_color="red")
    fig.update_layout(
        title=f"Drawdown — {period_label} | Historical Simulation",
        xaxis_title="Date",
        yaxis_title="Drawdown (%)",
        template="plotly_white",
        hovermode="x unified",
    )
    return fig


def _chart_monthly_returns(
    monthly: pd.DataFrame,
    period_name: str,
    start_date: str,
    end_date: str,
    monthly_target: float,
) -> go.Figure:
    colors = ["#2ca02c" if r >= 0 else "#d62728" for r in monthly["return_pct"]]
    fig = go.Figure(
        data=[
            go.Bar(
                x=monthly["month"],
                y=monthly["return_pct"] * 100.0,
                marker_color=colors,
                name="Monthly Return (%)",
            )
        ]
    )
    fig.add_hline(y=monthly_target * 100.0, line_dash="dot", line_color="blue")
    fig.update_layout(
        title=(
            f"Monthly Returns — {period_name.title()} ({start_date} to {end_date}) "
            "| Historical Simulation"
        ),
        xaxis_title="Month",
        yaxis_title="Return (%)",
        template="plotly_white",
    )
    return fig


def _build_latest_snapshot(
    data: dict[str, pd.DataFrame],
    bundles: dict[str, pd.DataFrame],
    config: AppConfig,
) -> pd.DataFrame:
    """Create latest-allowed-date decision snapshot for the dashboard Today page."""
    weights = get_factor_weights(config.factors)
    rows: list[dict[str, Any]] = []
    for ticker in config.tickers:
        df = data[ticker]
        latest_date = df.index.max()
        row = bundles[ticker].loc[latest_date]
        scores = {name: int(row[name]) for name in FACTOR_NAMES}
        decision = decide_row(
            date=latest_date,
            ticker=ticker,
            scores=scores,
            has_position=False,
            weights=weights,
            engine_cfg=config.engine,
        )
        rows.append(
            {
                "date": latest_date.strftime("%Y-%m-%d"),
                "ticker": ticker,
                "close": float(df.loc[latest_date, "close"]),
                **{name: int(scores[name]) for name in FACTOR_NAMES},
                "total": decision.total,
                "max_score": decision.max_score,
                "action": decision.action,
                "reason": decision.reason,
            }
        )
    return pd.DataFrame(rows)


def _format_ablation_commentary(ablation_df: pd.DataFrame) -> list[str]:
    """Summarize honestly which factors helped or hurt vs ALL_5."""
    lines: list[str] = []
    base = ablation_df.iloc[0]
    for _, row in ablation_df.iloc[1:].iterrows():
        factor = str(row["variant"]).replace("WITHOUT_", "")
        delta = float(row["return_delta_vs_all5"])
        if delta < -1e-6:
            verdict = f"helped (+{_fmt_pct(-delta)} return when included)"
        elif delta > 1e-6:
            verdict = f"hurt ({_fmt_pct(-delta)} return when included)"
        else:
            verdict = "no material return change"
        lines.append(
            f"- **{factor}**: removing it gave {_fmt_pct(float(row['total_return']))} "
            f"(vs {_fmt_pct(float(base['total_return']))} with all 5; Sharpe "
            f"{float(row['sharpe']):.2f} vs {float(base['sharpe']):.2f}) → {verdict}."
        )
    return lines


def _write_markdown_summary(
    path: Path,
    metrics_rows: list[dict[str, Any]],
    yearly_by_period: dict[str, pd.DataFrame],
    ablation_by_period: dict[str, pd.DataFrame],
    sensitivity_by_period: dict[str, pd.DataFrame],
    config: AppConfig,
    final: bool,
) -> None:
    scope = (
        "FINAL RUN (train, validation, and locked test)"
        if final
        else "DEV RUN (train and validation only — 2025+ test period locked)"
    )
    lines = [
        "# Evaluation Summary — Historical Simulation",
        "",
        f"**Scope:** {scope}",
        "",
        "## Headline Metrics vs Equal-Weight Benchmark",
        "",
        "| Run | Period | Total Return | CAGR | Sharpe | Max DD | Trades | Win Rate | Profit Factor | Avg Exposure | Costs Paid | Months Hit +2% | Halted |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for m in metrics_rows:
        pf = "inf" if m["profit_factor"] == float("inf") else f"{m['profit_factor']:.2f}"
        halt_txt = f"Yes ({m['halt_date']})" if m["halted"] else "No"
        months_txt = (
            f"{m['months_hit_2pct_end']}/{m['months_total']}"
            if m["trade_count"] > 0 or "bench" not in m["label"]
            else f"{m['months_hit_2pct_end']}/{m['months_total']}"
        )
        lines.append(
            f"| {m['label']} | {m['start_date']} to {m['end_date']} | "
            f"{_fmt_pct(m['total_return'])} | {_fmt_pct(m['cagr'])} | "
            f"{m['sharpe']:.2f} | {_fmt_pct(m['max_drawdown'])} | "
            f"{m['trade_count']} | {_fmt_pct(m['win_rate'])} | {pf} | "
            f"{_fmt_pct(m['avg_exposure'])} | {_fmt_inr(m['costs_paid'])} | "
            f"{months_txt} | {halt_txt} |"
        )

    lines.extend(["", "## Largest Single-Trade Loss vs 1% Limit", ""])
    for m in metrics_rows:
        if "benchmark" in m["label"]:
            continue
        lines.append(
            f"- **{m['label']}**: {_fmt_inr(m['largest_loss'])} "
            f"({m['largest_loss_ticker']}, {m['largest_loss_exit_date']}, "
            f"{m['largest_loss_exit_label']}) — "
            f"{_fmt_pct(m['largest_loss_vs_capital_pct'])} of starting capital "
            f"({m['largest_loss_ratio_to_limit']:.2f}× the 1% planned trade risk)."
        )

    lines.extend(["", "## Profit by Calendar Year", ""])
    for name, ydf in yearly_by_period.items():
        lines.append(f"### {name.title()}")
        lines.append("| Year | Start Equity | End Equity | P&L | Return |")
        lines.append("|---:|---:|---:|---:|---:|")
        for _, r in ydf.iterrows():
            lines.append(
                f"| {int(r['year'])} | {_fmt_inr(float(r['start_equity']))} | "
                f"{_fmt_inr(float(r['end_equity']))} | {_fmt_inr(float(r['pnl']))} | "
                f"{_fmt_pct(float(r['return_pct']))} |"
            )
        lines.append("")

    lines.extend(["## Factor Ablation (Leave-One-Out)", ""])
    for name, adf in ablation_by_period.items():
        lines.append(f"### {name.title()}")
        lines.append(
            "| Variant | Factors | Buy Thr | Return | Delta vs ALL_5 | Sharpe | Max DD | Win Rate | Trades | Halted |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for _, r in adf.iterrows():
            lines.append(
                f"| {r['variant']} | {int(r['num_factors'])} | {int(r['buy_threshold'])} | "
                f"{_fmt_pct(float(r['total_return']))} | "
                f"{_fmt_pct(float(r['return_delta_vs_all5']))} | "
                f"{float(r['sharpe']):.2f} | {_fmt_pct(float(r['max_drawdown']))} | "
                f"{_fmt_pct(float(r['win_rate']))} | {int(r['trade_count'])} | "
                f"{'Yes' if r['halted'] else 'No'} |"
            )
        lines.append("")
        lines.extend(_format_ablation_commentary(adf))
        lines.append("")

    lines.extend(["## Parameter Sensitivity (No Tuning Performed)", ""])
    for name, sdf in sensitivity_by_period.items():
        lines.append(f"### {name.title()}")
        lines.append(
            "| Buy Thr | Stop ATR | Return | CAGR | Sharpe | Max DD | Win Rate | Trades | Halted |"
        )
        lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for _, r in sdf.iterrows():
            lines.append(
                f"| {int(r['buy_threshold'])} | {float(r['stop_atr_multiple']):.1f} | "
                f"{_fmt_pct(float(r['total_return']))} | {_fmt_pct(float(r['cagr']))} | "
                f"{float(r['sharpe']):.2f} | {_fmt_pct(float(r['max_drawdown']))} | "
                f"{_fmt_pct(float(r['win_rate']))} | {int(r['trade_count'])} | "
                f"{'Yes' if r['halted'] else 'No'} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Assumptions & Key Limits",
            "",
            f"- **Costs:** flat `{config.costs.charges_per_side * 100:.2f}%` charges + "
            f"`{config.costs.slippage_per_side * 100:.2f}%` slippage per side (assumption, not verified broker rates).",
            "- **Survivorship bias:** universe uses today's 10 large-cap NSE stocks.",
            "- **Daily bars:** intraday high/low order is unknown; opening gaps can exceed the 1% stop loss limit and open positions can push drawdown past 10%.",
            "- **Small universe:** only 10 stocks; results are historical simulations with no guarantee of future performance.",
            "",
        ]
    )

    path.write_text("\n".join(lines), encoding="utf-8")


def generate_reports(
    data: dict[str, pd.DataFrame],
    config: AppConfig,
    final: bool = False,
) -> Path:
    """Run requested periods, write CSVs, Plotly charts, and summary.md to reports/."""
    out_dir = config.reports_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    bundles = {
        ticker: compute_factor_bundle(df, config.factors)
        for ticker, df in data.items()
    }

    periods: list[tuple[str, str, str]] = [
        ("train", config.periods.train[0], config.periods.train[1]),
        ("validation", config.periods.validation[0], config.periods.validation[1]),
    ]
    if final:
        periods.append(("test", config.periods.test[0], config.periods.test[1]))

    metrics_rows: list[dict[str, Any]] = []
    yearly_by_period: dict[str, pd.DataFrame] = {}
    ablation_by_period: dict[str, pd.DataFrame] = {}
    sensitivity_by_period: dict[str, pd.DataFrame] = {}

    for name, start_date, end_date in periods:
        res = run_backtest(
            data=data,
            period_start=start_date,
            period_end=end_date,
            config=config,
            period_name=name,
            factor_bundles=bundles,
        )
        bench = run_benchmark(
            data=data,
            period_start=start_date,
            period_end=end_date,
            config=config,
            period_name=f"{name}_benchmark",
        )

        m_strat = compute_metrics(
            equity_curve=res.equity_curve,
            trades=res.trades,
            start_capital=config.risk.capital,
            monthly_target=config.risk.monthly_target,
            risk_per_trade=config.risk.risk_per_trade,
            label=name,
            halted=res.halted,
            halt_date=res.halt_date,
        )
        bench_trades_empty = pd.DataFrame(columns=res.trades.columns)
        m_bench = compute_metrics(
            equity_curve=bench.equity_curve,
            trades=bench_trades_empty,
            start_capital=config.risk.capital,
            monthly_target=config.risk.monthly_target,
            risk_per_trade=config.risk.risk_per_trade,
            label=f"{name}_benchmark",
        )
        m_bench["costs_paid"] = bench.total_costs
        metrics_rows.extend([m_strat, m_bench])

        monthly = compute_monthly_returns(
            res.equity_curve, config.risk.capital, config.risk.monthly_target
        )
        yearly = compute_yearly_returns(res.equity_curve, config.risk.capital)
        yearly_by_period[name] = yearly

        res.trades.to_csv(out_dir / f"trades_{name}.csv", index=False)
        res.equity_curve.to_csv(out_dir / f"equity_{name}.csv")
        bench.equity_curve.to_csv(out_dir / f"benchmark_equity_{name}.csv")
        monthly.to_csv(out_dir / f"monthly_{name}.csv", index=False)
        yearly.to_csv(out_dir / f"yearly_{name}.csv", index=False)

        _chart_equity_vs_benchmark(res, bench).write_html(
            out_dir / f"equity_vs_benchmark_{name}.html"
        )
        _chart_drawdown(res, bench).write_html(out_dir / f"drawdown_{name}.html")
        _chart_monthly_returns(
            monthly, name, start_date, end_date, config.risk.monthly_target
        ).write_html(out_dir / f"monthly_returns_{name}.html")

        # Ablation and sensitivity are only computed on train and validation (never tuned on test).
        if name in {"train", "validation"}:
            adf = run_ablation(
                data=data,
                period_start=start_date,
                period_end=end_date,
                config=config,
                period_name=name,
                factor_bundles=bundles,
            )
            sdf = run_sensitivity(
                data=data,
                period_start=start_date,
                period_end=end_date,
                config=config,
                period_name=name,
                factor_bundles=bundles,
            )
            adf.to_csv(out_dir / f"ablation_{name}.csv", index=False)
            sdf.to_csv(out_dir / f"sensitivity_{name}.csv", index=False)
            ablation_by_period[name] = adf
            sensitivity_by_period[name] = sdf

    pd.DataFrame(metrics_rows).to_csv(out_dir / "metrics_summary.csv", index=False)
    _build_latest_snapshot(data, bundles, config).to_csv(
        out_dir / "factors_snapshot.csv", index=False
    )

    summary_path = out_dir / "summary.md"
    _write_markdown_summary(
        path=summary_path,
        metrics_rows=metrics_rows,
        yearly_by_period=yearly_by_period,
        ablation_by_period=ablation_by_period,
        sensitivity_by_period=sensitivity_by_period,
        config=config,
        final=final,
    )
    return summary_path
