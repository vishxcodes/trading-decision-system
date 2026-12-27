import type { TradeRow } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatDateShort, formatINR, formatPct, formatSignedINR } from "@/lib/format";

interface TradeDetailCardProps {
  trade: TradeRow | null;
}

export function TradeDetailCard({ trade }: TradeDetailCardProps) {
  if (!trade) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Selected Trade Explanation</CardTitle>
        </CardHeader>
        <CardContent className="text-xs text-[#9CA3AF]">
          No trades for this stock in the selected period.
        </CardContent>
      </Card>
    );
  }

  const win = trade.net_pnl > 0;
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          {trade.ticker} · {formatDateShort(trade.entry_date)} →{" "}
          {formatDateShort(trade.exit_date)}
        </CardTitle>
        <div className="flex items-center gap-2">
          <Badge variant={win ? "gain" : "loss"}>
            {win ? "WIN" : "LOSS"} {formatPct(trade.return_pct)}
          </Badge>
          <Badge variant="neutral">{trade.exit_label}</Badge>
        </div>
      </CardHeader>
      <CardContent className="space-y-3 text-xs">
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div>
            <div className="text-[11px] text-[#9CA3AF]">Shares</div>
            <div className="tabular font-medium text-[#E5E7EB]">
              {trade.shares.toLocaleString("en-IN")}
            </div>
          </div>
          <div>
            <div className="text-[11px] text-[#9CA3AF]">Entry / Exit fill</div>
            <div className="tabular font-medium text-[#E5E7EB]">
              {formatINR(trade.entry_price, true)} / {formatINR(trade.exit_price, true)}
            </div>
          </div>
          <div>
            <div className="text-[11px] text-[#9CA3AF]">Initial stop</div>
            <div className="tabular font-medium text-[#F59E0B]">
              {formatINR(trade.stop_price, true)}
            </div>
          </div>
          <div>
            <div className="text-[11px] text-[#9CA3AF]">Net P&L (after costs)</div>
            <div
              className={`tabular font-semibold ${
                win ? "text-[#22C55E]" : "text-[#EF4444]"
              }`}
            >
              {formatSignedINR(trade.net_pnl)}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-2 border-t border-[#1F2937] pt-3 md:grid-cols-2">
          <div className="rounded border border-[#1F2937] bg-[#0B0F14] p-2.5">
            <div className="text-[11px] font-medium text-[#22C55E]">
              Why entered
            </div>
            <div className="mt-1 text-[#E5E7EB]">{trade.entry_reason}</div>
          </div>
          <div className="rounded border border-[#1F2937] bg-[#0B0F14] p-2.5">
            <div className="text-[11px] font-medium text-[#EF4444]">
              Why exited ({trade.exit_label})
            </div>
            <div className="mt-1 text-[#E5E7EB]">{trade.exit_reason}</div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
