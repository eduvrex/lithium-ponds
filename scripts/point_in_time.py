"""The same two tests on a pond signal built only from images dated up to each month.
Added on December 27, 2026, after the results were known and after an outside review. PLAN.md's rules are unchanged.

The signal for month s uses images dated up to the end of s:
- pond outline: the plan's "wet often enough" rule, applied to those images only (first signal March 2007, from 15 months of images);
- hidden ponds: an image is compared with the six clear images before it, not the six nearest;
- satellites: scaled with the shared months seen by s (before Landsat 8 has any, everything is put on Landsat 7's scale);
- a month with no clear image repeats the last value, up to three months, with no line drawn to a later one.
The trade still waits one more month, as the plan says.

"Its own median over all earlier months" can be read two ways without looking ahead. The main one compares each
month's reading with the readings recorded in earlier months. The other compares it with the earlier months as
that month's images would redraw them. Both are reported.

Not removed: the pond boxes, the wet and cloud cutoffs, today's USGS processing of old images and today's
export figures were all chosen or published later.
Needs the cached images in data/areas. Takes a few seconds."""
import glob, json, os, sys
import numpy as np, pandas as pd
import study as s
from measure_images import AREAS, OUT
from pond_area import WET, CLOUD, HECTARE

def load():
    """Each clear image, once: for every pond box, which pixels were seen and which were wet."""
    dates, sats, ok, wet = [], [], {a: [] for a in AREAS}, {a: [] for a in AREAS}
    for f in sorted(glob.glob(OUT + "/*.npz")):
        z = np.load(f)
        if float(z["cloud"]) > CLOUD: continue
        raw = z["swir16"]; seen = raw > 0; w = seen & ((raw.astype("float32") - 1) / 250 < WET)
        for a, (r0, r1, c0, c1) in AREAS.items():
            ok[a].append(seen[r0:r1, c0:c1].ravel()); wet[a].append(w[r0:r1, c0:c1].ravel())
        name = os.path.basename(f); dates.append(name[:10]); sats.append(int(name[11]))
    stack = lambda d: {a: np.array(v).T for a, v in d.items()}          # pixels by images
    return dates, np.array(sats), stack(ok), stack(wet)

def past_only(v):
    """True where an image reads far from the six clear images before it, in any pond group."""
    bad = np.zeros(len(v), bool)
    for c in v:
        r = v[c] / v[c].rolling(6, min_periods=1).median().shift(1)
        bad |= ((r < 0.6) | (r > 1.67)).values
    return bad

def scale(t):
    """Landsat 5 and 7 on Landsat 8's scale, from the shared months in t and nothing else."""
    g = t.groupby(["month", "satellite"])[list(AREAS)].median().unstack("satellite")
    for c in AREAS:
        def ratio(a, b):
            if a not in g[c] or b not in g[c]: return 1.0
            r = (g[c][a] / g[c][b]).replace([np.inf, 0], np.nan).dropna()
            return float(r.median()) if len(r) else 1.0
        seven, five = ratio(7, 8), ratio(5, 7)
        t.loc[t.satellite == 7, c] /= seven; t.loc[t.satellite == 5, c] /= five * seven
    return t

def build():
    """One vintage per month: what the whole record looked like using images up to then."""
    dates, sats, ok, wet = load()
    month = np.array([d[:7] for d in dates])
    hits = {a: 0 for a in AREAS}; looks = {a: 0 for a in AREAS}
    foot = {a: np.zeros(len(ok[a]), bool) for a in AREAS}
    n_ok = {a: np.zeros(len(dates)) for a in AREAS}; n_wet = {a: np.zeros(len(dates)) for a in AREAS}
    rows, done = [], 0
    for now in pd.period_range("2006-01", dates[-1][:7], freq="M"):
        n = int(np.searchsorted(month, str(now), side="right"))         # images dated up to the end of this month
        for a in AREAS:
            hits[a] = hits[a] + wet[a][:, done:n].sum(1); looks[a] = looks[a] + ok[a][:, done:n].sum(1)
            new = hits[a] >= np.maximum(5, 0.02 * looks[a])
            for flip, sign in ((new & ~foot[a], 1), (foot[a] & ~new, -1)):     # only the pixels that changed
                n_ok[a] += sign * ok[a][flip].sum(0); n_wet[a] += sign * wet[a][flip].sum(0)
            foot[a] = new
        done = n
        x = area = usual = np.nan
        if n and all(foot[a].any() for a in AREAS):
            t = pd.DataFrame({"satellite": sats[:n], "month": month[:n]})
            for a in AREAS:
                seen = n_ok[a][:n] / foot[a].sum()
                t[a] = np.where(seen > 0.6, n_wet[a][:n] / np.maximum(seen, 1e-9) * HECTARE, np.nan)
            t = scale(t[~past_only(t[list(AREAS)])].copy())
            m = t.groupby("month")[list(AREAS)].median()
            m.index = pd.PeriodIndex(m.index, freq="M")
            m = m.reindex(pd.period_range("2006-01", now, freq="M")).round(1).ffill(limit=3)
            total = m.sum(axis=1, min_count=len(AREAS))
            g = s.growth(total); area, x = total.iloc[-1], g.iloc[-1]
            if g.iloc[:-1].count() >= 12: usual = g.iloc[:-1].median()
        rows.append({"month": now, "growth": x, "median_redrawn": usual, "area_ha": area, "outline_pixels": int(sum(f.sum() for f in foot.values()))})
    return pd.DataFrame(rows).set_index("month")

