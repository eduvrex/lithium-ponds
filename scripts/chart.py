"""Pond area above, exports below, on the same calendar. Two panels, because the units differ."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, study as s
BLUE, INK, SOFT, LINE = "#2a78d6", "#1b1e23", "#5b6470", "#e1e4e8"
if __name__ == "__main__":
    plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.edgecolor": LINE, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
    a = s.ponds().rolling(3).mean() / 100; e = s.exports().rolling(12).sum() / 1e6
    fig, ax = plt.subplots(2, 1, figsize=(7.2, 3.7), sharex=True)
    for x, v, t in ((ax[0], a, "Wet pond area, square kilometers"), (ax[1], e, "Lithium carbonate exports over the past 12 months, thousand tonnes")):
        v = v.dropna(); v = v[v.index >= "2006-03"]; d = v.index.to_timestamp()
        x.plot(d, v, color=BLUE, lw=2); x.set_ylim(0, v.max() * 1.18); x.set_title(t, loc="left", fontsize=9.5, fontweight="bold")
        x.grid(axis="y", color=LINE, lw=.8); x.set_axisbelow(True); x.tick_params(length=0)
        for side in ("top", "right", "left"): x.spines[side].set_visible(False)
        top = v.idxmax(); x.annotate(f"Peak {top.strftime('%B %Y')}", (top.to_timestamp(), v.max()), textcoords="offset points", xytext=(0, 5), ha="center", fontsize=8.5, color=SOFT)
    fig.tight_layout(h_pad=1.2); fig.savefig("output/chart.png", dpi=220)
