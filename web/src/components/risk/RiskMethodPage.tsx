import type { ManifestData } from "@/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatINR, formatPct } from "@/lib/format";

interface RiskMethodPageProps {
  manifest: ManifestData;
}

export function RiskMethodPage({ manifest }: RiskMethodPageProps) {
  const { config, limitations, exclusions } = manifest;
  const roundTrip = (config.costs.charges_per_side + config.costs.slippage_per_side) * 2;

  const riskRows = [
    ["Starting capital (per period)", formatINR(config.risk.capital)],
    ["Max risk per trade", `${(config.risk.risk_per_trade * 100).toFixed(1)}% of prev close equity`],
    ["Max position size cap", `${(config.risk.max_position_pct * 100).toFixed(0)}% of equity`],
    ["Max concurrent positions", `${config.risk.max_positions} stocks`],
    ["Initial fixed stop loss", `buy_price − ${config.risk.atr_stop_multiple.toFixed(1)} × ATR14 (signal day)`],
    ["Monthly profit target", `+${(config.risk.monthly_target * 100).toFixed(0)}% (blocks new entries until next month)`],
    ["Overall drawdown limit", `-${(config.risk.max_drawdown * 100).toFixed(0)}% from peak (liquidates next open & halts)`],
    ["Buy / Exit score thresholds", `BUY ≥ ${config.engine.buy_threshold} | SELL ≤ ${config.engine.exit_threshold}`],
  ];

  const costRows = [
    ["Charges per side (assumption)", formatPct(config.costs.charges_per_side, 2, false)],
    ["Slippage per side (assumption)", formatPct(config.costs.slippage_per_side, 2, false)],
    ["Total round-trip cost", formatPct(roundTrip, 2, false)],
  ];

  const splitRows = [
    ["Warm-up (indicators only)", `${config.data.start_date} to 2017-12-31`],
    ["Train", `${config.periods.train[0]} to ${config.periods.train[1]}`],
    ["Validation", `${config.periods.validation[0]} to ${config.periods.validation[1]}`],
    ["Test (locked until frozen)", `${config.periods.test[0]} to ${config.periods.test[1]}`],
    ["Price adjustment", config.data.auto_adjust ? "Split & dividend adjusted (auto_adjust=true)" : "Unadjusted"],
  ];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Risk Limits & Sizing Rules</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            {riskRows.map(([k, v]) => (
              <div key={k} className="flex justify-between gap-4 border-b border-[#1F2937] pb-1.5 last:border-b-0">
                <span className="text-[#9CA3AF]">{k}</span>
                <span className="tabular text-right font-medium text-[#E5E7EB]">{v}</span>
              </div>
            ))}
            <div className="mt-2 rounded border border-[#1F2937] bg-[#0B0F14] p-2.5 text-[11px] leading-4 text-[#9CA3AF]">
              <span className="font-medium text-[#E5E7EB]">Sizing formula:</span>{" "}
              shares = min(floor(1% equity / risk_per_share), floor(20% equity / cost_per_share), floor(cash / cost_per_share)), where risk_per_share includes the stop distance, buy charge, and estimated sell slippage + charge at the stop.
            </div>
          </CardContent>
        </Card>

        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Execution Costs (Flat Assumptions)</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {costRows.map(([k, v]) => (
                <div key={k} className="flex justify-between gap-4 border-b border-[#1F2937] pb-1.5 last:border-b-0">
                  <span className="text-[#9CA3AF]">{k}</span>
                  <span className="tabular font-medium text-[#E5E7EB]">{v}</span>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Data Splits & Timing</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {splitRows.map(([k, v]) => (
                <div key={k} className="flex justify-between gap-4 border-b border-[#1F2937] pb-1.5 last:border-b-0">
                  <span className="text-[#9CA3AF]">{k}</span>
                  <span className="tabular text-right font-medium text-[#E5E7EB]">{v}</span>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Known Limitations</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2 text-xs text-[#E5E7EB]">
              {limitations.map((item) => (
                <li key={item} className="flex items-start gap-2 border-b border-[#1F2937]/60 pb-2 last:border-b-0 last:pb-0">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[#F59E0B]" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>What Was Left Out (and Why)</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            {exclusions.map((ex) => (
              <div key={ex.item} className="border-b border-[#1F2937]/60 pb-2 last:border-b-0 last:pb-0">
                <div className="font-medium text-[#E5E7EB]">{ex.item}</div>
                <div className="mt-0.5 text-[#9CA3AF]">{ex.reason}</div>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
