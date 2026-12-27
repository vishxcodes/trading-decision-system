import { useEffect, useState } from "react";
import type { ManifestConfig, PeriodKey, StockDetailData, TradeRow } from "@/types";
import { useJsonData } from "@/hooks/useData";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { CandlestickTradeChart } from "@/components/charts/CandlestickTradeChart";
import { FactorScoreChart } from "@/components/charts/FactorScoreChart";
import { ScoreChip } from "@/components/signals/ScoreChip";
import { TradeDetailCard } from "@/components/stock/TradeDetailCard";
import { StockTradesTable } from "@/components/stock/StockTradesTable";
import { formatINR } from "@/lib/format";

interface StockDetailPageProps {
  tickers: string[];
  ticker: string;
  onSelectTicker: (ticker: string) => void;
  period: PeriodKey;
  periodRange: [string, string];
  config: ManifestConfig;
}

export function StockDetailPage({
  tickers,
  ticker,
  onSelectTicker,
  period,
  periodRange,
  config,
}: StockDetailPageProps) {
  const { data, loading, error } = useJsonData<StockDetailData>(
    `/data/stocks/${ticker}.json`
  );
  const [selectedTradeKey, setSelectedTradeKey] = useState<string | null>(null);

  const [start, end] = periodRange;
  const bars = (data?.bars ?? []).filter((b) => b.time >= start && b.time <= end);
  const factors = (data?.factors ?? []).filter((f) => f.time >= start && f.time <= end);
  const trades = (data?.trades ?? []).filter((t) => t.period === period);

  useEffect(() => {
    const last = trades[trades.length - 1];
    setSelectedTradeKey(last ? `${last.entry_date}_${last.exit_date}` : null);
  }, [ticker, period, trades.length]);

  const selectedTrade: TradeRow | null =
    trades.find((t) => `${t.entry_date}_${t.exit_date}` === selectedTradeKey) ??
    trades[trades.length - 1] ??
    null;

  const selectedKey = selectedTrade
    ? `${selectedTrade.entry_date}_${selectedTrade.exit_date}`
    : null;
  const latestFactor = factors[factors.length - 1] ?? null;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-1.5" role="group" aria-label="Select ticker">
        {tickers.map((t) => (
          <Button
            key={t}
            size="sm"
            variant={t === ticker ? "active" : "outline"}
            onClick={() => onSelectTicker(t)}
          >
            {t.replace(".NS", "")}
          </Button>
        ))}
      </div>

      {error && (
        <div className="rounded-md border border-[#EF4444]/40 bg-[#EF4444]/10 p-4 text-xs text-[#FCA5A5]">
          Failed to load {ticker}: {error}
        </div>
      )}

      {loading && (
        <div className="rounded-md border border-[#1F2937] bg-[#121821] p-6 text-xs text-[#9CA3AF]">
          Loading {ticker} history…
        </div>
      )}

      {!loading && !error && data && (
        <>
          <Card>
            <CardHeader>
              <CardTitle>
                {ticker} — Price & Trade Markers ({start} to {end})
              </CardTitle>
              <div className="flex flex-wrap items-center gap-3 text-[11px] text-[#9CA3AF]">
                <span className="text-[#22C55E]">▲ BUY</span>
                <span className="text-[#EF4444]">▼ SELL / STOP</span>
                {selectedTrade && (
                  <span className="tabular text-[#F59E0B]">
                    Selected stop: {formatINR(selectedTrade.stop_price, true)}
                  </span>
                )}
              </div>
            </CardHeader>
            <CardContent className="p-2">
              <CandlestickTradeChart
                bars={bars}
                trades={trades}
                selectedTrade={selectedTrade}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Daily Factor Score Total (-5 to +5)</CardTitle>
              {latestFactor && (
                <div className="flex flex-wrap items-center gap-1.5">
                  <ScoreChip label="T" value={latestFactor.trend} />
                  <ScoreChip label="M" value={latestFactor.momentum} />
                  <ScoreChip label="V" value={latestFactor.volume} />
                  <ScoreChip label="R" value={latestFactor.volatility} />
                  <ScoreChip label="S" value={latestFactor.session} />
                </div>
              )}
            </CardHeader>
            <CardContent className="p-2">
              <FactorScoreChart
                factors={factors}
                buyThreshold={config.engine.buy_threshold}
                exitThreshold={config.engine.exit_threshold}
              />
            </CardContent>
          </Card>

          <TradeDetailCard trade={selectedTrade} />

          <StockTradesTable
            ticker={ticker}
            period={period}
            trades={trades}
            selectedKey={selectedKey}
            onSelectTrade={setSelectedTradeKey}
          />
        </>
      )}
    </div>
  );
}
