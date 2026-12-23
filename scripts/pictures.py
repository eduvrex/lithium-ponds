"""Three satellite pictures of the ponds for the memo and the portfolio."""
import numpy as np, landsat as L
from PIL import Image
if __name__ == "__main__":
    tok = L.token()
    for y in ("2007", "2015", "2026"):
        pool = [s for s in L.scenes(f"{y}-02-01", f"{y}-05-31", 3) if s["properties"]["platform"] != "landsat-7"]
        s = min(pool, key=lambda s: s["properties"]["eo:cloud_cover"]); b, _ = L.read(s, tok, ["red", "green", "blue"])
        rgb = (np.clip(np.nan_to_num(np.dstack([b["red"], b["green"], b["blue"]])) / .6, 0, 1) ** .8 * 255).astype("uint8")
        im = Image.fromarray(rgb); im.save(f"output/ponds_{y}.png", optimize=True); print(y, s["properties"]["datetime"][:10], s["properties"]["platform"], im.size)
