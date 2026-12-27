import { cn } from "@/lib/utils";

interface ScoreChipProps {
  value: number;
  label?: string;
}

export function ScoreChip({ value, label }: ScoreChipProps) {
  const text = value > 0 ? `+${value}` : `${value}`;
  return (
    <span
      className={cn(
        "tabular inline-flex items-center justify-center gap-1 rounded border px-1.5 py-0.5 text-[11px] font-medium leading-4",
        value > 0
          ? "border-[#22C55E]/40 bg-[#22C55E]/10 text-[#22C55E]"
          : value < 0
          ? "border-[#EF4444]/40 bg-[#EF4444]/10 text-[#EF4444]"
          : "border-[#1F2937] bg-[#0B0F14] text-[#9CA3AF]"
      )}
    >
      {label && <span className="text-[#9CA3AF]">{label}</span>}
      <span>{text}</span>
    </span>
  );
}
