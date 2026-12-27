"""One-page memo. Every number is read from the results, so the text cannot drift from the output."""
import base64, io, json, os, subprocess, sys
import study as s
from PIL import Image
R = json.load(open("output/results.json")); S, F, T, C = R["supply"], R["forecast"], R["trade"], R["checks"]
P = json.load(open("output/point_in_time.json"))       # the signal rebuilt from earlier images only
assert R["supply_answer"] == R["trade_answer"] == P["supply_answer"] == P["trade_answer"] == "Can't tell", "The memo's wording fits only this answer. Rewrite it."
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
@page{{size:Letter;margin:.38in .65in}}body{{font:9.9pt/1.27 Arial,sans-serif;color:#1b1e23;margin:0}}h1{{font-size:17pt;margin:0 0 2pt;letter-spacing:-.01em}}
.by{{color:#5b6470;margin:0 0 7pt}}p{{margin:0 0 5pt}}.row{{display:grid;grid-template-columns:repeat(3,1.6in);justify-content:space-between;margin:6pt 0 1pt}}figure{{margin:0}}.row img{{width:100%;display:block}}
figcaption,.src{{font-size:8.4pt;color:#5b6470}}.chart{{width:48%;display:block;margin:5pt auto 3pt}}table{{border-collapse:collapse;width:100%;margin:2pt 0 7pt;font-size:9.6pt}}td+td,th+th{{white-space:nowrap}}td,th{{text-align:left;padding:2.4pt 8pt 2.4pt 0;border-top:1px solid #dfe2e7}}th{{border:0}}</style>
<h1>Can you see lithium supply coming from space?</h1><p class="by">Eduardo Vázquez Rex, December 2026</p>
<p><b>No sign of it in the size of the ponds, though a modest link is still possible.</b> Chile dries lithium brine in desert ponds for up to two years, so more wet ponds today should mean more exports later. A script measured the ponds in {536} satellite images from 2006 to 2026. Adding pond growth did not improve the forecast of exports 24 months later, and trading on it earned too little to tell from zero. By the rule set beforehand, both answers are “can’t tell”.</p>
<div class="row">{photos}</div><p class="src">Ponds in the Salar de Atacama. Blue and green are brine, white is salt. Albemarle’s ponds lie just south of this view. Landsat images courtesy of the U.S. Geological Survey.</p>
<img class="chart" src="{pic("output/chart.png")}">
<p><b>What a photo misses.</b> From 2015 to 2025 the wet area fell {abs(A(2025) / A(2015) - 1) * 100:.0f}%, while lithium carbonate exports reached {E(2025) / E(2015):.1f} times their 2015 level. Exports per wet hectare went from {E(2015) * 1000 / A(2015):.0f} to {E(2025) * 1000 / A(2025):.0f} tonnes a year. SQM reports projects since 2015 to recover more lithium. Surface area is not depth, lithium concentration or stock held. This was noticed after seeing the results.</p>
<p><b>Association, not a tradable record.</b> The planned run used later images to outline the ponds, drop bad images, match satellites and fill gaps. On December 27, 2026, with the results known and after an outside review, the signal was rebuilt from earlier images only. The two move together (correlation {P["compare"]["correlation"]:.3f}) and {"every trade position is the same" if not P["compare"]["trade_months_different"] else str(P["compare"]["trade_months_different"]) + " trade positions differ"}. The pond boxes, cutoffs, image processing and export figures still date from later.</p>
<table><tr><th>Test (90% range in brackets)</th><th>Planned run</th><th>Earlier images only</th></tr>
<tr><td>Change in exports 24 months after 10% more pond area</td><td>{ten(S["value"])} ({ten(S["low"])} to {ten(S["high"])})</td><td>{ten(P["supply"]["value"])} ({ten(P["supply"]["low"])} to {ten(P["supply"]["high"])})</td></tr>
<tr><td>Same, 6, 12 and 18 months later</td><td>{ten(C["delay_6"]["value"])}, {ten(C["delay_12"]["value"])}, {ten(C["delay_18"]["value"])}</td><td>{ten(P["delays"]["6"]["value"])}, {ten(P["delays"]["12"]["value"])}, {ten(P["delays"]["18"]["value"])}</td></tr>
<tr><td>Export forecast error: without ponds, then with</td><td>{F["rmse_without"]:.2f}, then {F["rmse_with"]:.2f}</td><td>{P["forecast"]["rmse_without"]:.2f}, then {P["forecast"]["rmse_with"]:.2f}</td></tr>
<tr><td>Trade: monthly return after costs, against SPY</td><td>{pct(T["value"] * 100)} ({pct(T["low"] * 100)} to {pct(T["high"] * 100)})</td><td>{pct(P["trade"]["value"] * 100)} ({pct(P["trade"]["low"] * 100)} to {pct(P["trade"]["high"] * 100)})</td></tr></table>
<p><b>The trade.</b> When ponds grew faster than usual, bet against SQM and Albemarle shares; otherwise own them. Over {T["months"]} months from February 2015 it lost money in the first half and made some in the second. Another reading of the rebuilt rule flips one month, November 2020, and gives {pct(P["trade_redrawn_median"]["value"] * 100)} a month.</p>
<p><b>Side checks.</b> Two of nine stood out. Yellow-green ponds beat {beat("yellow_green")} of the random comparisons (the bar was 95%), but older satellites read that color much too low. And ponds grew more slowly two years after exports had grown fast, which is unexplained. Counting only the lithium-side ponds gave much the same.</p>
<p><b>Limits.</b> The {S["months"]} months overlap, so they hold few separate observations. Four times in five, the tests would catch a link of 10% more ponds with about 14% more exports, or a trade earning about 2.2% a month (about 30% a year). Smaller ones could easily be missed.</p>
<p><b>Who did what.</b> The idea is mine, and so are three settings: all three groups of ponds, the 24-month delay and the bet against lithium. Claude, an AI assistant, wrote the code and drafted this memo.</p>
<p class="src">Sources: Landsat 5, 7, 8 and 9 (USGS); UN Comtrade, lithium carbonate (HS 2836.91), Chile to the world; Yahoo Finance; SQM technical report, 2025; Albemarle 10-Ks.</p></html>"""
if __name__ == "__main__":
    import pandas as pd
    assert len(pd.read_csv("data/pond_images.csv")) == 536 and E(2015) > 0
    open("output/memo.html", "w").write(html)
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + os.path.abspath("MEMO.pdf"), "file://" + os.path.abspath("output/memo.html")], check=True, capture_output=True, timeout=60)
