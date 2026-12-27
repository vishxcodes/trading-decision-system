import { useEffect, useRef } from "react";
import {
  AreaSeries,
  ColorType,
  createChart,
  createSeriesMarkers,
  LineSeries,
  LineStyle,
  type Time,
} from "lightweight-charts";
import type { EquityPoint } from "@/types";

interface DrawdownChartProps {
  data: EquityPoint[];
  haltDate: string | null;
  maxDrawdownLimit: number;
}

export function DrawdownChart({
  data,
  haltDate,
  maxDrawdownLimit,
}: DrawdownChartProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || data.length === 0) return;

    const chart = createChart(el, {
      height: 190,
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
      rightPriceScale: {
        borderColor: "#1F2937",
      },
      timeScale: {
        borderColor: "#1F2937",
      },
      localization: {
        priceFormatter: (price: number) => `${price.toFixed(2)}%`,
      },
    });

    const benchDd = chart.addSeries(LineSeries, {
      color: "#6B7280",
      lineWidth: 1,
      lineStyle: LineStyle.Dashed,
      title: "Bench DD",
    });
    benchDd.setData(
      data.map((pt) => ({
        time: pt.time as Time,
        value: Number((pt.benchmark_drawdown * 100).toFixed(4)),
      }))
    );

    const stratDd = chart.addSeries(AreaSeries, {
      lineColor: "#EF4444",
      topColor: "rgba(239, 68, 68, 0.08)",
      bottomColor: "rgba(239, 68, 68, 0.20)",
      lineWidth: 2,
      title: "Strategy DD",
    });
    stratDd.setData(
      data.map((pt) => ({
        time: pt.time as Time,
        value: Number((pt.drawdown * 100).toFixed(4)),
      }))
    );

    stratDd.createPriceLine({
      price: -maxDrawdownLimit * 100,
      color: "#F59E0B",
      lineWidth: 1,
      lineStyle: LineStyle.Dotted,
      axisLabelVisible: true,
      title: `-${(maxDrawdownLimit * 100).toFixed(0)}% halt`,
    });

    if (haltDate) {
      createSeriesMarkers(stratDd, [
        {
          time: haltDate as Time,
          position: "belowBar",
          color: "#F59E0B",
          shape: "arrowUp",
          text: `Halt ${haltDate}`,
        },
      ]);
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
  }, [data, haltDate, maxDrawdownLimit]);

  return (
    <div
      ref={containerRef}
      className="w-full"
      aria-label="Strategy and benchmark drawdown chart"
    />
  );
}
