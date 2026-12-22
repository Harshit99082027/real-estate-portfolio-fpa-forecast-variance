# Real-Estate Portfolio FP&A Forecast and Variance Model

FP&A model for a commercial real-estate portfolio: monthly actual vs budget, NOI variance ranking, a backtested forecast, and downside/base/upside scenarios for annual budgeting and forecasting discussions.

## Data
**Simulated data, clearly labelled.** No client or company data is used. `analysis.py` generates a seeded simulated portfolio (seed 42): 12 properties across Gurugram, Bengaluru, Mumbai, Hyderabad, Pune and Chennai, 36 months (Jan 2023 to Dec 2025), 432 property-months. Rent per sq ft, occupancy, opex ratio and seasonality are simulated assumptions, not market observations.

## Method
- Monthly revenue = area x occupancy x rent per sq ft x seasonal factor; NOI = revenue minus operating expenses.
- Budget assumes opening occupancy and 4% annual rent growth; actuals drift with occupancy and opex noise, so variance analysis isolates where delivery fell short of plan.
- Forecast backtest: last 6 months predicted as same month prior year x 1.04, scored with MAPE.
- 2026 scenarios shock occupancy, rent growth and opex growth together and flow through the portfolio opex ratio to NOI, the same structure used for scenario analysis and option evaluation.

## Findings (simulated portfolio)
- Total NOI Rs 369.87 crore vs budget Rs 378.88 crore, a **-2.38% NOI variance** over 36 months.
- Backtest MAPE **3.71%** on the final 6 months, so the simple seasonal-growth forecast is usable for planning but not a substitute for lease-level inputs.
- Weakest property P01 at **-5.40%** vs budget; strongest P03 at **+1.24%**, showing variance is concentrated, not portfolio-wide.
- 2026 forecast NOI: downside **Rs 113.66 crore**, base **Rs 130.33 crore**, upside **Rs 140.26 crore**. The downside-to-base gap is the number a budget review should protect.

## Outputs
- `outputs/monthly_actual_vs_budget.csv` - property-month actual, budget and NOI variance.
- `outputs/property_variance_ranking.csv` - properties ranked by variance %.
- `outputs/forecast_scenarios_2026.csv` - scenario NOI.
- `outputs/summary.json` - headline metrics above.

## How to run
```bash
pip install -r requirements.txt
python analysis.py
```

## Limitations
Simulated rents and occupancy; no lease expiry, capex, tax, debt or valuation inputs; scenario shocks are judgemental, not estimated elasticities; forecast ignores known renewals and disposals. With real portfolio data the same code structure takes actual rent-roll and opex feeds.
