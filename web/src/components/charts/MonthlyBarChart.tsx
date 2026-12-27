import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { MonthlyRow } from "@/types";

interface MonthlyBarChartProps {
  monthly: MonthlyRow[];
  targetPct: number;
}

export function MonthlyBarChart({ monthly, targetPct }: MonthlyBarChartProps) {
  const chartData = monthly.map((m) => ({
    month: m.month.slice(2),
    fullMonth: m.month,
    retPct: Number((m.return_pct * 100).toFixed(2)),
  }));

  return (
    <div className="h-[220px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
          <CartesianGrid stroke="#1F2937" strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="month"
            tick={{ fill: "#9CA3AF", fontSize: 10 }}
            axisLine={{ stroke: "#1F2937" }}
            tickLine={false}
            interval="preserveStartEnd"
          />
          <YAxis
            tick={{ fill: "#9CA3AF", fontSize: 10 }}
            axisLine={{ stroke: "#1F2937" }}
            tickLine={false}
            tickFormatter={(v: number) => `${v}%`}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#0B0F14",
              border: "1px solid #1F2937",
              borderRadius: "4px",
              fontSize: "12px",
              color: "#E5E7EB",
            }}
            formatter={(value: number) => [
              `${value > 0 ? "+" : ""}${value.toFixed(2)}%`,
              "Return",
            ]}
            labelFormatter={(_, payload) =>
              String(payload?.[0]?.payload?.fullMonth ?? "")
            }
          />
          <ReferenceLine y={0} stroke="#374151" />
          <ReferenceLine
            y={targetPct * 100}
            stroke="#3B82F6"
            strokeDasharray="4 4"
            label={{
              value: `+${(targetPct * 100).toFixed(0)}% target`,
              fill: "#60A5FA",
              fontSize: 10,
              position: "insideTopRight",
            }}
          />
          <Bar dataKey="retPct" isAnimationActive={false}>
            {chartData.map((entry) => (
              <Cell
                key={entry.fullMonth}
                fill={
                  entry.retPct > 0
                    ? "#22C55E"
                    : entry.retPct < 0
                    ? "#EF4444"
                    : "#374151"
                }
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
