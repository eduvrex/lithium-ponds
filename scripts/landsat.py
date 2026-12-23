"""Read just the pond area from public Landsat images (no full downloads)."""
import json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
for k in ("PROJ_LIB", "PROJ_DATA", "GDAL_DATA"):
    os.environ.pop(k, None)
import certifi
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ.setdefault("CURL_CA_BUNDLE", certifi.where())
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "4")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "2")
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds

API = "https://planetarycomputer.microsoft.com/api"
BOX = (-68.46, -23.69, -68.28, -23.44)          # west, south, east, north
BANDS = ["blue", "green", "red", "nir08", "swir16", "qa_pixel"]
CRS, SIZE = "EPSG:32619", None

def ask(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))

def token():
    return ask(f"{API}/sas/v1/token/landsat-c2-l2")["token"]

def scenes(start, end, cloud=20):
    """Path 233, row 076 covers every pond in one image."""
    body = {"collections": ["landsat-c2-l2"], "bbox": BOX, "datetime": f"{start}/{end}", "limit": 500,
            "query": {"eo:cloud_cover": {"lt": cloud}, "landsat:wrs_path": {"eq": "233"}, "landsat:wrs_row": {"eq": "076"}}}
    found = []
    while True:
        page = ask(f"{API}/stac/v1/search", body)
        found += page["features"]
        nxt = [l for l in page.get("links", []) if l["rel"] == "next"]
        if not nxt:
            return sorted(found, key=lambda s: s["properties"]["datetime"])
        body["token"] = nxt[0]["body"]["token"]

def grid():
    """One fixed 30 m grid, so a pixel is the same place in every image."""
    w, s, e, n = transform_bounds("EPSG:4326", CRS, *BOX)
    w, n = round(w / 30) * 30, round(n / 30) * 30
    return w, n, int((e - w) // 30), int((n - s) // 30)

def read(scene, tok, bands=BANDS):
    w, n, nx, ny = grid()
    def one(b):
        with rasterio.open(scene["assets"][b]["href"] + "?" + tok) as d:
            win = from_bounds(w, n - ny * 30, w + nx * 30, n, d.transform)
            return d.read(1, window=win, boundless=True, fill_value=0, out_shape=(ny, nx))
    with ThreadPoolExecutor(len(bands)) as pool:
        raw = dict(zip(bands, pool.map(one, bands)))
    qa = raw.pop("qa_pixel", None)
    ok = np.all([v > 0 for v in raw.values()], axis=0)
    if qa is not None:                            # dilated cloud, cloud, cloud shadow
        ok &= (qa & 0b11010) == 0
    return {k: np.where(ok, v * 2.75e-5 - 0.2, np.nan).astype("float32") for k, v in raw.items()}, ok
