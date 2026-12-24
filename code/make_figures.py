# -*- coding: utf-8 -*-
"""Figures 1-2 for the K10 manuscript, redrawn from results/r2_robustness.json.
usage: python make_figures.py <out_dir> [basic|enhanced]"""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
_p = os.path.join(BASE, "results", "r2_robustness.json")
if not os.path.exists(_p): _p = os.path.join(BASE, "EXP_실험", "results", "r2_robustness.json")
R = json.load(open(_p, encoding="utf-8"))
out = sys.argv[1] if len(sys.argv) > 1 else HERE
style = sys.argv[2] if len(sys.argv) > 2 else "basic"
CC = {"MVTec AD", "Oxford-IIIT Pet", "SQuAD v1.1 / v2.0", "WikiText-103 (and WikiText-2)", "KorQuAD 1.0"}
SHORT = {"ImageNet / ILSVRC": "ImageNet", "SQuAD v1.1 / v2.0": "SQuAD", "WikiText-103 (and WikiText-2)": "WikiText",
         "Yelp Open Dataset (Yelp reviews)": "Yelp", "Yelp Reviews": "Yelp", "Yelp Open Dataset (and Yelp Review Polarity/Full derived sets)": "Yelp"}
if style == "enhanced":
    C_CC, C_NS = "#0072B2", "#D55E00"          # Okabe-Ito, colour-blind safe
    CAT = {"consistent": "#009E73", "missing": "#BBBBBB", "understated": "#D55E00", "indeterminate": "#F0E442"}
    HATCH = {"consistent": "", "missing": "..", "understated": "//", "indeterminate": "xx"}
    plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
else:
    C_CC, C_NS = "#2b8cbe", "#e6550d"
    CAT = {"consistent": "#4c9a5a", "missing": "#bdbdbd", "understated": "#d6604d", "indeterminate": "#f0e442"}
    HATCH = {k: "" for k in CAT}
    plt.rcParams.update({"font.size": 9})
# Figure 1: heterogeneity among tagged repositories of each restrictive upstream (specific tags)
het = {k: v for k, v in R["het_restrictive"].items() if v.get("specific", 0) >= 2}
items = sorted(het.items(), key=lambda kv: (kv[1]["D"], -kv[1]["dominant_share"]))
labels = [f'{SHORT.get(k, k)} (n={v["specific"]})' for k, v in items]
cols = [C_CC if k in CC else C_NS for k, _ in items]
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.6), sharey=True)
ax[0].barh(labels, [v["D"] for _, v in items], color=cols)
ax[1].barh(labels, [v["dominant_share"] for _, v in items], color=cols)
ax[0].set_xlabel("Disagreement D"); ax[1].set_xlabel("Share of most frequent identifier")
ax[0].set_title("(a) Two repositories differ"); ax[1].set_title("(b) Dominant identifier")
for a in ax: a.set_xlim(0, 1)
if style == "enhanced":
    for a, key in zip(ax, ["D", "dominant_share"]):
        for y, (_, v) in enumerate(items):
            a.text(min(v[key] + 0.02, 0.9), y, f'{v[key]:.2f}', va="center", fontsize=7)
from matplotlib.patches import Patch
fig.legend([Patch(color=C_CC), Patch(color=C_NS)], ["Creative Commons upstream terms", "Non-standard upstream terms"],
           loc="lower center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0.08, 1, 1))
for ext in ("png", "pdf"): fig.savefig(os.path.join(out, f"fig1_heterogeneity.{ext}"), dpi=300 if style == "basic" else 600, bbox_inches="tight")
plt.close(fig)
# Figure 2: (a) review workload per 1,000 repositories, (b) download-weighted shares under exclusions
c1, tr = R["workload_C1"], R["workload_triage"]
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1, 1.6]})
pool = c1["pool"]
r_ = [c1["flag_restrictive"] / pool * 1000, tr["flag_restrictive"] / pool * 1000]
p_ = [c1["flag_permissive"] / pool * 1000, tr["flag_permissive"] / pool * 1000]
ax[0].bar(["C1 tag", "Triage rule"], r_, color=CAT["understated"], label="restrictive upstream", hatch=HATCH["understated"])
ax[0].bar(["C1 tag", "Triage rule"], p_, bottom=r_, color="#9ecae1" if style == "basic" else "#56B4E9", label="permissive upstream")
for x, (a, b) in enumerate(zip(r_, p_)): ax[0].text(x, a + b + 10, f"{a + b:.0f}", ha="center", fontsize=8)
ax[0].set_ylabel("Flagged per 1,000 repositories"); ax[0].set_title("(a) Review workload"); ax[0].legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=1)
sc = R["dl_scenarios"]; keys = ["A_all", "B_no_wikitext", "C_no_imagenet_paste", "D_neither"]
names = ["All", "Without\nwikitext", "Without\nImageNet-\nderived", "Without\nboth"]
bottom = [0] * 4
for cat in ["consistent", "missing", "understated", "indeterminate"]:
    vals = [sc[k][cat] * 100 for k in keys]
    ax[1].bar(names, vals, bottom=bottom, color=CAT[cat], label=cat, hatch=HATCH[cat], edgecolor="white" if style == "basic" else "#555555", linewidth=0.3)
    if style == "enhanced" and cat == "consistent":
        for x, v in enumerate(vals): ax[1].text(x, v / 2, f"{v:.1f}%", ha="center", va="center", fontsize=7, color="white")
    bottom = [b + v for b, v in zip(bottom, vals)]
ax[1].set_ylim(0, 100); ax[1].set_ylabel("% of recorded downloads"); ax[1].set_title("(b) Download-weighted shares")
ax[1].legend(frameon=False, fontsize=7, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.32))
fig.tight_layout()
for ext in ("png", "pdf"): fig.savefig(os.path.join(out, f"fig2_workload_downloads.{ext}"), dpi=300 if style == "basic" else 600, bbox_inches="tight")
plt.close(fig)
print("ok", style, [k for k, _ in items])
