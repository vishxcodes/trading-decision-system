import { useEffect, useRef } from "react";
import {
  CandlestickSeries,
  ColorType,
  createChart,
  createSeriesMarkers,
  LineStyle,
  type SeriesMarker,
  type Time,
} from "lightweight-charts";
import type { StockBar, TradeRow } from "@/types";
import { formatINR } from "@/lib/format";

interface CandlestickTradeChartProps {
  bars: StockBar[];
  trades: TradeRow[];
  selectedTrade: TradeRow | null;
}

export function CandlestickTradeChart({
  bars,
  trades,
  selectedTrade,
}: CandlestickTradeChartProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || bars.length === 0) return;

    const chart = createChart(el, {
      height: 360,
      layout: {
        background: { type: ColorType.Solid, color: "#121821" },
        textColor: "#9CA3AF",
        fontFamily: "Inter, system-ui, sans-serif",
        attributionLogo: true,
      },
      grid: {
        vertLines: { color: "#1F2937" },
        horzLines: { color: "#1F2937" },
      },
      rightPriceScale: { borderColor: "#1F2937" },
      timeScale: { borderColor: "#1F2937" },
      localization: {
        priceFormatter: (price: number) => formatINR(price, true),
      },
    });

    const candleSeries = chart.addSeries(CandlestickSeries, {
      upColor: "#22C55E",
      downColor: "#EF4444",
      borderVisible: false,
      wickUpColor: "#22C55E",
      wickDownColor: "#EF4444",
    });

    candleSeries.setData(
      bars.map((b) => ({
        time: b.time as Time,
        open: b.open,
        high: b.high,
        low: b.low,
        close: b.close,
      }))
    );

    const markers: SeriesMarker<Time>[] = [];
    for (const tr of trades) {
      markers.push({
        time: tr.entry_date as Time,
        position: "belowBar",
        color: "#22C55E",
        shape: "arrowUp",
        text: "BUY",
      });
      markers.push({
        time: tr.exit_date as Time,
        position: "aboveBar",
        color: "#EF4444",
        shape: "arrowDown",
        text: tr.exit_label === "SIGNAL" ? "SELL" : tr.exit_label,
      });
    }
    markers.sort((a, b) => String(a.time).localeCompare(String(b.time)));
    createSeriesMarkers(candleSeries, markers);

    if (selectedTrade) {
      candleSeries.createPriceLine({
        price: selectedTrade.stop_price,
        color: "#F59E0B",
        lineWidth: 1,
        lineStyle: LineStyle.Dotted,
        axisLabelVisible: true,
        title: `Stop ${formatINR(selectedTrade.stop_price, true)}`,
      });
      candleSeries.createPriceLine({
        price: selectedTrade.entry_price,
        color: "#3B82F6",
        lineWidth: 1,
        lineStyle: LineStyle.Dashed,
        axisLabelVisible: true,
        title: `Entry ${formatINR(selectedTrade.entry_price, true)}`,
      });
    }

    chart.timeScale().fitContent();

    const observer = new ResizeObserver((entries) => {
      const width = entries[0]?.contentRect.width;
      if (width && width > 0) chart.applyOptions({ width });
    });
    observer.observe(el);

    return () => {
      observer.disconnect();
      chart.remove();
    };
  }, [bars, trades, selectedTrade]);

  return (
    <div
      ref={containerRef}
      className="w-full"
      aria-label="Stock candlestick chart with BUY, SELL, and stop markers"
    />
  );
}
