"""Measure clear Landsat images of the ponds since 2006.
Keeps only the pixels in and around the ponds, plus one cloud figure per image."""
import os, sys, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import landsat as L
warnings.filterwarnings("ignore")
OUT = "data/areas"
END = "2026-12-22"
# Rows and columns on the fixed grid: SQM north, SQM south, Albemarle.
AREAS = {"sqm_north": (15, 275, 220, 570), "sqm_south": (265, 515, 40, 410), "albemarle": (610, 900, 320, 595)}


def near_ponds(shape):
    m = np.zeros(shape, bool)
    for r0, r1, c0, c1 in AREAS.values():
        m[r0:r1, c0:c1] = True
    return m


def wanted(s):
    """Landsat 7 has gaps in its stripes, so use it only when needed: before Landsat 8, and
    in June and December afterwards to compare satellites."""
    d, p = s["properties"]["datetime"], s["properties"]["platform"]
    return p != "landsat-7" or d < "2013-05" or d[5:7] in ("06", "12")


def one(job):
    s, tok = job
    path = f"{OUT}/{s['properties']['datetime'][:10]}_{s['properties']['platform'][-1]}.npz"
    if os.path.exists(path):
        return
    try:
        b, _ = L.read(s, tok, ["blue", "green", "red", "swir16"])
        seen = np.isfinite(b["blue"])
        clear = L.read(s, tok, ["qa_pixel"])[1]
    except Exception as e:
        return print("skipped", path, str(e)[:80], flush=True)
    keep = near_ponds(seen.shape)
    q = lambda a: np.where(keep, np.nan_to_num(np.clip(a, 0, 1) * 250 + 1), 0).astype("uint8")  # 0 = no data
    # White salt fools the cloud flag, so judge cloud on the bare crust away from the ponds.
    crust = seen & ~keep
    np.savez_compressed(path, cloud=1 - clear[crust].mean(), crust=np.array([np.nanmedian(v[crust]) for v in b.values()]),
                        **{k: q(v) for k, v in b.items()})


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for year in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        todo = [s for s in L.scenes(f"{year}-01-01", min(f"{year}-12-31", END)) if wanted(s)]
        tok = L.token()
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(one, [(s, tok) for s in todo]))
        print(year, len(todo), "images", flush=True)
