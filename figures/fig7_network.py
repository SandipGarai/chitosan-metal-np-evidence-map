# %% [markdown]
# Figure 7 - author-keyword co-occurrence network of the Scopus core corpus (Louvain clusters).
# Node size = keyword frequency; edge width = co-occurrence count.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import FIGDATA, TABLES

P.setup()
nodes = pd.read_csv(FIGDATA / "fig7_network_nodes.csv").set_index("keyword")
edges = pd.read_csv(FIGDATA / "fig7_network_edges.csv")
fig, ax = plt.subplots(figsize=(P.WIDTH_DOUBLE, 150 * P.MM))
wmax = edges.weight.max()
for e in edges.sort_values("weight").itertuples():
    a, b = nodes.loc[e.source], nodes.loc[e.target]
    same = a.cluster == b.cluster
    ax.plot([a.x, b.x], [a.y, b.y], color=P.CAT[int(a.cluster) - 1] if same else "#c8c8c8",
            lw=0.2 + 2.2 * e.weight / wmax, alpha=0.35 if same else 0.25, zorder=1)
fmax = nodes.freq.max()
for k, r in nodes.iterrows():
    ax.scatter(r.x, r.y, s=20 + 520 * (r.freq / fmax), color=P.CAT[int(r.cluster) - 1], edgecolor="white",
               lw=0.8, zorder=3)
# labels: offset slightly; larger font for frequent keywords
from cmnp.labels import repel
texts = []
for k, r in nodes.sort_values("freq").iterrows():
    fs = 5.8 + 2.6 * np.sqrt(r.freq / fmax)
    texts.append(ax.text(r.x, r.y + 0.015 + 0.035 * np.sqrt(r.freq / fmax), k, ha="center", va="bottom",
                         fontsize=fs, color=P.INK, zorder=4,
                         bbox=dict(boxstyle="round,pad=0.06", fc="white", ec="none", alpha=0.7)))
ax.margins(0.06)
repel(ax, texts)
cl = pd.read_csv(TABLES / "keyword_clusters.csv")
from matplotlib.lines import Line2D
hand = [Line2D([], [], marker="o", ls="", color=P.CAT[c - 1], ms=6,
               label=f"Cluster {c}: " + ", ".join(t.split(", ")[:3])) for c, t in zip(cl.cluster, cl["top keywords"])]
ax.legend(handles=hand, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=6.8)
ax.axis("off")
ax.margins(0.06)
P.save(fig, "Fig7_keyword_network")
