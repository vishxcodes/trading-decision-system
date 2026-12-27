import { useEffect, useRef } from "react";
import {
  ColorType,
  createChart,
  HistogramSeries,
  LineStyle,
  type Time,
} from "lightweight-charts";
import type { StockFactorRow } from "@/types";

interface FactorScoreChartProps {
  factors: StockFactorRow[];
  buyThreshold: number;
  exitThreshold: number;
}

export function FactorScoreChart({
  factors,
  buyThreshold,
  exitThreshold,
}: FactorScoreChartProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || factors.length === 0) return;

    const chart = createChart(el, {
      height: 180,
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
    });

    const hist = chart.addSeries(HistogramSeries, {
      priceFormat: { type: "price", precision: 0, minMove: 1 },
    });

    hist.setData(
      factors.map((f) => ({
        time: f.time as Time,
        value: f.total,
        color:
          f.total >= buyThreshold
            ? "#22C55E"
            : f.total <= exitThreshold
            ? "#EF4444"
            : "#4B5563",
      }))
    );

    hist.createPriceLine({
      price: buyThreshold,
      color: "#22C55E",
      lineWidth: 1,
      lineStyle: LineStyle.Dotted,
      axisLabelVisible: true,
      title: `BUY ≥ ${buyThreshold}`,
    });
    hist.createPriceLine({
      price: exitThreshold,
      color: "#EF4444",
      lineWidth: 1,
      lineStyle: LineStyle.Dotted,
      axisLabelVisible: true,
      title: `SELL ≤ ${exitThreshold}`,
    });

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
  }, [factors, buyThreshold, exitThreshold]);

  return (
    <div
      ref={containerRef}
      className="w-full"
      aria-label="Daily weighted factor total score history"
    />
  );
}
