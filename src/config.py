"""Typed configuration loader reading all parameters from config.yaml."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config.yaml"
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "reports"


@dataclass(frozen=True)
class DataConfig:
    start_date: str
    end_date: str
    auto_adjust: bool


@dataclass(frozen=True)
class PeriodsConfig:
    train: tuple[str, str]
    validation: tuple[str, str]
    test: tuple[str, str]

    @property
    def test_start(self) -> str:
        return self.test[0]


@dataclass(frozen=True)
class TrendFactorConfig:
    fast: int
    slow: int
    weight: float


@dataclass(frozen=True)
class MomentumFactorConfig:
    lookback: int
    skip: int
    threshold: float
    weight: float


@dataclass(frozen=True)
class VolumeFactorConfig:
    window: int
    threshold: float
    weight: float


@dataclass(frozen=True)
class VolatilityFactorConfig:
    atr_window: int
    rank_window: int
    low_pct: float
    high_pct: float
    weight: float


@dataclass(frozen=True)
class SessionFactorConfig:
    window: int
    weight: float


@dataclass(frozen=True)
class FactorsConfig:
    trend: TrendFactorConfig
    momentum: MomentumFactorConfig
    volume: VolumeFactorConfig
    volatility: VolatilityFactorConfig
    session: SessionFactorConfig


@dataclass(frozen=True)
class EngineConfig:
    buy_threshold: float
    exit_threshold: float


@dataclass(frozen=True)
class RiskConfig:
    capital: float
    risk_per_trade: float
    max_position_pct: float
    max_positions: int
    atr_stop_multiple: float
    monthly_target: float
    max_drawdown: float


@dataclass(frozen=True)
class CostsConfig:
    charges_per_side: float
    slippage_per_side: float


@dataclass(frozen=True)
class EvaluationConfig:
    ablation_threshold_fraction: float
    sensitivity_buy_thresholds: tuple[int, ...]
    sensitivity_stop_multipliers: tuple[float, ...]


@dataclass(frozen=True)
class AppConfig:
    tickers: tuple[str, ...]
    data: DataConfig
    periods: PeriodsConfig
    factors: FactorsConfig
    engine: EngineConfig
    risk: RiskConfig
    costs: CostsConfig
    evaluation: EvaluationConfig
    data_dir: Path
    reports_dir: Path


def _to_period(value: list[Any] | tuple[Any, ...]) -> tuple[str, str]:
    if len(value) != 2:
        raise ValueError(f"Period must have exactly [start, end], got: {value}")
    return (str(value[0]), str(value[1]))


def _build_config(raw: dict[str, Any], base_dir: Path) -> AppConfig:
    d = raw["data"]
    p = raw["periods"]
    f = raw["factors"]
    e = raw["engine"]
    r = raw["risk"]
    c = raw["costs"]
    ev = raw["evaluation"]

    return AppConfig(
        tickers=tuple(str(t) for t in raw["tickers"]),
        data=DataConfig(
            start_date=str(d["start_date"]),
            end_date=str(d["end_date"]),
            auto_adjust=bool(d["auto_adjust"]),
        ),
        periods=PeriodsConfig(
            train=_to_period(p["train"]),
            validation=_to_period(p["validation"]),
            test=_to_period(p["test"]),
        ),
        factors=FactorsConfig(
            trend=TrendFactorConfig(
                fast=int(f["trend"]["fast"]),
                slow=int(f["trend"]["slow"]),
                weight=float(f["trend"]["weight"]),
            ),
            momentum=MomentumFactorConfig(
                lookback=int(f["momentum"]["lookback"]),
                skip=int(f["momentum"]["skip"]),
                threshold=float(f["momentum"]["threshold"]),
                weight=float(f["momentum"]["weight"]),
            ),
            volume=VolumeFactorConfig(
                window=int(f["volume"]["window"]),
                threshold=float(f["volume"]["threshold"]),
                weight=float(f["volume"]["weight"]),
            ),
            volatility=VolatilityFactorConfig(
                atr_window=int(f["volatility"]["atr_window"]),
                rank_window=int(f["volatility"]["rank_window"]),
                low_pct=float(f["volatility"]["low_pct"]),
                high_pct=float(f["volatility"]["high_pct"]),
                weight=float(f["volatility"]["weight"]),
            ),
            session=SessionFactorConfig(
                window=int(f["session"]["window"]),
                weight=float(f["session"]["weight"]),
            ),
        ),
        engine=EngineConfig(
            buy_threshold=float(e["buy_threshold"]),
            exit_threshold=float(e["exit_threshold"]),
        ),
        risk=RiskConfig(
            capital=float(r["capital"]),
            risk_per_trade=float(r["risk_per_trade"]),
            max_position_pct=float(r["max_position_pct"]),
            max_positions=int(r["max_positions"]),
            atr_stop_multiple=float(r["atr_stop_multiple"]),
            monthly_target=float(r["monthly_target"]),
            max_drawdown=float(r["max_drawdown"]),
        ),
        costs=CostsConfig(
            charges_per_side=float(c["charges_per_side"]),
            slippage_per_side=float(c["slippage_per_side"]),
        ),
        evaluation=EvaluationConfig(
            ablation_threshold_fraction=float(ev["ablation_threshold_fraction"]),
            sensitivity_buy_thresholds=tuple(
                int(x) for x in ev["sensitivity_buy_thresholds"]
            ),
            sensitivity_stop_multipliers=tuple(
                float(x) for x in ev["sensitivity_stop_multipliers"]
            ),
        ),
        data_dir=base_dir / "data",
        reports_dir=base_dir / "reports",
    )


def load_config(path: str | Path = DEFAULT_CONFIG_PATH) -> AppConfig:
    """Load typed project configuration from config.yaml."""
    config_path = Path(path).resolve()
    with config_path.open("r", encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    return _build_config(raw, base_dir=config_path.parent)
