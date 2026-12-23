"""The two tests from PLAN.md. `--blind` shows what they could detect without showing any result."""
import json, sys
import numpy as np, pandas as pd

LITHIUM = ["sqm_south", "albemarle"]; ALL = ["sqm_north"] + LITHIUM

def ponds(cols=ALL, path="data/pond_months.csv"):
    t = pd.read_csv(path, index_col=0); t.index = pd.PeriodIndex(t.index, freq="M")
    return t[cols].interpolate(limit=3, limit_area="inside").sum(axis=1, min_count=len(cols))

def growth(area):
    a = np.log(area.rolling(3).mean()); return a - a.shift(12)

def exports():
    t = pd.read_csv("data/exports_comtrade.csv", dtype={"month": str}).set_index("month").kg.astype(float)
    t.index = pd.PeriodIndex(t.index, freq="M"); return t.sort_index()

def table(x, delay):
    e = np.log(exports().rolling(12).sum())
    return pd.DataFrame({"x": x, "y": e.shift(-(delay + 6)) - e, "usual": e - e.shift(12)}).dropna()

def slope(t, x=None):
    X = np.column_stack([np.ones(len(t)), t.x if x is None else x, t.usual]); return np.linalg.lstsq(X, t.y, rcond=None)[0][1]

def shifted(v, f):
    """Slide the series along the calendar by at least 12 months, wrapping around."""
    v = np.asarray(v); return np.array([f(np.roll(v, k)) for k in range(12, len(v) - 11)])

def judge(value, fake):
    lo, hi = value - np.quantile(fake - fake.mean(), [.95, .05])
    return {"value": value, "low": lo, "high": hi, "beats": float((fake < value).mean())}

def forecast(t, delay, need=60):
    """At each month use only outcomes already complete, then compare typical errors."""
    miss = []
    for i, now in enumerate(t.index):
        past = t[t.index + (delay + 6) <= now]
        if len(past) < need: continue
        out = [now]
        for c in (["usual"], ["x", "usual"]):
            b = np.linalg.lstsq(np.column_stack([np.ones(len(past)), past[c]]), past.y, rcond=None)[0]
            out.append(t.y[now] - b @ np.r_[1, t.loc[now, c].astype(float)])
        miss.append(out)
    m = pd.DataFrame(miss, columns=["month", "without", "with"]).set_index("month"); r = np.sqrt((m ** 2).mean())
    return {"n": len(m), "first": str(m.index[0]), "rmse_without": r["without"], "rmse_with": r["with"]}

def supply(x, delay):
    t = table(x, delay); return t, judge(slope(t), shifted(t.x, lambda v: slope(t, v)))

def spread(names=("SQM", "ALB")):
    d = pd.read_csv("data/stocks.csv", index_col=0, parse_dates=True)
    o = d[[c for c in d if c.endswith("_open")]].dropna(subset=["SPY_open"]); o = o.groupby(o.index.to_period("M")).first()
    r = o.shift(-1) / o - 1                       # first open to the next month's first open
    return (r[[n + "_open" for n in names]].mean(axis=1, skipna=False) - r.SPY_open).dropna()

def positions(x):
    """-1 bets against lithium. The position for month m uses pond growth measured to month m - 2."""
    usual = x.expanding(12).median().shift(1); p = -np.sign(x - usual); return p.shift(2).dropna()

def net(p, r):
    p = np.asarray(p, float); flips = np.abs(np.diff(np.r_[0, p])); return p * r - flips * 0.002   # two sides, 0.10% each way

def trade(x, names=("SQM", "ALB"), start="2015-02"):
    r = spread(names); r = r[r.index >= pd.Period(start)]; p = positions(x).reindex(r.index); ok = p.notna(); p, r = p[ok], r[ok]
    n = net(p, r.values); half = len(n) // 2
    out = judge(n.mean(), shifted(p, lambda v: net(v, r.values).mean()))
    out.update(months=len(n), first=str(r.index[0]), last=str(r.index[-1]), first_half=n[:half].mean(), second_half=n[half:].mean(),
               before_costs=float((p.values * r.values).mean()), flips=int((np.diff(p) != 0).sum()), against=int((p < 0).sum()))
    return out, pd.DataFrame({"position": p, "spread": r, "net": n})

if __name__ == "__main__":
    x = growth(ponds())
    if "--blind" in sys.argv:
        t = table(x, 24); fake = shifted(t.x, lambda v: slope(t, v)); fake = fake - fake.mean()
        r = spread(); r = r[r.index >= pd.Period("2015-02")]
        print(f"Supply: {len(t)} months, {t.index[0]} to {t.index[-1]}. Pond growth has a spread (sd) of {t.x.std():.2f}.")
        print(f"  needed to beat 95% of shifted versions: a slope of about {np.quantile(fake, .95):.2f}; found 4 times in 5 if the true slope is {np.quantile(fake, .95) + .84 * fake.std():.2f}")
        print(f"Trade: {len(r)} months, {r.index[0]} to {r.index[-1]}. Monthly spread sd {r.std() * 100:.1f}%.")
        print(f"  found 4 times in 5 only if it earns about {2.49 * r.std() / len(r) ** .5 * 100:.1f}% a month")
        sys.exit()
    res = {}; t, main = supply(x, 24); main.update(months=len(t), first=str(t.index[0]), last=str(t.index[-1])); fc = forecast(t, 24)
    res["supply"] = main; res["forecast"] = fc
    res["supply_answer"] = ("Yes" if main["value"] > 0 and main["beats"] >= .95 and fc["rmse_with"] < fc["rmse_without"] else "No" if main["high"] < .3 else "Can't tell")
    tr, book = trade(x); res["trade"] = tr; book.to_csv("output/trade_months.csv")
    res["trade_answer"] = ("Yes" if tr["value"] > 0 and tr["beats"] >= .95 and min(tr["first_half"], tr["second_half"]) > 0 else "No" if tr["high"] < .005 else "Can't tell")
    checks = {f"delay_{d}": supply(x, d)[1] for d in (6, 12, 18)}
    checks["lithium_side"] = supply(growth(ponds(LITHIUM)), 24)[1]; checks["potassium_side"] = supply(growth(ponds(["sqm_north"])), 24)[1]
    checks["yellow_green"] = supply(growth(ponds([c + "_yellow" for c in ALL])), 24)[1]
    for w in ("0.05", "0.12"): checks["wet_" + w] = supply(growth(ponds(path=f"data/pond_months_{w}.csv")), 24)[1]
    e = np.log(exports().rolling(12).sum()); b = pd.DataFrame({"x": x, "y": e.shift(24) - e.shift(36), "usual": e.shift(36) - e.shift(48)}).dropna()
    checks["backwards"] = judge(slope(b), shifted(b.x, lambda v: slope(b, v)))
    res["checks"] = checks
    res["trade_checks"] = {"LIT": trade(x, ("LIT",))[0], "lithium_side": trade(growth(ponds(LITHIUM)))[0]}
    t.to_csv("output/supply_months.csv"); json.dump(res, open("output/results.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
