import { Menu } from "lucide-react";
import type { PeriodKey } from "@/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

const PERIOD_LABELS: Record<PeriodKey, string> = {
  train: "Train",
  validation: "Validation",
  test: "Test",
};

interface TopBarProps {
  title: string;
  availablePeriods: PeriodKey[];
  period: PeriodKey;
  periodRange: string;
  onPeriodChange: (period: PeriodKey) => void;
  onOpenMenu: () => void;
}

export function TopBar({
  title,
  availablePeriods,
  period,
  periodRange,
  onPeriodChange,
  onOpenMenu,
}: TopBarProps) {
  return (
    <header className="flex min-h-14 flex-wrap items-center justify-between gap-2 border-b border-[#1F2937] bg-[#0B0F14] px-4 py-2">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onOpenMenu}
          aria-label="Open navigation"
          className="rounded border border-[#1F2937] p-1.5 text-[#9CA3AF] hover:bg-[#121821] hover:text-[#E5E7EB] lg:hidden"
        >
          <Menu className="h-4 w-4" />
        </button>
        <div>
          <h1 className="text-sm font-semibold text-[#E5E7EB]">{title}</h1>
          <p className="tabular text-[11px] text-[#9CA3AF]">{periodRange}</p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <div
          className="inline-flex rounded border border-[#1F2937] bg-[#121821] p-0.5"
          role="group"
          aria-label="Backtest period"
        >
          {availablePeriods.map((p) => (
            <Button
              key={p}
              size="sm"
              variant={period === p ? "active" : "ghost"}
              onClick={() => onPeriodChange(p)}
              aria-pressed={period === p}
            >
              {PERIOD_LABELS[p]}
            </Button>
          ))}
        </div>
        <Badge variant="accent">Historical simulation</Badge>
      </div>
    </header>
  );
}
