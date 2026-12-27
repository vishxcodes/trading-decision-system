import type { MetricSet } from "@/types";
import { formatPct, formatRatio } from "@/lib/format";
import { cn } from "@/lib/utils";

interface KpiStripProps {
  strategy: MetricSet;
  benchmark: MetricSet;
}

interface KpiItem {
  label: string;
  value: string;
  tone: "gain" | "loss" | "neutral";
  benchText: string;
}

export function KpiStrip({ strategy, benchmark }: KpiStripProps) {
  const toneOf = (v: number): "gain" | "loss" | "neutral" =>
    v > 0 ? "gain" : v < 0 ? "loss" : "neutral";

  const items: KpiItem[] = [
    {
      label: "Total Return",
      value: formatPct(strategy.total_return),
      tone: toneOf(strategy.total_return),
      benchText: `Bench ${formatPct(benchmark.total_return)}`,
    },
    {
      label: "CAGR",
      value: formatPct(strategy.cagr),
      tone: toneOf(strategy.cagr),
      benchText: `Bench ${formatPct(benchmark.cagr)}`,
    },
    {
      label: "Sharpe (0% rf)",
      value: formatRatio(strategy.sharpe),
      tone: toneOf(strategy.sharpe),
      benchText: `Bench ${formatRatio(benchmark.sharpe)}`,
    },
    {
      label: "Max Drawdown",
      value: formatPct(strategy.max_drawdown),
      tone: strategy.max_drawdown < 0 ? "loss" : "neutral",
      benchText: `Bench ${formatPct(benchmark.max_drawdown)}`,
    },
    {
      label: "Win Rate",
      value: formatPct(strategy.win_rate, 1, false),
      tone: "neutral",
      benchText: `${strategy.trade_count} trades`,
    },
    {
      label: "Profit Factor",
      value:
        strategy.profit_factor === null
          ? "∞"
          : formatRatio(strategy.profit_factor),
      tone:
        strategy.profit_factor !== null && strategy.profit_factor >= 1
          ? "gain"
          : strategy.profit_factor !== null
          ? "loss"
          : "neutral",
      benchText: `${strategy.months_hit_2pct_end}/${strategy.months_total} mo hit +2%`,
    },
  ];

  return (
    <div className="grid grid-cols-2 gap-2 md:grid-cols-3 xl:grid-cols-6">
      {items.map((item) => (
        <div
          key={item.label}
          className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5"
        >
          <div className="text-[11px] font-medium text-[#9CA3AF]">
            {item.label}
          </div>
          <div
            className={cn(
              "tabular mt-1 text-lg font-semibold leading-6",
              item.tone === "gain"
                ? "text-[#22C55E]"
                : item.tone === "loss"
                ? "text-[#EF4444]"
                : "text-[#E5E7EB]"
            )}
          >
            {item.value}
          </div>
          <div className="tabular mt-0.5 text-[11px] text-[#9CA3AF]">
            {item.benchText}
          </div>
        </div>
      ))}
    </div>
  );
}
