"""Rebuild the main results a second way, straight from the saved monthly files, without using study.py."""
import csv, json, math
def rows(p): return list(csv.DictReader(open(p)))
def mi(s): return int(s[:4]) * 12 + int(s[5:7]) - 1
area = {}
raw = {mi(r["month"]): [float(r[c]) if r[c] else None for c in ("sqm_north", "sqm_south", "albemarle")] for r in rows("data/pond_months.csv")}
ks = sorted(raw)
for g in range(3):                                # straight-line fill between measured months
    known = [k for k in ks if raw[k][g] is not None]
    for a, b in zip(known, known[1:]):
        for k in range(a + 1, b): raw[k][g] = raw[a][g] + (raw[b][g] - raw[a][g]) * (k - a) / (b - a)
area = {k: sum(v) for k, v in raw.items() if None not in v}
avg = lambda k: sum(area[k - i] for i in range(3)) / 3 if all(k - i in area for i in range(3)) else None
grow = {k: math.log(avg(k) / avg(k - 12)) for k in ks if avg(k) and avg(k - 12)}
kg = {mi(r["month"]): float(r["kg"]) for r in rows("data/exports_comtrade.csv")}
year = lambda k: sum(kg[k - i] for i in range(12)) if all(k - i in kg for i in range(12)) else None
S = [(grow[k], math.log(year(k + 30) / year(k)), math.log(year(k) / year(k - 12))) for k in sorted(grow) if year(k + 30) and year(k) and year(k - 12)]
def slope(x, y, z):                               # partial slope of y on x given z (Frisch-Waugh)
    n = len(x); mean = lambda v: sum(v) / n
    def left(v):
        mv, mz = mean(v), mean(z); b = sum((a - mv) * (c - mz) for a, c in zip(v, z)) / sum((c - mz) ** 2 for c in z)
        return [a - mv - b * (c - mz) for a, c in zip(v, z)]
    rx, ry = left(x), left(y); return sum(a * b for a, b in zip(rx, ry)) / sum(a * a for a in rx)
x, y, z = map(list, zip(*S)); b = slope(x, y, z); fake = [slope(x[-k:] + x[:-k], y, z) for k in range(12, len(x) - 11)]
beats = sum(f < b for f in fake) / len(fake)
# trade
st = rows("data/stocks.csv"); first = {}
for r in st:
    if r["SPY_open"]: first.setdefault(mi(r["date"]), r)
ret = lambda k, s: float(first[k + 1][s + "_open"]) / float(first[k][s + "_open"]) - 1
gk = sorted(grow); pos, net, last = [], [], 0
def median(v): v = sorted(v); n = len(v); return (v[n // 2] + v[(n - 1) // 2]) / 2
for k in range(mi("2015-02"), max(first)):
    s = k - 2; p = -1 if grow[s] > median([grow[j] for j in gk if j < s]) else 1
    net.append(p * ((ret(k, "SQM") + ret(k, "ALB")) / 2 - ret(k, "SPY")) - abs(p - last) * .002); last = p
R = json.load(open("output/results.json")); ok = True
def compare(rows_):
    global ok
    for name, mine, theirs in rows_:
        same = abs(mine - theirs) < 1e-5; ok &= same; print(f"{name:26s} {mine:.6f} {theirs:.6f} {'OK' if same else 'DIFFERENT'}")
compare((("pond effect", b, R["supply"]["value"]), ("beats", beats, R["supply"]["beats"]), ("months", len(x), R["supply"]["months"]),
         ("trade a month", sum(net) / len(net), R["trade"]["value"]), ("trade months", len(net), R["trade"]["months"])))
# the point-in-time signal (added after the results were known): the same tests from its saved monthly values
P = json.load(open("output/point_in_time.json")); table = rows("output/point_in_time.csv")
pg = {mi(r["month"]): float(r["growth_point_in_time"]) for r in table if r["growth_point_in_time"]}
redrawn = {mi(r["month"]): float(r["median_redrawn"]) for r in table if r["median_redrawn"]}
months = [k for k in sorted(pg) if year(k + 30) and year(k) and year(k - 12)]
x = [pg[k] for k in months]; y = [math.log(year(k + 30) / year(k)) for k in months]; z = [math.log(year(k) / year(k - 12)) for k in months]
b = slope(x, y, z); fake = [slope(x[-k:] + x[:-k], y, z) for k in range(12, len(x) - 11)]
def quantile(v, q):                               # straight line between the two nearest values
    v = sorted(v); h = (len(v) - 1) * q; lo = int(h); return v[lo] + (h - lo) * (v[min(lo + 1, len(v) - 1)] - v[lo])
centre = sum(fake) / len(fake)
def solve(X, t):                                  # least squares by the normal equations
    n = len(X[0]); M = [[sum(r[i] * r[j] for r in X) for j in range(n)] + [sum(r[i] * v for r, v in zip(X, t))] for i in range(n)]
    for i in range(n):
        M[i] = [v / M[i][i] for v in M[i]]
        for j in range(n):
            if j != i: M[j] = [a - M[j][i] * c for a, c in zip(M[j], M[i])]
    return [M[i][n] for i in range(n)]
miss = {False: [], True: []}
for i, now in enumerate(months):
    past = [j for j in range(len(months)) if months[j] + 30 <= now]
    if len(past) < 60: continue
    for ponds_in in (False, True):
        row = lambda j: [1, x[j], z[j]] if ponds_in else [1, z[j]]
        beta = solve([row(j) for j in past], [y[j] for j in past])
        miss[ponds_in].append(y[i] - sum(a * c for a, c in zip(beta, row(i))))
rmse = lambda v: math.sqrt(sum(a * a for a in v) / len(v))
def traded(usual):
    net, last = [], 0
    for k in range(mi("2015-02"), max(first)):
        s = k - 2; p = -1 if pg[s] > usual(s) else 1
        net.append(p * ((ret(k, "SQM") + ret(k, "ALB")) / 2 - ret(k, "SPY")) - abs(p - last) * .002); last = p
    return sum(net) / len(net)
compare((("point in time: effect", b, P["supply"]["value"]), ("  beats", sum(f < b for f in fake) / len(fake), P["supply"]["beats"]),
         ("  90% low", b - quantile([f - centre for f in fake], .95), P["supply"]["low"]),
         ("  90% high", b - quantile([f - centre for f in fake], .05), P["supply"]["high"]),
         ("  error without ponds", rmse(miss[False]), P["forecast"]["rmse_without"]), ("  error with ponds", rmse(miss[True]), P["forecast"]["rmse_with"]),
         ("  trade a month", traded(lambda s: median([pg[j] for j in pg if j < s])), P["trade"]["value"]),
         ("  trade, redrawn median", traded(lambda s: redrawn[s]), P["trade_redrawn_median"]["value"])))
print("PASS" if ok else "FAIL")
raise SystemExit(not ok)
