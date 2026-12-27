import { useState } from "react";
import { Info } from "lucide-react";
import type { FactorMeta, FactorsData, ManifestConfig } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { AblationBarChart } from "@/components/charts/AblationBarChart";
import { SensitivityHeatmap } from "@/components/charts/SensitivityHeatmap";
import { formatPct, formatRatio } from "@/lib/format";
import { cn } from "@/lib/utils";

interface FactorsPageProps {
  data: FactorsData;
  factorMeta: FactorMeta[];
  config: ManifestConfig;
}

export function FactorsPage({ data, factorMeta, config }: FactorsPageProps) {
  const [viewPeriod, setViewPeriod] = useState<"train" | "validation">("train");
  const official = data.ablation_official[viewPeriod] ?? [];
  const diagnostic = data.ablation_diagnostic_no_halt[viewPeriod] ?? [];
  const sensitivity = data.sensitivity[viewPeriod] ?? [];
  const diagMap = new Map(diagnostic.map((r) => [r.variant, r]));

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-5">
        {factorMeta.map((f) => (
          <Card key={f.key}>
            <CardHeader className="py-2.5">
              <CardTitle className="text-[#E5E7EB]">{f.name}</CardTitle>
              {f.key === "session" && <Badge variant="accent">Own build</Badge>}
            </CardHeader>
            <CardContent className="space-y-2 text-[11px] leading-4">
              <div className="text-[#E5E7EB]">{f.why}</div>
              <div className="text-[#9CA3AF]">{f.rule}</div>
              <div className="border-t border-[#1F2937] pt-1.5 text-[#6B7280]">
                {f.origin}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="flex items-start gap-2.5 rounded-md border border-[#3B82F6]/30 bg-[#3B82F6]/10 px-3 py-2.5 text-xs text-[#E5E7EB]">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-[#3B82F6]" />
        <div className="space-y-1">
          <div>
            <span className="font-semibold">Honest verdict:</span>{" "}
            <span className="text-[#22C55E]">Trend</span> and{" "}
            <span className="text-[#22C55E]">Momentum</span> helped consistently across both official and post-test diagnostic runs.{" "}
            <span className="text-[#9CA3AF]">Volume</span> looked slightly negative under the halt but helped in both periods once the halt was off.{" "}
            <span className="text-[#9CA3AF]">Volatility</span> strongly protected Train and slightly dragged Validation.{" "}
            <span className="text-[#EF4444]">Session tug-of-war</span> did not improve returns in Validation in either view and was slightly negative in Train once the halt was off.
          </div>
          <div className="text-[11px] text-[#9CA3AF]">{data.diagnostic_note}</div>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex rounded border border-[#1F2937] bg-[#121821] p-0.5">
          <Button size="sm" variant={viewPeriod === "train" ? "active" : "ghost"} onClick={() => setViewPeriod("train")}>
            Train (2018–2022)
          </Button>
          <Button size="sm" variant={viewPeriod === "validation" ? "active" : "ghost"} onClick={() => setViewPeriod("validation")}>
            Validation (2023–2024)
          </Button>
        </div>
        <span className="text-[11px] text-[#9CA3AF]">
          Test period (2025+) is excluded from ablation and sensitivity to prevent tuning.
        </span>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>
            Factor Ablation — Official vs {data.diagnostic_label} ({viewPeriod})
          </CardTitle>
          <Badge variant="warn">{data.diagnostic_label} (halt OFF)</Badge>
        </CardHeader>
        <CardContent className="space-y-4">
          <AblationBarChart official={official} diagnostic={diagnostic} />
          <div className="overflow-x-auto">
            <table className="w-full min-w-[780px] border-collapse text-xs">
              <thead>
                <tr className="border-b border-[#1F2937] text-[11px] text-[#9CA3AF]">
                  <th className="px-3 py-2 text-left">Variant</th>
                  <th className="px-2 py-2 text-right">Official Ret (Δ)</th>
                  <th className="px-2 py-2 text-right">Off. Sharpe</th>
                  <th className="px-2 py-2 text-right">Off. Trades</th>
                  <th className="px-2 py-2 text-right">Diag Ret (Δ)</th>
                  <th className="px-2 py-2 text-right">Diag Sharpe</th>
                  <th className="px-2 py-2 text-right">Diag Max DD</th>
                  <th className="px-2 py-2 text-right">Diag Trades</th>
                </tr>
              </thead>
              <tbody>
                {official.map((r) => {
                  const d = diagMap.get(r.variant);
                  return (
                    <tr key={r.variant} className="border-b border-[#1F2937]/60 last:border-b-0">
                      <td className="px-3 py-2 font-medium text-[#E5E7EB]">{r.variant}</td>
                      <td className={cn("tabular px-2 py-2 text-right", r.total_return >= 0 ? "text-[#22C55E]" : "text-[#EF4444]")}>
                        {formatPct(r.total_return)} ({formatPct(r.return_delta_vs_all5)})
                      </td>
                      <td className="tabular px-2 py-2 text-right text-[#E5E7EB]">{formatRatio(r.sharpe)}</td>
                      <td className="tabular px-2 py-2 text-right text-[#9CA3AF]">{r.trade_count}</td>
                      <td className={cn("tabular px-2 py-2 text-right font-medium", d && d.total_return >= 0 ? "text-[#22C55E]" : "text-[#EF4444]")}>
                        {d ? `${formatPct(d.total_return)} (${formatPct(d.return_delta_vs_all5)})` : "—"}
                      </td>
                      <td className="tabular px-2 py-2 text-right text-[#E5E7EB]">{d ? formatRatio(d.sharpe) : "—"}</td>
                      <td className="tabular px-2 py-2 text-right text-[#EF4444]">{d ? formatPct(d.max_drawdown) : "—"}</td>
                      <td className="tabular px-2 py-2 text-right text-[#9CA3AF]">{d ? d.trade_count : "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Parameter Sensitivity Heatmap — Official, Halt ON ({viewPeriod})</CardTitle>
        </CardHeader>
        <CardContent>
          <SensitivityHeatmap
            rows={sensitivity}
            defaultBuy={config.engine.buy_threshold}
            defaultStop={config.risk.atr_stop_multiple}
          />
        </CardContent>
      </Card>
    </div>
  );
}
