"""Rebuild the point-in-time signal the slow way, without using point_in_time.py.
For every month it first throws away all later images, then starts again from nothing.
Compares with output/point_in_time.csv. Needs the cached images in data/areas; takes a few minutes at most."""
import csv, glob, math, os, sys
import numpy as np

BOXES = ((15, 275, 220, 570), (265, 515, 40, 410), (610, 900, 320, 595))   # SQM north, SQM south, Albemarle
dates, sats, SEEN, WETS = [], [], [], []
for f in sorted(glob.glob("data/areas/*.npz")):
    z = np.load(f)
    if float(z["cloud"]) > 0.02: continue
    v = z["swir16"][15:900, 40:595]
    SEEN.append(v > 0); WETS.append((v > 0) & (v <= 20))                    # stored as reflectance * 250 + 1: below 0.08 is 20 or less
    name = os.path.basename(f); dates.append(name[:10]); sats.append(int(name[11]))
SEEN, WETS = np.array(SEEN), np.array(WETS)
box = lambda g: [(slice(r0 - 15, r1 - 15), slice(c0 - 40, c1 - 40)) for r0, r1, c0, c1 in BOXES][g]
median = lambda v: float(np.median(v)) if len(v) else float("nan")
months = [f"{y}-{m:02d}" for y in range(2006, 2027) for m in range(1, 13)]

def growth_at(now):
    n = sum(d[:7] <= now for d in dates)                                    # everything later is gone
    hits, looks = WETS[:n].sum(0, dtype=np.int32), SEEN[:n].sum(0, dtype=np.int32)
    foot = hits >= np.maximum(5, 0.02 * looks)
    area = np.full((n, 3), np.nan)
    for g in range(3):
        fp = foot[box(g)]
        if not fp.any(): return math.nan
        seen = (SEEN[:n][(slice(None), *box(g))] & fp).sum((1, 2)) / fp.sum()
        wet = (WETS[:n][(slice(None), *box(g))] & fp).sum((1, 2))
        area[:, g] = np.where(seen > 0.6, wet / np.maximum(seen, 1e-9) * 0.09, np.nan)
    keep = []
    for i in range(n):
        bad = False
        for g in range(3):
            before = area[max(0, i - 6):i, g]; before = before[~np.isnan(before)]
            r = area[i, g] / median(before) if len(before) else math.nan
            bad |= r < 0.6 or r > 1.67
        if not bad: keep.append(i)
    by = {}                                                                 # (month, satellite, group) -> readings
    for i in keep:
        for g in range(3):
            if not math.isnan(area[i, g]): by.setdefault((dates[i][:7], sats[i], g), []).append(area[i, g])
    def ratio(a, b, g):
        r = [median(by[m, a, g]) / median(by[m, b, g]) for m, s, h in by if s == a and h == g and (m, b, g) in by and median(by[m, b, g]) > 0]
        r = [v for v in r if v > 0]
        return median(r) if r else 1.0
    div = {(7, g): ratio(7, 8, g) for g in range(3)}
    div.update({(5, g): ratio(5, 7, g) * div[7, g] for g in range(3)})
    month = {}
    for i in keep:
        for g in range(3):
            if not math.isnan(area[i, g]): month.setdefault((dates[i][:7], g), []).append(area[i, g] / div.get((sats[i], g), 1.0))
    total = []
    for g in range(3):
        row, last, age = [], math.nan, 9
        for m in months[:months.index(now) + 1]:
            if (m, g) in month: last, age = float(np.round(median(month[m, g]), 1)), 0   # rounded as the saved tables are
            else: age += 1
            row.append(last if age <= 3 else math.nan)
        total.append(row)
    t = np.sum(total, axis=0)
    return math.log(t[-3:].mean() / t[-15:-12].mean()) if len(t) >= 15 else math.nan

if __name__ == "__main__":
    saved = {r["month"]: r["growth_point_in_time"] for r in csv.DictReader(open("output/point_in_time.csv"))}
    wrong = []; checked = 0
    for m, text in saved.items():
        mine = growth_at(m)
        if not text and math.isnan(mine): continue
        checked += 1
        if not text or not abs(mine - float(text)) < 2e-6: wrong.append((m, mine, text))
    print(checked, "months rebuilt from earlier images only;", len(wrong), "differ")
    for w in wrong[:8]: print("  ", *w)
    print("PASS" if not wrong else "FAIL"); sys.exit(bool(wrong))
