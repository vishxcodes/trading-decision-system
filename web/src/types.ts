export type PeriodKey = "train" | "validation" | "test";

export type PageKey =
  | "overview"
  | "signals"
  | "stock"
  | "trades"
  | "factors"
  | "risk";

export interface FactorMeta {
  key: string;
  name: string;
  rule: string;
  why: string;
  origin: string;
}

export interface ManifestConfig {
  data: { start_date: string; end_date: string; auto_adjust: boolean };
  periods: Record<PeriodKey, [string, string]>;
  engine: { buy_threshold: number; exit_threshold: number };
  risk: {
    capital: number;
    risk_per_trade: number;
    max_position_pct: number;
    max_positions: number;
    atr_stop_multiple: number;
    monthly_target: number;
    max_drawdown: number;
  };
  costs: { charges_per_side: number; slippage_per_side: number };
  evaluation: {
    ablation_threshold_fraction: number;
    sensitivity_buy_thresholds: number[];
    sensitivity_stop_multipliers: number[];
  };
}

export interface ManifestData {
  final_unlocked: boolean;
  lock_cutoff_date: string;
  available_periods: PeriodKey[];
  tickers: string[];
  latest_run: { label: string; halted: boolean; halt_date: string | null };
  config: ManifestConfig;
  factor_meta: FactorMeta[];
  limitations: string[];
  exclusions: Array<{ item: string; reason: string }>;
}

export interface MetricSet {
  label: string;
  start_date: string;
  end_date: string;
  start_capital: number;
  final_equity: number;
  total_return: number;
  cagr: number;
  sharpe: number;
  max_drawdown: number;
  trade_count: number;
  win_rate: number;
  avg_win: number;
  avg_loss: number;
  profit_factor: number | null;
  avg_exposure: number;
  costs_paid: number;
  largest_loss: number;
  largest_loss_vs_capital_pct: number;
  largest_loss_ratio_to_limit: number;
  largest_loss_ticker: string;
  largest_loss_exit_date: string;
  largest_loss_exit_label: string;
  months_total: number;
  months_hit_2pct_end: number;
  months_missed_2pct_end: number;
  months_hit_2pct_intramonth: number;
  halted: boolean;
  halt_date: string | null;
}

export type MetricsMap = Record<
  PeriodKey,
  { strategy: MetricSet; benchmark: MetricSet }
>;

export interface EquityPoint {
  time: string;
  equity: number;
  benchmark: number;
  drawdown: number;
  benchmark_drawdown: number;
  cash: number;
  invested: number;
  exposure: number;
  open_positions: number;
  monthly_target_hit: boolean;
  halted: boolean;
}

export interface MonthlyRow {
  month: string;
  start_equity: number;
  end_equity: number;
  pnl: number;
  return_pct: number;
  hit_target_month_end: boolean;
  hit_target_intramonth: boolean;
}

export interface YearlyRow {
  year: number;
  start_equity: number;
  end_equity: number;
  pnl: number;
  return_pct: number;
}

export interface TradeRow {
  period: string;
  ticker: string;
  entry_date: string;
  exit_date: string;
  shares: number;
  entry_open: number;
  entry_price: number;
  stop_price: number;
  exit_raw_price: number;
  exit_price: number;
  entry_charge: number;
  exit_charge: number;
  entry_slippage_cost: number;
  exit_slippage_cost: number;
  total_costs: number;
  gross_pnl: number;
  net_pnl: number;
  return_pct: number;
  risk_amount_planned: number;
  holding_days: number;
  entry_reason: string;
  exit_label: string;
  exit_reason: string;
}

export interface PeriodData {
  period: PeriodKey;
  start_date: string;
  end_date: string;
  halted: boolean;
  halt_date: string | null;
  equity: EquityPoint[];
  monthly: MonthlyRow[];
  yearly: YearlyRow[];
  trades: TradeRow[];
}

export interface SignalRow {
  date: string;
  ticker: string;
  close: number;
  trend: number;
  momentum: number;
  volume: number;
  volatility: number;
  session: number;
  total: number;
  max_score: number;
  action: "BUY" | "STAY OUT" | "SELL" | "HOLD";
  reason: string;
}

export interface SignalsData {
  date: string | null;
  final_unlocked: boolean;
  latest_run_label: string;
  latest_run_halted: boolean;
  halt_date: string | null;
  signals: SignalRow[];
}

export interface StockBar {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface StockFactorRow {
  time: string;
  trend: number;
  momentum: number;
  volume: number;
  volatility: number;
  session: number;
  total: number;
  atr: number | null;
}

export interface StockDetailData {
  ticker: string;
  final_unlocked: boolean;
  bars: StockBar[];
  factors: StockFactorRow[];
  trades: TradeRow[];
}

export interface AblationRow {
  diagnostic?: string;
  variant: string;
  num_factors: number;
  buy_threshold: number;
  total_return: number;
  return_delta_vs_all5: number;
  cagr: number;
  sharpe: number;
  sharpe_delta_vs_all5: number;
  max_drawdown: number;
  dd_delta_vs_all5: number;
  win_rate: number;
  profit_factor: number | null;
  trade_count: number;
  costs_paid: number;
  halted: boolean;
  halt_date: string | null;
}

export interface SensitivityRow {
  buy_threshold: number;
  stop_atr_multiple: number;
  total_return: number;
  cagr: number;
  sharpe: number;
  max_drawdown: number;
  win_rate: number;
  profit_factor: number | null;
  trade_count: number;
  costs_paid: number;
  halted: boolean;
  halt_date: string | null;
}

export interface FactorsData {
  ablation_official: Record<"train" | "validation", AblationRow[]>;
  ablation_diagnostic_no_halt: Partial<Record<"train" | "validation", AblationRow[]>>;
  sensitivity: Record<"train" | "validation", SensitivityRow[]>;
  diagnostic_label: string;
  diagnostic_note: string;
}
