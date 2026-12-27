import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { AblationRow } from "@/types";

interface AblationBarChartProps {
  official: AblationRow[];
  diagnostic: AblationRow[];
}

export function AblationBarChart({
  official,
  diagnostic,
}: AblationBarChartProps) {
  const diagMap = new Map(diagnostic.map((r) => [r.variant, r]));
  const data = official.map((r) => ({
    name: r.variant === "ALL_5" ? "ALL 5" : `-${r.variant.replace("WITHOUT_", "")}`,
    official: Number((r.total_return * 100).toFixed(2)),
    diagnostic: diagMap.has(r.variant)
      ? Number(((diagMap.get(r.variant)?.total_return ?? 0) * 100).toFixed(2))
      : undefined,
  }));

  return (
    <div className="h-[260px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 16, left: -8, bottom: 0 }}>
          <CartesianGrid stroke="#1F2937" strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="name"
            tick={{ fill: "#9CA3AF", fontSize: 11 }}
            axisLine={{ stroke: "#1F2937" }}
            tickLine={false}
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
            formatter={(val: number, name: string) => [
              `${val > 0 ? "+" : ""}${val.toFixed(2)}%`,
              name,
            ]}
          />
          <Legend wrapperStyle={{ fontSize: "11px", color: "#9CA3AF" }} />
          <ReferenceLine y={0} stroke="#374151" />
          <Bar
            dataKey="official"
            name="Official (halt ON)"
            fill="#3B82F6"
            isAnimationActive={false}
          />
          {diagnostic.length > 0 && (
            <Bar
              dataKey="diagnostic"
              name="Post-test diagnostic (halt OFF)"
              fill="#6B7280"
              isAnimationActive={false}
            />
          )}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
