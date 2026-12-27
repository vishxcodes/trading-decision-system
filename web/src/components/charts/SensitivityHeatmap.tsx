import type { SensitivityRow } from "@/types";
import { formatPct, formatRatio } from "@/lib/format";
import { cn } from "@/lib/utils";

interface SensitivityHeatmapProps {
  rows: SensitivityRow[];
  defaultBuy: number;
  defaultStop: number;
}

function heatTone(ret: number): string {
  if (ret >= 0.12) return "bg-[#22C55E]/25 text-[#22C55E]";
  if (ret >= 0.06) return "bg-[#22C55E]/15 text-[#86EFAC]";
  if (ret > 0) return "bg-[#22C55E]/10 text-[#86EFAC]";
  return "bg-[#EF4444]/15 text-[#EF4444]";
}

export function SensitivityHeatmap({
  rows,
  defaultBuy,
  defaultStop,
}: SensitivityHeatmapProps) {
  const buyValues = Array.from(new Set(rows.map((r) => r.buy_threshold))).sort((a, b) => a - b);
  const stopValues = Array.from(new Set(rows.map((r) => r.stop_atr_multiple))).sort((a, b) => a - b);
  const lookup = new Map(rows.map((r) => [`${r.buy_threshold}_${r.stop_atr_multiple}`, r]));

  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[520px] border-separate border-spacing-1.5 text-xs">
        <thead>
          <tr className="text-[11px] font-medium text-[#9CA3AF]">
            <th className="px-2 py-1 text-left">Buy Threshold \ Stop</th>
            {stopValues.map((s) => (
              <th key={s} className="px-2 py-1 text-center">
                {s.toFixed(1)} ATR
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {buyValues.map((b) => (
            <tr key={b}>
              <td className="tabular px-2 py-2 font-medium text-[#E5E7EB]">
                Score ≥ {b}
              </td>
              {stopValues.map((s) => {
                const cell = lookup.get(`${b}_${s}`);
                if (!cell) return <td key={s}>—</td>;
                const isDefault = b === defaultBuy && s === defaultStop;
                return (
                  <td
                    key={s}
                    className={cn(
                      "rounded border px-3 py-2.5 text-center",
                      isDefault ? "border-[#3B82F6]" : "border-[#1F2937]",
                      heatTone(cell.total_return)
                    )}
                  >
                    <div className="tabular text-sm font-semibold">
                      {formatPct(cell.total_return)}
                    </div>
                    <div className="tabular mt-0.5 text-[10px] text-[#9CA3AF]">
                      SR {formatRatio(cell.sharpe)} · {cell.trade_count} tr
                      {cell.halted ? " · halt" : ""}
                    </div>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-[11px] text-[#9CA3AF]">
        Blue outline marks the frozen default ({defaultBuy} / {defaultStop.toFixed(1)} ATR). No tuning performed.
      </p>
    </div>
  );
}
