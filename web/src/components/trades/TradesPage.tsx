import { useMemo, useState } from "react";
import { ArrowDown, ArrowUp, Download } from "lucide-react";
import type { TradeRow } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { formatINR, formatPct, formatSignedINR } from "@/lib/format";
import { cn } from "@/lib/utils";

type SortKey =
  | "entry_date" | "exit_date" | "ticker" | "shares"
  | "entry_price" | "exit_price" | "total_costs"
  | "net_pnl" | "return_pct" | "holding_days";

interface TradesPageProps {
  period: string;
  trades: TradeRow[];
  onInspectTicker: (ticker: string) => void;
}

function csvCell(val: unknown): string {
  const s = String(val ?? "");
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

function downloadCsv(rows: TradeRow[], filename: string): void {
  if (rows.length === 0) return;
  const cols = Object.keys(rows[0]) as Array<keyof TradeRow>;
  const lines = [
    cols.join(","),
    ...rows.map((r) => cols.map((c) => csvCell(r[c])).join(",")),
  ];
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export function TradesPage({ period, trades, onInspectTicker }: TradesPageProps) {
  const [tickerFilter, setTickerFilter] = useState("ALL");
  const [labelFilter, setLabelFilter] = useState("ALL");
  const [outcome, setOutcome] = useState("ALL");
  const [query, setQuery] = useState("");
  const [sortKey, setSortKey] = useState<SortKey>("entry_date");
  const [sortAsc, setSortAsc] = useState(true);

  const tickers = useMemo(() => Array.from(new Set(trades.map((t) => t.ticker))).sort(), [trades]);
  const labels = useMemo(() => Array.from(new Set(trades.map((t) => t.exit_label))).sort(), [trades]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return trades
      .filter((t) => (tickerFilter === "ALL" ? true : t.ticker === tickerFilter))
      .filter((t) => (labelFilter === "ALL" ? true : t.exit_label === labelFilter))
      .filter((t) => (outcome === "WIN" ? t.net_pnl > 0 : outcome === "LOSS" ? t.net_pnl <= 0 : true))
      .filter((t) =>
        !q ? true : `${t.ticker} ${t.entry_reason} ${t.exit_reason}`.toLowerCase().includes(q)
      )
      .sort((a, b) => {
        const av = a[sortKey];
        const bv = b[sortKey];
        const cmp = typeof av === "number" && typeof bv === "number"
          ? av - bv
          : String(av).localeCompare(String(bv));
        return sortAsc ? cmp : -cmp;
      });
  }, [trades, tickerFilter, labelFilter, outcome, query, sortKey, sortAsc]);

  const toggleSort = (key: SortKey) => {
    if (sortKey === key) setSortAsc((p) => !p);
    else { setSortKey(key); setSortAsc(key === "entry_date" || key === "ticker"); }
  };

  const netSum = filtered.reduce((acc, t) => acc + t.net_pnl, 0);
  const costSum = filtered.reduce((acc, t) => acc + t.total_costs, 0);
  const winCount = filtered.filter((t) => t.net_pnl > 0).length;

  const th = (key: SortKey, label: string, align: "left" | "right" = "left") => (
    <th className={cn("px-3 py-2 font-medium", align === "right" ? "text-right" : "text-left")}>
      <button
        type="button"
        onClick={() => toggleSort(key)}
        className="inline-flex items-center gap-1 text-[11px] text-[#9CA3AF] hover:text-[#E5E7EB]"
      >
        <span>{label}</span>
        {sortKey === key && (sortAsc ? <ArrowUp className="h-3 w-3" /> : <ArrowDown className="h-3 w-3" />)}
      </button>
    </th>
  );

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-2 md:grid-cols-4">
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">Filtered trades</div>
          <div className="tabular mt-1 text-lg font-semibold text-[#E5E7EB]">{filtered.length}</div>
        </div>
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">Winners / Losers</div>
          <div className="tabular mt-1 text-lg font-semibold text-[#E5E7EB]">
            <span className="text-[#22C55E]">{winCount}</span> /{" "}
            <span className="text-[#EF4444]">{filtered.length - winCount}</span>
          </div>
        </div>
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">Net P&L</div>
          <div className={cn("tabular mt-1 text-lg font-semibold", netSum > 0 ? "text-[#22C55E]" : netSum < 0 ? "text-[#EF4444]" : "text-[#E5E7EB]")}>
            {formatSignedINR(netSum)}
          </div>
        </div>
        <div className="rounded-md border border-[#1F2937] bg-[#121821] px-3 py-2.5">
          <div className="text-[11px] text-[#9CA3AF]">Total costs</div>
          <div className="tabular mt-1 text-lg font-semibold text-[#E5E7EB]">{formatINR(costSum)}</div>
        </div>
      </div>

      <Card>
        <CardHeader className="flex-wrap">
          <CardTitle>Trade Ledger ({period})</CardTitle>
          <div className="flex flex-wrap items-center gap-2">
            <select aria-label="Filter ticker" value={tickerFilter} onChange={(e) => setTickerFilter(e.target.value)} className="h-7 rounded border border-[#1F2937] bg-[#0B0F14] px-2 text-xs text-[#E5E7EB]">
              <option value="ALL">All tickers</option>
              {tickers.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
            <select aria-label="Filter exit label" value={labelFilter} onChange={(e) => setLabelFilter(e.target.value)} className="h-7 rounded border border-[#1F2937] bg-[#0B0F14] px-2 text-xs text-[#E5E7EB]">
              <option value="ALL">All exits</option>
              {labels.map((l) => <option key={l} value={l}>{l}</option>)}
            </select>
            <select aria-label="Filter outcome" value={outcome} onChange={(e) => setOutcome(e.target.value)} className="h-7 rounded border border-[#1F2937] bg-[#0B0F14] px-2 text-xs text-[#E5E7EB]">
              <option value="ALL">All outcomes</option>
              <option value="WIN">Winners only</option>
              <option value="LOSS">Losers only</option>
            </select>
            <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search ticker or reason…" className="h-7 rounded border border-[#1F2937] bg-[#0B0F14] px-2 text-xs text-[#E5E7EB] placeholder:text-[#6B7280]" />
            <Button size="sm" onClick={() => downloadCsv(filtered, `trades_${period}.csv`)} disabled={filtered.length === 0}>
              <Download className="h-3.5 w-3.5" /> CSV
            </Button>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          {filtered.length === 0 ? (
            <div className="p-4 text-xs text-[#9CA3AF]">No trades match the current filters.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[1000px] border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#1F2937]">
                    {th("ticker", "Ticker")}
                    {th("entry_date", "Entry")}
                    {th("exit_date", "Exit")}
                    {th("shares", "Shares", "right")}
                    {th("entry_price", "Entry ₹", "right")}
                    {th("exit_price", "Exit ₹", "right")}
                    {th("total_costs", "Costs", "right")}
                    {th("net_pnl", "Net P&L", "right")}
                    {th("return_pct", "Return", "right")}
                    {th("holding_days", "Days", "right")}
                    <th className="px-3 py-2 text-left text-[11px] font-medium text-[#9CA3AF]">Exit</th>
                  </tr>
                </thead>
                <tbody>
                  {filtered.map((tr) => (
                    <tr
                      key={`${tr.ticker}_${tr.entry_date}_${tr.exit_date}`}
                      onClick={() => onInspectTicker(tr.ticker)}
                      title={`Entry: ${tr.entry_reason}\nExit: ${tr.exit_reason}`}
                      className="cursor-pointer border-b border-[#1F2937]/60 last:border-b-0 hover:bg-[#1F2937]/30"
                    >
                      <td className="px-3 py-2 font-medium text-[#E5E7EB]">{tr.ticker}</td>
                      <td className="tabular px-3 py-2 text-[#E5E7EB]">{tr.entry_date}</td>
                      <td className="tabular px-3 py-2 text-[#E5E7EB]">{tr.exit_date}</td>
                      <td className="tabular px-3 py-2 text-right text-[#E5E7EB]">{tr.shares}</td>
                      <td className="tabular px-3 py-2 text-right text-[#E5E7EB]">{formatINR(tr.entry_price, true)}</td>
                      <td className="tabular px-3 py-2 text-right text-[#E5E7EB]">{formatINR(tr.exit_price, true)}</td>
                      <td className="tabular px-3 py-2 text-right text-[#9CA3AF]">{formatINR(tr.total_costs)}</td>
                      <td className={cn("tabular px-3 py-2 text-right font-medium", tr.net_pnl > 0 ? "text-[#22C55E]" : "text-[#EF4444]")}>{formatSignedINR(tr.net_pnl)}</td>
                      <td className={cn("tabular px-3 py-2 text-right", tr.return_pct > 0 ? "text-[#22C55E]" : "text-[#EF4444]")}>{formatPct(tr.return_pct)}</td>
                      <td className="tabular px-3 py-2 text-right text-[#9CA3AF]">{tr.holding_days}</td>
                      <td className="px-3 py-2"><Badge variant="neutral">{tr.exit_label}</Badge></td>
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
