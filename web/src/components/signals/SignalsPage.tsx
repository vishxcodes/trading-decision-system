import { AlertTriangle, ChevronRight } from "lucide-react";
import type { SignalsData } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScoreChip } from "@/components/signals/ScoreChip";
import { formatDateShort, formatINR } from "@/lib/format";

interface SignalsPageProps {
  data: SignalsData;
  onInspectTicker: (ticker: string) => void;
}

export function SignalsPage({ data, onInspectTicker }: SignalsPageProps) {
  const sorted = [...data.signals].sort(
    (a, b) => b.total - a.total || a.ticker.localeCompare(b.ticker)
  );
  const buyCount = sorted.filter((s) => s.action === "BUY").length;
  const stayCount = sorted.length - buyCount;

  return (
    <div className="space-y-4">
      {data.latest_run_halted && (
        <div
          role="alert"
          className="flex items-start gap-2.5 rounded-md border border-[#F59E0B]/40 bg-[#F59E0B]/10 px-3 py-2.5 text-xs text-[#FCD34D]"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-[#F59E0B]" />
          <div>
            <span className="font-semibold text-[#F59E0B]">
              Latest run ({data.latest_run_label}) is halted
              {data.halt_date ? ` since ${formatDateShort(data.halt_date)}` : ""}.
            </span>{" "}
            These signals are shown for research inspection only —{" "}
            <span className="font-semibold text-[#F59E0B]">
              signals would not be traded.
            </span>
          </div>
        </div>
      )}

      <div className="grid grid-cols-2 gap-2 md:grid-cols-4">
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">Signal date</div>
          <div className="tabular mt-1 text-sm font-semibold text-[#E5E7EB]">
            {data.date ? formatDateShort(data.date) : "—"}
          </div>
        </div>
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">Universe</div>
          <div className="tabular mt-1 text-sm font-semibold text-[#E5E7EB]">
            {sorted.length} stocks
          </div>
        </div>
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">BUY signals</div>
          <div className="tabular mt-1 text-sm font-semibold text-[#22C55E]">
            {buyCount}
          </div>
        </div>
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">STAY OUT</div>
          <div className="tabular mt-1 text-sm font-semibold text-[#9CA3AF]">
            {stayCount}
          </div>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Daily Factor Signals (Flat Entry View)</CardTitle>
          <span className="text-[11px] text-[#9CA3AF]">
            Click a stock row to open candlestick & trade history
          </span>
        </CardHeader>
        <CardContent className="p-0">
          {sorted.length === 0 ? (
            <div className="p-4 text-xs text-[#9CA3AF]">
              No signals available before the test-period lock.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[920px] border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#1F2937] text-[11px] font-medium text-[#9CA3AF]">
                    <th className="px-4 py-2.5 text-left">Ticker</th>
                    <th className="px-3 py-2.5 text-right">Close</th>
                    <th className="px-2 py-2.5 text-center">Trend</th>
                    <th className="px-2 py-2.5 text-center">Mom</th>
                    <th className="px-2 py-2.5 text-center">Vol</th>
                    <th className="px-2 py-2.5 text-center">Volat</th>
                    <th className="px-2 py-2.5 text-center">Sess</th>
                    <th className="px-3 py-2.5 text-right">Total</th>
                    <th className="px-3 py-2.5 text-left">Action</th>
                    <th className="px-3 py-2.5 text-left">Reason</th>
                    <th className="px-3 py-2.5" aria-label="Open stock" />
                  </tr>
                </thead>
                <tbody>
                  {sorted.map((row) => (
                    <tr
                      key={row.ticker}
                      onClick={() => onInspectTicker(row.ticker)}
                      className="cursor-pointer border-b border-[#1F2937]/60 transition-colors last:border-b-0 hover:bg-[#1F2937]/30"
                    >
                      <td className="px-4 py-2.5 font-medium text-[#E5E7EB]">
                        {row.ticker}
                      </td>
                      <td className="tabular px-3 py-2.5 text-right text-[#E5E7EB]">
                        {formatINR(row.close, true)}
                      </td>
                      <td className="px-2 py-2.5 text-center">
                        <ScoreChip value={row.trend} />
                      </td>
                      <td className="px-2 py-2.5 text-center">
                        <ScoreChip value={row.momentum} />
                      </td>
                      <td className="px-2 py-2.5 text-center">
                        <ScoreChip value={row.volume} />
                      </td>
                      <td className="px-2 py-2.5 text-center">
                        <ScoreChip value={row.volatility} />
                      </td>
                      <td className="px-2 py-2.5 text-center">
                        <ScoreChip value={row.session} />
                      </td>
                      <td className="tabular px-3 py-2.5 text-right font-semibold text-[#E5E7EB]">
                        {row.total}/{row.max_score}
                      </td>
                      <td className="px-3 py-2.5">
                        <Badge
                          variant={
                            row.action === "BUY"
                              ? "gain"
                              : row.action === "SELL"
                              ? "loss"
                              : "neutral"
                          }
                        >
                          {row.action}
                        </Badge>
                      </td>
                      <td className="max-w-[300px] px-3 py-2.5 text-[#9CA3AF]">
                        {row.reason}
                      </td>
                      <td className="px-3 py-2.5 text-right text-[#6B7280]">
                        <ChevronRight className="inline h-4 w-4" />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
