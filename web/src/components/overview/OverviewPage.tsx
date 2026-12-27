import { AlertTriangle } from "lucide-react";
import type { ManifestConfig, MetricSet, PeriodData } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { KpiStrip } from "@/components/overview/KpiStrip";
import { EquityChart } from "@/components/charts/EquityChart";
import { DrawdownChart } from "@/components/charts/DrawdownChart";
import { MonthlyHeatmap } from "@/components/charts/MonthlyHeatmap";
import { MonthlyBarChart } from "@/components/charts/MonthlyBarChart";
import { formatDateShort, formatINR, formatPct, formatSignedINR } from "@/lib/format";

interface OverviewPageProps {
  periodData: PeriodData;
  strategy: MetricSet;
  benchmark: MetricSet;
  config: ManifestConfig;
}

export function OverviewPage({
  periodData,
  strategy,
  benchmark,
  config,
}: OverviewPageProps) {
  return (
    <div className="space-y-4">
      {periodData.halted && periodData.halt_date && (
        <div
          role="alert"
          className="flex items-start gap-2.5 rounded-md border border-[#F59E0B]/40 bg-[#F59E0B]/10 px-3 py-2.5 text-xs text-[#FCD34D]"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-[#F59E0B]" />
          <div>
            <span className="font-semibold text-[#F59E0B]">
              Drawdown halt triggered on {formatDateShort(periodData.halt_date)}.
            </span>{" "}
            All open positions were liquidated at the next open and no further
            trades were entered in this period.
          </div>
        </div>
      )}

      <KpiStrip strategy={strategy} benchmark={benchmark} />

      <Card>
        <CardHeader>
          <CardTitle>
            Equity Curve vs Equal-Weight Benchmark ({periodData.start_date} to{" "}
            {periodData.end_date})
          </CardTitle>
          <div className="flex items-center gap-3 text-[11px] text-[#9CA3AF]">
            <span className="inline-flex items-center gap-1.5">
              <span className="h-0.5 w-3 bg-[#3B82F6]" /> Strategy
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="h-0.5 w-3 border-t border-dashed border-[#6B7280]" />{" "}
              Benchmark
            </span>
          </div>
        </CardHeader>
        <CardContent className="p-2">
          <EquityChart data={periodData.equity} haltDate={periodData.halt_date} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Drawdown (% from Peak Closing Equity)</CardTitle>
          <span className="tabular text-[11px] text-[#9CA3AF]">
            Limit: -{(config.risk.max_drawdown * 100).toFixed(0)}% halt
          </span>
        </CardHeader>
        <CardContent className="p-2">
          <DrawdownChart
            data={periodData.equity}
            haltDate={periodData.halt_date}
            maxDrawdownLimit={config.risk.max_drawdown}
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Monthly Returns Heatmap</CardTitle>
          <span className="tabular text-[11px] text-[#9CA3AF]">
            Target: +{(config.risk.monthly_target * 100).toFixed(0)}% / month
          </span>
        </CardHeader>
        <CardContent>
          <MonthlyHeatmap
            monthly={periodData.monthly}
            yearly={periodData.yearly}
            targetPct={config.risk.monthly_target}
          />
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
        <Card className="xl:col-span-2">
          <CardHeader>
            <CardTitle>Monthly Return Distribution</CardTitle>
            <span className="tabular text-[11px] text-[#9CA3AF]">
              {strategy.months_hit_2pct_end}/{strategy.months_total} hit target
            </span>
          </CardHeader>
          <CardContent className="pt-3">
            <MonthlyBarChart
              monthly={periodData.monthly}
              targetPct={config.risk.monthly_target}
            />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Period Summary</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            <div className="flex justify-between gap-2 border-b border-[#1F2937] pb-1.5">
              <span className="text-[#9CA3AF]">Starting capital</span>
              <span className="tabular text-[#E5E7EB]">
                {formatINR(strategy.start_capital)}
              </span>
            </div>
            <div className="flex justify-between gap-2 border-b border-[#1F2937] pb-1.5">
              <span className="text-[#9CA3AF]">Ending equity</span>
              <span className="tabular text-[#E5E7EB]">
                {formatINR(strategy.final_equity)}
              </span>
            </div>
            <div className="flex justify-between gap-2 border-b border-[#1F2937] pb-1.5">
              <span className="text-[#9CA3AF]">Avg exposure</span>
              <span className="tabular text-[#E5E7EB]">
                {formatPct(strategy.avg_exposure, 1, false)}
              </span>
            </div>
            <div className="flex justify-between gap-2 border-b border-[#1F2937] pb-1.5">
              <span className="text-[#9CA3AF]">Costs paid</span>
              <span className="tabular text-[#E5E7EB]">
                {formatINR(strategy.costs_paid)}
              </span>
            </div>
            <div className="flex justify-between gap-2 border-b border-[#1F2937] pb-1.5">
              <span className="text-[#9CA3AF]">Benchmark costs</span>
              <span className="tabular text-[#9CA3AF]">
                {formatINR(benchmark.costs_paid)}
              </span>
            </div>
            <div className="flex justify-between gap-2">
              <span className="text-[#9CA3AF]">Largest single loss</span>
              <span className="tabular text-[#EF4444]">
                {formatSignedINR(strategy.largest_loss)} (
                {strategy.largest_loss_ratio_to_limit.toFixed(2)}×)
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
