import { useEffect, useState } from "react";
import type {
  FactorsData,
  ManifestData,
  MetricsMap,
  PageKey,
  PeriodData,
  PeriodKey,
  SignalsData,
} from "@/types";
import { useJsonData } from "@/hooks/useData";
import { Sidebar } from "@/components/layout/Sidebar";
import { TopBar } from "@/components/layout/TopBar";
import { OverviewPage } from "@/components/overview/OverviewPage";
import { SignalsPage } from "@/components/signals/SignalsPage";
import { StockDetailPage } from "@/components/stock/StockDetailPage";
import { TradesPage } from "@/components/trades/TradesPage";
import { FactorsPage } from "@/components/factors/FactorsPage";
import { RiskMethodPage } from "@/components/risk/RiskMethodPage";

const PAGE_TITLES: Record<PageKey, string> = {
  overview: "Overview",
  signals: "Signals",
  stock: "Stock Detail",
  trades: "Trades",
  factors: "Factors",
  risk: "Risk & Method",
};

export default function App() {
  const [activePage, setActivePage] = useState<PageKey>("overview");
  const [period, setPeriod] = useState<PeriodKey>("test");
  const [selectedTicker, setSelectedTicker] = useState<string>("RELIANCE.NS");
  const [menuOpen, setMenuOpen] = useState(false);

  const manifestState = useJsonData<ManifestData>("/data/manifest.json");
  const metricsState = useJsonData<MetricsMap>("/data/metrics.json");
  const signalsState = useJsonData<SignalsData>("/data/signals.json");
  const factorsState = useJsonData<FactorsData>("/data/factors.json");

  useEffect(() => {
    if (manifestState.data) {
      const avail = manifestState.data.available_periods;
      if (!avail.includes(period)) setPeriod(avail[avail.length - 1] ?? "validation");
      if (!manifestState.data.tickers.includes(selectedTicker)) {
        setSelectedTicker(manifestState.data.tickers[0] ?? "RELIANCE.NS");
      }
    }
  }, [manifestState.data, period, selectedTicker]);

  const periodUrl =
    manifestState.data && manifestState.data.available_periods.includes(period)
      ? `/data/periods/${period}.json`
      : null;
  const periodState = useJsonData<PeriodData>(periodUrl);

  const loading =
    manifestState.loading ||
    metricsState.loading ||
    periodState.loading ||
    (activePage === "signals" && signalsState.loading) ||
    (activePage === "factors" && factorsState.loading);
  const error =
    manifestState.error ||
    metricsState.error ||
    periodState.error ||
    (activePage === "signals" ? signalsState.error : null) ||
    (activePage === "factors" ? factorsState.error : null);

  const manifest = manifestState.data;
  const periodMetrics = metricsState.data?.[period];
  const periodData = periodState.data;

  const lockLabel = manifest?.final_unlocked
    ? "Test unlocked (2025–2026)"
    : `Test locked (≤ ${manifest?.lock_cutoff_date ?? "2024-12-31"})`;

  const periodRange = periodMetrics
    ? `${periodMetrics.strategy.start_date} to ${periodMetrics.strategy.end_date}`
    : "Loading period…";

  const handleInspectTicker = (ticker: string) => {
    setSelectedTicker(ticker);
    setActivePage("stock");
  };

  return (
    <div className="flex min-h-screen bg-[#0B0F14] text-[#E5E7EB]">
      <Sidebar
        activePage={activePage}
        onSelect={setActivePage}
        open={menuOpen}
        onClose={() => setMenuOpen(false)}
        lockLabel={lockLabel}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar
          title={PAGE_TITLES[activePage]}
          availablePeriods={manifest?.available_periods ?? []}
          period={period}
          periodRange={periodRange}
          onPeriodChange={setPeriod}
          onOpenMenu={() => setMenuOpen(true)}
        />

        <main className="mx-auto w-full max-w-[1600px] flex-1 p-4">
          {error && (
            <div
              role="alert"
              className="rounded-md border border-[#EF4444]/40 bg-[#EF4444]/10 p-4 text-xs text-[#FCA5A5]"
            >
              Unable to load exported data: {error}. Run{" "}
              <code className="text-[#E5E7EB]">python3 -m src.report.export_web</code>{" "}
              and refresh.
            </div>
          )}

          {!error && loading && (
            <div className="rounded-md border border-[#1F2937] bg-[#121821] p-6 text-xs text-[#9CA3AF]">
              Loading historical simulation data…
            </div>
          )}

          {!error && !loading && manifest && periodMetrics && periodData && activePage === "overview" && (
            <OverviewPage
              periodData={periodData}
              strategy={periodMetrics.strategy}
              benchmark={periodMetrics.benchmark}
              config={manifest.config}
            />
          )}

          {!error && !loading && signalsState.data && activePage === "signals" && (
            <SignalsPage data={signalsState.data} onInspectTicker={handleInspectTicker} />
          )}

          {!error && !loading && manifest && periodMetrics && activePage === "stock" && (
            <StockDetailPage
              tickers={manifest.tickers}
              ticker={selectedTicker}
              onSelectTicker={setSelectedTicker}
              period={period}
              periodRange={[periodMetrics.strategy.start_date, periodMetrics.strategy.end_date]}
              config={manifest.config}
            />
          )}

          {!error && !loading && periodData && activePage === "trades" && (
            <TradesPage
              period={period}
              trades={periodData.trades}
              onInspectTicker={handleInspectTicker}
            />
          )}

          {!error && !loading && manifest && factorsState.data && activePage === "factors" && (
            <FactorsPage
              data={factorsState.data}
              factorMeta={manifest.factor_meta}
              config={manifest.config}
            />
          )}

          {!error && !loading && manifest && activePage === "risk" && (
            <RiskMethodPage manifest={manifest} />
          )}
        </main>
      </div>
    </div>
  );
}
