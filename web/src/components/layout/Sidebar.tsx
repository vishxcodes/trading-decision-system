import {
  Activity,
  BarChart3,
  CandlestickChart,
  Layers,
  ListChecks,
  ShieldAlert,
  X,
} from "lucide-react";
import type { PageKey } from "@/types";
import { cn } from "@/lib/utils";

interface NavItem {
  key: PageKey;
  label: string;
  icon: typeof BarChart3;
}

const NAV_ITEMS: NavItem[] = [
  { key: "overview", label: "Overview", icon: BarChart3 },
  { key: "signals", label: "Signals", icon: Activity },
  { key: "stock", label: "Stock detail", icon: CandlestickChart },
  { key: "trades", label: "Trades", icon: ListChecks },
  { key: "factors", label: "Factors", icon: Layers },
  { key: "risk", label: "Risk & Method", icon: ShieldAlert },
];

interface SidebarProps {
  activePage: PageKey;
  onSelect: (page: PageKey) => void;
  open: boolean;
  onClose: () => void;
  lockLabel: string;
}

export function Sidebar({
  activePage,
  onSelect,
  open,
  onClose,
  lockLabel,
}: SidebarProps) {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-30 bg-black/60 lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-40 flex w-56 flex-col border-r border-[#1F2937] bg-[#0B0F14] transition-transform lg:static lg:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="flex h-14 items-center justify-between border-b border-[#1F2937] px-4">
          <div className="min-w-0">
            <div className="truncate text-sm font-semibold text-[#E5E7EB]">
              5-Factor System
            </div>
            <div className="truncate text-[11px] text-[#9CA3AF]">
              NSE Cash · Long-Only
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation"
            className="rounded p-1 text-[#9CA3AF] hover:bg-[#1F2937] hover:text-[#E5E7EB] lg:hidden"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 p-2" aria-label="Primary navigation">
          {NAV_ITEMS.map(({ key, label, icon: Icon }) => {
            const active = activePage === key;
            return (
              <button
                key={key}
                type="button"
                onClick={() => {
                  onSelect(key);
                  onClose();
                }}
                aria-current={active ? "page" : undefined}
                className={cn(
                  "flex w-full items-center gap-2.5 rounded border px-3 py-2 text-left text-xs font-medium transition-colors",
                  active
                    ? "border-[#3B82F6]/50 bg-[#3B82F6]/15 text-[#E5E7EB]"
                    : "border-transparent text-[#9CA3AF] hover:bg-[#121821] hover:text-[#E5E7EB]"
                )}
              >
                <Icon
                  className={cn(
                    "h-4 w-4 shrink-0",
                    active ? "text-[#3B82F6]" : "text-[#9CA3AF]"
                  )}
                />
                <span>{label}</span>
              </button>
            );
          })}
        </nav>

        <div className="border-t border-[#1F2937] p-3 text-[11px] leading-4 text-[#9CA3AF]">
          <div className="font-medium text-[#E5E7EB]">Data status</div>
          <div className="mt-0.5">{lockLabel}</div>
          <div className="mt-1">No live trading. Static JSON.</div>
        </div>
      </aside>
    </>
  );
}
