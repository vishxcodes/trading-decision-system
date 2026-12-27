import { useEffect, useRef } from "react";
import {
  ColorType,
  createChart,
  createSeriesMarkers,
  LineSeries,
  LineStyle,
  type Time,
} from "lightweight-charts";
import type { EquityPoint } from "@/types";
import { formatINR } from "@/lib/format";

interface EquityChartProps {
  data: EquityPoint[];
  haltDate: string | null;
}

export function EquityChart({ data, haltDate }: EquityChartProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || data.length === 0) return;

    const chart = createChart(el, {
      height: 300,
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
      crosshair: {
        vertLine: { color: "#374151", labelBackgroundColor: "#1F2937" },
        horzLine: { color: "#374151", labelBackgroundColor: "#1F2937" },
      },
      localization: {
        priceFormatter: (price: number) => formatINR(price),
      },
    });

    const benchSeries = chart.addSeries(LineSeries, {
      color: "#6B7280",
      lineWidth: 2,
      lineStyle: LineStyle.Dashed,
      title: "Benchmark",
    });
    benchSeries.setData(
      data.map((pt) => ({ time: pt.time as Time, value: pt.benchmark }))
    );

    const strategySeries = chart.addSeries(LineSeries, {
      color: "#3B82F6",
      lineWidth: 2,
      title: "Strategy",
    });
    strategySeries.setData(
      data.map((pt) => ({ time: pt.time as Time, value: pt.equity }))
    );

    if (haltDate) {
      createSeriesMarkers(strategySeries, [
        {
          time: haltDate as Time,
          position: "aboveBar",
          color: "#F59E0B",
          shape: "arrowDown",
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
  }, [data, haltDate]);

  return (
    <div
      ref={containerRef}
      className="w-full"
      aria-label="Equity curve versus equal-weight benchmark"
    />
  );
}
