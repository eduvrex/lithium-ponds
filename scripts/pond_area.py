"""Turn the maps into monthly wet pond area, in hectares.
A pixel is wet when its shortwave infrared reflectance is below 0.08: brine absorbs that light, dry salt does not."""
import glob, os, sys
import numpy as np, pandas as pd
from measure_images import AREAS, OUT
WET, CLOUD, HECTARE = 0.08, 0.02, 0.09          # 0.09 ha per 30 m pixel

def load(path):
    z = np.load(path)
    return {k: np.where(z[k] == 0, np.nan, (z[k].astype("float32") - 1) / 250) for k in ("blue", "green", "red", "swir16")}, float(z["cloud"])

def build(wet=WET, cloud=CLOUD):
    files = sorted(glob.glob(OUT + "/*.npz")); kept, hits, looks = [], 0, 0
    for f in files:
        b, c = load(f)
        if c > cloud: continue
        s = b["swir16"]; ok = np.isfinite(s); w = ok & (s < wet)
        g = (b["green"] - b["blue"]) / (b["green"] + b["blue"])
        kept.append((f, ok, w, w & (g > 0.10))); hits = hits + w; looks = looks + ok
    foot = hits >= np.maximum(5, 0.02 * looks)    # places that held brine more than a stray time or two
    rows = []
    for f, ok, w, yellow in kept:
        name = os.path.basename(f); r = {"date": name[:10], "satellite": int(name[11])}
        for a, (r0, r1, c0, c1) in AREAS.items():
            box = (slice(r0, r1), slice(c0, c1)); fp = foot[box]; seen = (ok[box] & fp).sum() / fp.sum()
            r[a + "_seen"] = seen
            for tag, m in (("", w), ("_yellow", yellow)):
                r[a + tag] = (m[box] & fp).sum() / max(seen, 1e-9) * HECTARE if seen > 0.6 else np.nan
        rows.append(r)
    return drop_hidden(pd.DataFrame(rows)), foot, len(files)

def drop_hidden(t):
    """Drop an image when any pond group reads far from its six nearest images."""
    bad = np.zeros(len(t), bool); day = pd.to_datetime(t.date)
    for i in range(len(t)):
        near = (day - day[i]).abs().drop(i).nsmallest(6).index
        for a in AREAS:
            r = t[a][i] / t[a][near].median()
            bad[i] |= bool(r < 0.6 or r > 1.67)
    if bad.any(): print("hidden ponds, dropped:", ", ".join(t.date[bad]))
    return t[~bad].reset_index(drop=True)

def match_satellites(t, say=True):
    """Put Landsat 5 and 7 on Landsat 8's scale, using months when two of them saw the ponds."""
    t = t.copy(); cols = [c for c in t if c.split("_seen")[0] == c and c not in ("date", "satellite", "month")]
    def ratio(a, b):                              # typical a / b in shared months
        g = t.groupby(["month", "satellite"])[cols].median().unstack("satellite")
        return {c: (g[c][a] / g[c][b]).replace([np.inf, 0], np.nan).dropna() for c in cols}
    seven, five = ratio(7, 8), ratio(5, 7)
    for c in cols:
        r7, r5 = seven[c].median(), five[c].median() * seven[c].median()
        t.loc[t.satellite == 7, c] /= r7; t.loc[t.satellite == 5, c] /= r5
        if say: print(f"{c:18s} Landsat 7 reads {r7:.3f} of Landsat 8 ({len(seven[c])} months), Landsat 5 {r5:.3f} ({len(five[c])} months)")
    return t

if __name__ == "__main__":
    other = len(sys.argv) > 1                     # a different wet cutoff, for the checks
    t, foot, n = build(float(sys.argv[1])) if other else build()
    if not other:
        t.round(1).to_csv("data/pond_images.csv", index=False); np.save("data/footprint.npy", np.packbits(foot))
    t["month"] = t.date.str[:7]
    t = match_satellites(t)
    m = t.drop(columns=["date", "satellite"]).groupby("month").median().reindex([f"{y}-{k:02d}" for y in range(2006, 2027) for k in range(1, 13)])
    m[[c for c in m if "seen" not in c]].round(1).to_csv(f"data/pond_months_{sys.argv[1]}.csv" if other else "data/pond_months.csv")
    print(n, "images,", len(t), "clear;", int(m.sqm_south.notna().sum()), "of", len(m), "months measured")
