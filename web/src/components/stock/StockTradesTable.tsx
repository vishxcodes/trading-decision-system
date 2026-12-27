import type { TradeRow } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatINR, formatPct, formatSignedINR } from "@/lib/format";
import { cn } from "@/lib/utils";

interface StockTradesTableProps {
  ticker: string;
  period: string;
  trades: TradeRow[];
  selectedKey: string | null;
  onSelectTrade: (key: string) => void;
}

export function StockTradesTable({
  ticker,
  period,
  trades,
  selectedKey,
  onSelectTrade,
}: StockTradesTableProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          Trades for {ticker} ({trades.length} in {period})
        </CardTitle>
        <span className="text-[11px] text-[#9CA3AF]">
          Click a row to highlight its stop price and reasons
        </span>
      </CardHeader>
      <CardContent className="p-0">
        {trades.length === 0 ? (
          <div className="p-4 text-xs text-[#9CA3AF]">
            No closed trades for {ticker} during {period}.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px] border-collapse text-xs">
              <thead>
                <tr className="border-b border-[#1F2937] text-[11px] text-[#9CA3AF]">
                  <th className="px-4 py-2 text-left">Entry</th>
                  <th className="px-3 py-2 text-left">Exit</th>
                  <th className="px-3 py-2 text-right">Shares</th>
                  <th className="px-3 py-2 text-right">Stop</th>
                  <th className="px-3 py-2 text-right">Net P&L</th>
                  <th className="px-3 py-2 text-right">Return</th>
                  <th className="px-3 py-2 text-left">Exit Label</th>
                </tr>
              </thead>
              <tbody>
                {trades.map((tr) => {
                  const key = `${tr.entry_date}_${tr.exit_date}`;
                  const active = key === selectedKey;
                  return (
                    <tr
                      key={key}
                      onClick={() => onSelectTrade(key)}
                      className={cn(
                        "cursor-pointer border-b border-[#1F2937]/60 last:border-b-0",
                        active
                          ? "bg-[#3B82F6]/15"
                          : "hover:bg-[#1F2937]/30"
                      )}
                    >
                      <td className="tabular px-4 py-2 text-[#E5E7EB]">
                        {tr.entry_date}
                      </td>
                      <td className="tabular px-3 py-2 text-[#E5E7EB]">
                        {tr.exit_date}
                      </td>
                      <td className="tabular px-3 py-2 text-right text-[#E5E7EB]">
                        {tr.shares}
                      </td>
                      <td className="tabular px-3 py-2 text-right text-[#F59E0B]">
                        {formatINR(tr.stop_price, true)}
                      </td>
                      <td
                        className={cn(
                          "tabular px-3 py-2 text-right font-medium",
                          tr.net_pnl > 0 ? "text-[#22C55E]" : "text-[#EF4444]"
                        )}
                      >
                        {formatSignedINR(tr.net_pnl)}
                      </td>
                      <td
                        className={cn(
                          "tabular px-3 py-2 text-right",
                          tr.return_pct > 0 ? "text-[#22C55E]" : "text-[#EF4444]"
                        )}
                      >
                        {formatPct(tr.return_pct)}
                      </td>
                      <td className="px-3 py-2">
                        <Badge variant="neutral">{tr.exit_label}</Badge>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
