"""Measure every clear Landsat image of the ponds since 2006.
Saves one small map per image (wetness and colour) and nothing else."""
import os, sys, csv, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import landsat as L
warnings.filterwarnings("ignore")
OUT = "data/maps"; os.makedirs(OUT, exist_ok=True)
END = "2026-12-22"

def one(job):
    s, tok = job
    path = f"{OUT}/{s['properties']['datetime'][:10]}_{s['properties']['platform'][-1]}.npz"
    if os.path.exists(path):
        return
    try:
        b, _ = L.read(s, tok, ["blue", "green", "red", "swir16"])
        qa = L.read(s, tok, ["qa_pixel"])[1]
    except Exception as e:
        return print("skipped", path, str(e)[:80], flush=True)
    q = lambda a: np.nan_to_num(np.clip(a, 0, 1) * 250 + 1).astype("uint8")   # 0 = no data, else reflectance
    np.savez_compressed(path, qa=np.packbits(qa), **{k: q(v) for k, v in b.items()})

if __name__ == "__main__":
    lo, hi = sys.argv[1:3]
    todo = L.scenes(lo, min(hi, END)); tok = L.token()
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, [(s, tok) for s in todo]))
    print(lo, len(todo), "images", flush=True)