def run(x):
    t, main = s.supply(x, 24); main.update(months=len(t), first=str(t.index[0]), last=str(t.index[-1])); fc = s.forecast(t, 24)
    tr, book = s.trade(x)
    return {"supply": main, "forecast": fc, "trade": tr,
            "supply_answer": "Yes" if main["value"] > 0 and main["beats"] >= .95 and fc["rmse_with"] < fc["rmse_without"] else "No" if main["high"] < .3 else "Can't tell",
            "trade_answer": "Yes" if tr["value"] > 0 and tr["beats"] >= .95 and min(tr["first_half"], tr["second_half"]) > 0 else "No" if tr["high"] < .005 else "Can't tell"}, book

def redrawn_trade(t):
    """The same trade, with the median taken over earlier months as each month's images redraw them."""
    r = s.spread(); p = (-np.sign(t.growth - t.median_redrawn)).shift(2).reindex(r[r.index >= pd.Period("2015-02")].index).dropna()
    r = r[p.index].values; n = s.net(p, r)
    out = s.judge(n.mean(), s.shifted(p, lambda v: s.net(v, r).mean())); out["months"] = len(n)
    return out, p

if __name__ == "__main__":
    pit = build(); old = s.growth(s.ponds())
    res, book = run(pit.growth)
    first, book_first = run(old)
    res["trade_redrawn_median"], other = redrawn_trade(pit)
    d = (other != book.position.reindex(other.index))
    res["trade_redrawn_median"]["positions_different"] = [str(m) for m in other.index[d]]
    res["delays"] = {str(k): s.supply(pit.growth, k)[1] for k in (6, 12, 18)}
    res["supply_later_start"] = {m: s.supply(pit.growth[pit.index >= pd.Period(m)], 24)[1] for m in ("2009-01", "2011-01", "2013-05")}
    both = pd.DataFrame({"original": old, "point_in_time": pit.growth}).dropna()
    gap = (both.point_in_time - both.original)
    res["compare"] = {"months": len(both), "correlation": float(both.corr().iloc[0, 1]), "typical_gap": float(gap.abs().median()),
                      "same_sign": float((np.sign(both.original) == np.sign(both.point_in_time)).mean()),
                      "largest_gaps": {str(k): [round(float(both.original[k]), 3), round(float(both.point_in_time[k]), 3)] for k in gap.abs().nlargest(5).index}}
    p = pd.DataFrame({"a": book_first.position, "b": book.position}).dropna()
    res["compare"]["trade_months_shared"] = len(p); res["compare"]["trade_months_different"] = int((p.a != p.b).sum())
    out = pit.assign(growth_original=old, position=book.position, position_original=book_first.position)
    out = out[["growth_original", "growth", "median_redrawn", "area_ha", "outline_pixels", "position_original", "position"]].rename(columns={"growth": "growth_point_in_time"})
    out.to_csv("output/point_in_time.csv", float_format="%.6f")
    json.dump(res, open("output/point_in_time.json", "w"), indent=1, default=float)
    for name, a, b in (("10% more pond area, % change in exports", first["supply"]["value"] * 10, res["supply"]["value"] * 10),
                       ("  90% range, low", first["supply"]["low"] * 10, res["supply"]["low"] * 10),
                       ("  90% range, high", first["supply"]["high"] * 10, res["supply"]["high"] * 10),
                       ("  beats", first["supply"]["beats"], res["supply"]["beats"]),
                       ("forecast error without ponds", first["forecast"]["rmse_without"], res["forecast"]["rmse_without"]),
                       ("forecast error with ponds", first["forecast"]["rmse_with"], res["forecast"]["rmse_with"]),
                       ("trade, % a month after costs", first["trade"]["value"] * 100, res["trade"]["value"] * 100),
                       ("  90% range, low", first["trade"]["low"] * 100, res["trade"]["low"] * 100),
                       ("  90% range, high", first["trade"]["high"] * 100, res["trade"]["high"] * 100),
                       ("  beats", first["trade"]["beats"], res["trade"]["beats"])):
        print(f"{name:42s} original {a:8.3f}   point in time {b:8.3f}")
    print(f"trade with the redrawn median: {res['trade_redrawn_median']['value'] * 100:.3f}% a month")
    print(json.dumps(res, indent=1, default=float))
