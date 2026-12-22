"""Real-estate portfolio FP&A forecast and variance model.
Simulated portfolio data (seeded) - see README. No client data."""
import json, os
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
os.makedirs("outputs", exist_ok=True)
cities = ["Gurugram","Bengaluru","Mumbai","Hyderabad","Pune","Chennai"]
props=[]
for i in range(12):
    props.append(dict(property_id=f"P{i+1:02d}", city=cities[i%6],
        asset=["Office","Office","Retail","Industrial"][i%4],
        area_sqft=int(rng.integers(45000,220000)),
        base_rent_psf=float(rng.uniform(55,145)),
        occupancy=float(rng.uniform(0.78,0.97)),
        opex_ratio=float(rng.uniform(0.18,0.34))))
P=pd.DataFrame(props)
months=pd.period_range("2023-01","2025-12",freq="M")
rows=[]
for _,p in P.iterrows():
    occ=p.occupancy
    for t,m in enumerate(months):
        occ=float(np.clip(occ+rng.normal(0,0.008),0.68,0.99))
        rent=p.base_rent_psf*(1.045)**(t//12)*(1+rng.normal(0,0.004))
        seasonal=1+0.03*np.sin(2*np.pi*(m.month-1)/12)
        revenue=p.area_sqft*occ*rent*seasonal/1e7  # INR crore/month
        opex=revenue*p.opex_ratio*(1+rng.normal(0,0.05))*(1.03)**(t//12)
        budget_rev=p.area_sqft*p.occupancy*p.base_rent_psf*(1.04)**(t//12)/1e7
        budget_opex=budget_rev*p.opex_ratio
        rows.append(dict(month=str(m),property_id=p.property_id,city=p.city,asset=p.asset,
            occupancy=round(occ,4),rent_psf=round(rent,2),revenue_cr=round(revenue,4),
            opex_cr=round(opex,4),noi_cr=round(revenue-opex,4),
            budget_revenue_cr=round(budget_rev,4),budget_opex_cr=round(budget_opex,4),
            budget_noi_cr=round(budget_rev-budget_opex,4)))
df=pd.DataFrame(rows)
df["noi_variance_cr"]=df.noi_cr-df.budget_noi_cr
df["noi_variance_pct"]=df.noi_variance_cr/df.budget_noi_cr*100
df.to_csv("outputs/monthly_actual_vs_budget.csv",index=False)

# Backtest: forecast last 6 months from prior trend+seasonality per property (mean of same month prior year * growth)
errs=[]
for pid,g in df.groupby("property_id"):
    g=g.reset_index(drop=True)
    for t in range(30,36):
        pred=g.loc[t-12,"noi_cr"]*1.04
        errs.append(abs(pred-g.loc[t,"noi_cr"])/g.loc[t,"noi_cr"])
mape=float(np.mean(errs)*100)

# 12-month forecast with scenarios: occupancy/rent/opex shocks
last=df[df.month>="2025-07"].groupby("property_id").noi_cr.mean()
fc=[]
for scen,occ_shock,rent_g,opex_g in [("Downside",-0.05,0.01,0.08),("Base",0.0,0.045,0.04),("Upside",0.03,0.065,0.02)]:
    # approximate NOI sensitivity: revenue share ~ 1/(1-opex_ratio); use portfolio avg
    avg_opex_ratio=float((df.opex_cr/df.revenue_cr).mean())
    rev_mult=(1+occ_shock)*(1+rent_g); opex_mult=1+opex_g
    noi_mult=(rev_mult-avg_opex_ratio*opex_mult)/(1-avg_opex_ratio)
    annual=float(last.sum()*12*noi_mult)
    fc.append(dict(scenario=scen,forecast_noi_cr=round(annual,2),noi_multiplier=round(noi_mult,4)))
F=pd.DataFrame(fc); F.to_csv("outputs/forecast_scenarios_2026.csv",index=False)

by_prop=df.groupby(["property_id","city","asset"]).agg(noi_cr=("noi_cr","sum"),budget_noi_cr=("budget_noi_cr","sum"),avg_occupancy=("occupancy","mean")).reset_index()
by_prop["variance_pct"]=(by_prop.noi_cr-by_prop.budget_noi_cr)/by_prop.budget_noi_cr*100
by_prop=by_prop.sort_values("variance_pct")
by_prop.to_csv("outputs/property_variance_ranking.csv",index=False)

summary=dict(properties=12,months=36,rows=len(df),
 total_noi_cr=round(float(df.noi_cr.sum()),2),budget_noi_cr=round(float(df.budget_noi_cr.sum()),2),
 noi_variance_pct=round(float((df.noi_cr.sum()-df.budget_noi_cr.sum())/df.budget_noi_cr.sum()*100),2),
 backtest_mape_pct=round(mape,2),
 worst_property=by_prop.iloc[0].property_id,worst_variance_pct=round(float(by_prop.iloc[0].variance_pct),2),
 best_property=by_prop.iloc[-1].property_id,best_variance_pct=round(float(by_prop.iloc[-1].variance_pct),2),
 forecast=F.to_dict("records"))
json.dump(summary,open("outputs/summary.json","w"),indent=2)
print(json.dumps(summary,indent=2))
