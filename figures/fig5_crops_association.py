# %% [markdown]
# Figure 5 - (a) crops x pathogen groups (bubble = number of studies);
# (b) metal x pathogen group association: adjusted standardized residuals.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import FIGDATA
from cmnp.dictionaries import PATHOGEN_GROUP_ORDER, METAL_NAMES

P.setup()
cp = pd.read_csv(FIGDATA / "fig5a_crop_pathogen.csv")
rs = pd.read_csv(FIGDATA / "fig5b_metal_group_residuals.csv")
v = P.values()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(P.WIDTH_DOUBLE, 92 * P.MM), gridspec_kw={"width_ratios": [1.25, 1]})
crops = cp.groupby("crop", sort=False)["n"].sum()
crops = crops[crops > 0].index.tolist()[::-1]
groups = [g for g in PATHOGEN_GROUP_ORDER if cp.loc[cp.group == g, "n"].sum() > 0]
gcol = {"Cereals": P.CAT[3], "Vegetables": P.CAT[2], "Fruits": P.CAT[1], "Legumes": P.CAT[6], "Industrial": P.CAT[0]}
for _, r in cp[cp.crop.isin(crops) & cp.group.isin(groups) & (cp.n > 0)].iterrows():
    ax1.scatter(groups.index(r.group), crops.index(r.crop), s=14 + 11 * r.n, color=gcol[r.crop_group],
                alpha=0.85, edgecolor="white", lw=0.8, zorder=3)
    ax1.text(groups.index(r.group), crops.index(r.crop), str(int(r.n)), ha="center", va="center",
             fontsize=5.8, color="white" if r.n >= 6 else P.INK, zorder=4)
ax1.set_xticks(range(len(groups))); ax1.set_xticklabels(groups, rotation=30, ha="right")
ax1.set_yticks(range(len(crops))); ax1.set_yticklabels(crops, fontsize=6.8)
ax1.set_xlim(-0.6, len(groups) - 0.4); ax1.set_ylim(-0.7, len(crops) - 0.3)
ax1.grid(True, color="#eeeeee", lw=0.5); ax1.set_axisbelow(True)
from matplotlib.lines import Line2D
hand = [Line2D([], [], marker="o", ls="", color=c, ms=5, label=k) for k, c in gcol.items()]
ax1.legend(handles=hand, title="Crop group", loc="upper left", bbox_to_anchor=(1.0, 1.0), title_fontsize=7)
ax1.set_xlabel("Pathogen group")
P.panel_label(ax1, "a", x=-0.33)

metals = list(dict.fromkeys(rs.metal)); grps = list(dict.fromkeys(rs.group))
M = rs.pivot(index="metal", columns="group", values="adj_resid").loc[metals, grps]
Q = rs.pivot(index="metal", columns="group", values="q_BH").loc[metals, grps]
O = rs.pivot(index="metal", columns="group", values="observed").loc[metals, grps]
lim = max(3, np.nanmax(np.abs(M.values)))
im = ax2.imshow(M.values, cmap=P.DIV_CMAP, vmin=-lim, vmax=lim, aspect="auto")
for i in range(M.shape[0]):
    for k in range(M.shape[1]):
        star = "*" if Q.values[i, k] < 0.05 else ""
        ax2.text(k, i, f"{M.values[i, k]:+.1f}{star}\n(n = {int(O.values[i, k])})", ha="center", va="center",
                 fontsize=6.5, color=P.INK)
ax2.set_xticks(range(len(grps))); ax2.set_xticklabels(grps, rotation=30, ha="right")
ax2.set_yticks(range(len(metals)))
ax2.set_yticklabels([METAL_NAMES.get(m, "Other metals") for m in metals])
ax2.tick_params(length=0)
for s in ax2.spines.values():
    s.set_visible(False)
cb = fig.colorbar(im, ax=ax2, fraction=0.05, pad=0.03)
cb.set_label("Adjusted standardized residual", fontsize=7); cb.ax.tick_params(labelsize=6.5); cb.outline.set_visible(False)
ax2.set_title(f"χ² = {v['chi2']}, df = {v['chi2_df']}, Monte-Carlo p {v['chi2_p']}", fontsize=7, color=P.INK2)
P.panel_label(ax2, "b", x=-0.3)
fig.tight_layout(w_pad=2)
P.save(fig, "Fig5_crops_association")
