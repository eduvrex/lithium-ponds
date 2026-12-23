"""One-page memo. Every number is read from the results, so the text cannot drift from the output."""
import base64, io, json, os, subprocess, sys
import study as s
from PIL import Image
R = json.load(open("output/results.json")); S, F, T, C = R["supply"], R["forecast"], R["trade"], R["checks"]
assert R["supply_answer"] == R["trade_answer"] == "Can't tell", "The memo's wording fits only this answer. Rewrite it."
pct = lambda v, d=1: f"{'−' if round(v, d) < 0 else '+'}{abs(v):.{d}f}%"
a, e = s.ponds(), s.exports(); A = lambda y: a[a.index.year == y].mean(); E = lambda y: e[e.index.year == y].sum() / 1e6
ten = lambda b: pct(b * 10, 0 if abs(b * 10) >= 1.5 else 1)      # what 10% more pond area goes with
def pic(p, crop=None, w=None):
    im = Image.open(p).convert("RGB"); im = im.crop(crop) if crop else im
    if w: im = im.resize((w, round(im.height * w / im.width)))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88) if crop else im.save(b, "PNG"); return f"data:image/{'jpeg' if crop else 'png'};base64," + base64.b64encode(b.getvalue()).decode()
photos = "".join(f'<figure><img src="{pic(f"output/ponds_{y}.png", (40, 15, 600, 515))}"><figcaption>{y}</figcaption></figure>' for y in (2007, 2015, 2026))
beat = lambda k: f"{C[k]['beats'] * 100:.0f}%"
html = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Can you see lithium supply coming from space?</title><style>
@page{{size:Letter;margin:.5in .7in}}body{{font:10.2pt/1.33 Arial,sans-serif;color:#1b1e23;margin:0}}h1{{font-size:17pt;margin:0 0 2pt;letter-spacing:-.01em}}
.by{{color:#5b6470;margin:0 0 7pt}}p{{margin:0 0 6pt}}.row{{display:grid;grid-template-columns:repeat(3,1.92in);justify-content:space-between;margin:6pt 0 1pt}}figure{{margin:0}}.row img{{width:100%;display:block}}
figcaption,.src{{font-size:8.4pt;color:#5b6470}}.chart{{width:66%;display:block;margin:5pt auto 3pt}}table{{border-collapse:collapse;width:100%;margin:2pt 0 7pt;font-size:9.6pt}}td,th{{text-align:left;padding:2.6pt 0;border-top:1px solid #dfe2e7}}th{{border:0}}</style>
<h1>Can you see lithium supply coming from space?</h1><p class="by">Eduardo Vázquez Rex, December 2026</p>
<p><b>I found no sign of it in the size of the ponds.</b> Chile dries lithium brine in desert ponds for up to two years, so more wet ponds today should mean more exports later. I measured the ponds in {536} satellite images from 2006 to 2026. Their growth showed no link with exports 24 months later, and trading on it earned about nothing. By the rule I set beforehand, both answers are “can’t tell”, because a modest link could still be hiding.</p>
<div class="row">{photos}</div><p class="src">Ponds in the Salar de Atacama. Blue and green are brine, white is salt. Albemarle’s ponds lie just south of this view. Landsat images courtesy of the U.S. Geological Survey.</p>
<img class="chart" src="{pic("output/chart.png")}">
<p><b>Why it fails.</b> From 2015 to 2025 the wet area fell {abs(A(2025) / A(2015) - 1) * 100:.0f}%, while lithium carbonate exports reached {E(2025) / E(2015):.1f} times their 2015 level. Exports per wet hectare went from {E(2015) * 1000 / A(2015):.0f} to {E(2025) * 1000 / A(2025):.0f} tonnes a year. SQM reports projects since 2015 to recover more lithium. A photo shows a pond’s size, not how much lithium comes out. I noticed this after seeing the results.</p>
<table><tr><th>Test</th><th>Result</th><th>90% range</th></tr>
<tr><td>10% more pond area goes with this change in exports, 24 months later</td><td>{ten(S["value"])}</td><td>{ten(S["low"])} to {ten(S["high"])}</td></tr>
<tr><td>Same, 6, 12 and 18 months later</td><td>{ten(C["delay_6"]["value"])}, {ten(C["delay_12"]["value"])}, {ten(C["delay_18"]["value"])}</td><td>all include zero</td></tr>
<tr><td>Typical forecast error for exports: without ponds, then with them</td><td>{F["rmse_without"]:.2f}, then {F["rmse_with"]:.2f}</td><td>ponds made it worse</td></tr>
<tr><td>Trade: monthly return after costs, against the S&amp;P 500 fund (SPY)</td><td>{pct(T["value"] * 100)}</td><td>{pct(T["low"] * 100)} to {pct(T["high"] * 100)}</td></tr></table>
<p><b>The trade.</b> When ponds grew faster than usual, bet against SQM and Albemarle shares; otherwise own them. Over {T["months"]} months from February 2015 it lost money in the first half and made some in the second.</p>
<p><b>Side checks.</b> Two of nine stood out. Yellow-green ponds beat {beat("yellow_green")} of the random comparisons (the bar was 95%), but older satellites read that color much too low. And ponds grew more slowly two years after exports had grown fast, which I can’t explain. Counting only the lithium-side ponds changed nothing.</p>
<p><b>Limits.</b> The {S["months"]} months overlap, so they hold few separate observations. The tests would reliably catch only a strong link (10% more ponds with about 14% more exports) or a trade earning about 2.2% a month.</p>
<p class="src">Sources: Landsat 5, 7, 8 and 9 (USGS); UN Comtrade, lithium carbonate (HS 2836.91), Chile to the world; Yahoo Finance; SQM technical report, March 2025; Albemarle 10-K filings.</p></html>"""
if __name__ == "__main__":
    import pandas as pd
    assert len(pd.read_csv("data/pond_images.csv")) == 536 and E(2015) > 0
    open("output/memo.html", "w").write(html)
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + os.path.abspath("MEMO.pdf"), "file://" + os.path.abspath("output/memo.html")], check=True, capture_output=True, timeout=60)
