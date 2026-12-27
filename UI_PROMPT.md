# Task: Build a professional React frontend

## Before you start
- Commit and push the current work, then create a branch `ui`.
- Do not change strategy logic, parameters, official results or the `frozen` tag.
- Keep `app.py` (Streamlit) working as the fallback. *(Streamlit was later removed and replaced by React in `web/`.)*

## Architecture
- Python stays the only place where anything is calculated.
- Add `src/report/export_web.py`: it writes JSON files to `web/public/data/` from the existing reports, price CSVs and factor functions. Include 2025+ data only if `reports/equity_test.csv` exists. Add tests for this.
- `web/`: React, Vite, TypeScript, Tailwind CSS, shadcn/ui, lucide-react icons.
- Charts: TradingView Lightweight Charts v5 (`chart.addSeries`, `createSeriesMarkers`) for price, equity and drawdown; keep its attribution logo on. Recharts for monthly and ablation bars.
- No Express, database, login or live data. The site must run offline from the exported JSON.

## Design direction
A calm, dense research terminal, similar in structure to a QuantConnect backtest result page: key statistics on top, large charts, detail tables below.
- Dark theme: background near #0B0F14, cards #121821, thin borders #1F2937, one blue accent #3B82F6.
- Green #22C55E only for gains and BUY, red #EF4444 only for losses and SELL, amber #F59E0B for warnings. Always pair colour with a sign or label.
- Inter for text, tabular figures for numbers, right-aligned number columns.
- Indian number format (₹10,00,000). Consistent 8px spacing.
- No gradients, glow, glassmorphism, emojis or decorative animation.

## Layout
Left sidebar, top bar with period switch (Train, Validation, Test) and a "Historical simulation" badge.

1. **Overview:** return, CAGR, Sharpe, max drawdown, win rate, profit factor, each beside the benchmark where one exists. Equity vs benchmark chart, drawdown below it, monthly returns heatmap with the 2% target marked, halt date marked on the charts.
2. **Signals:** one card or row per stock with the five scores as -1/0/+1 chips, total out of 5, action and reason. If the run is halted, show an amber banner: signals would not be traded.
3. **Stock detail:** candlestick chart with BUY and SELL markers and stop price, factor score history below. Clicking a trade shows why it was entered and why it was exited.
4. **Trades:** sortable, filterable table with CSV download.
5. **Factors:** why each factor was chosen, official ablation beside the "post-test diagnostic" ablation, clearly labelled, and the sensitivity heatmap. State plainly which factors did not help.
6. **Risk & Method:** limits, sizing rule, costs, data splits, known limitations and what was left out.

## Quality
- Works at 1366px and 1920px wide, and does not break on a phone.
- Loading, empty and error states. Keyboard focus visible.
- Small typed components, no file over about 200 lines, no hardcoded result numbers.
- README: how to export and run. `npm run build` must pass with no type errors.

## Order of work
1. Export script and tests. Stop and show me.
2. App shell and Overview. Stop and show me a screenshot.
3. Signals and Stock detail.
4. Remaining pages and polish.

After each step, check that the numbers on screen match the report CSVs.
