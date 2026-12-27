import type { MonthlyRow, YearlyRow } from "@/types";
import { formatPct } from "@/lib/format";
import { cn } from "@/lib/utils";

const MONTHS = [
  "01", "02", "03", "04", "05", "06",
  "07", "08", "09", "10", "11", "12",
];
const MONTH_LABELS = [
  "Jan", "Feb", "Mar", "Apr", "May", "Jun",
  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
];

interface MonthlyHeatmapProps {
  monthly: MonthlyRow[];
  yearly: YearlyRow[];
  targetPct: number;
}

function cellBg(ret: number): string {
  if (ret === 0) return "bg-[#0B0F14] text-[#9CA3AF]";
  if (ret > 0) {
    if (ret >= 0.04) return "bg-[#22C55E]/25 text-[#22C55E]";
    if (ret >= 0.02) return "bg-[#22C55E]/15 text-[#22C55E]";
    return "bg-[#22C55E]/10 text-[#86EFAC]";
  }
  if (ret <= -0.04) return "bg-[#EF4444]/25 text-[#EF4444]";
  if (ret <= -0.02) return "bg-[#EF4444]/15 text-[#EF4444]";
  return "bg-[#EF4444]/10 text-[#FCA5A5]";
}

export function MonthlyHeatmap({
  monthly,
  yearly,
  targetPct,
}: MonthlyHeatmapProps) {
  const byYm = new Map(monthly.map((m) => [m.month, m]));
  const yearMap = new Map(yearly.map((y) => [String(y.year), y]));
  const years = Array.from(new Set(monthly.map((m) => m.month.slice(0, 4)))).sort();

  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[780px] border-separate border-spacing-1 text-xs">
        <thead>
          <tr className="text-[11px] font-medium text-[#9CA3AF]">
            <th className="px-2 py-1 text-left">Year</th>
            {MONTH_LABELS.map((lbl) => (
              <th key={lbl} className="px-1 py-1 text-right">
                {lbl}
              </th>
            ))}
            <th className="px-2 py-1 text-right">Year Total</th>
          </tr>
        </thead>
        <tbody>
          {years.map((year) => {
            const yr = yearMap.get(year);
            return (
              <tr key={year}>
                <td className="tabular px-2 py-1.5 font-medium text-[#E5E7EB]">
                  {year}
                </td>
                {MONTHS.map((mm) => {
                  const row = byYm.get(`${year}-${mm}`);
                  if (!row) {
                    return (
                      <td
                        key={mm}
                        className="rounded border border-[#1F2937]/60 bg-[#0B0F14] px-1.5 py-1.5 text-right text-[#6B7280]"
                      >
                        —
                      </td>
                    );
                  }
                  const hit = row.return_pct >= targetPct;
                  return (
                    <td
                      key={mm}
                      title={`${row.month}: ${formatPct(row.return_pct)}${
                        hit ? " (hit +2% target)" : ""
                      }`}
                      className={cn(
                        "tabular rounded border px-1.5 py-1.5 text-right font-medium",
                        hit ? "border-[#22C55E]" : "border-[#1F2937]",
                        cellBg(row.return_pct)
                      )}
                    >
                      {formatPct(row.return_pct, 1)}
                    </td>
                  );
                })}
                <td
                  className={cn(
                    "tabular rounded border border-[#1F2937] px-2 py-1.5 text-right font-semibold",
                    yr && yr.return_pct > 0
                      ? "text-[#22C55E]"
                      : yr && yr.return_pct < 0
                      ? "text-[#EF4444]"
                      : "text-[#9CA3AF]"
                  )}
                >
                  {yr ? formatPct(yr.return_pct) : "—"}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="mt-2 text-[11px] text-[#9CA3AF]">
        Cells outlined in green hit the +{ (targetPct * 100).toFixed(0) }% month-end target.
      </p>
    </div>
  );
}
