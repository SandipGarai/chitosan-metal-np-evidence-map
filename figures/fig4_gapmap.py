# %% [markdown]
# Figure 4 - evidence-gap map: (a) metal x pathogen genus; (b) metal x highest test level.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import FIGDATA
from cmnp.dictionaries import METAL_NAMES

P.setup()
g = pd.read_csv(FIGDATA / "fig4a_gapmap_metal_genus.csv", index_col=0)
lv = pd.read_csv(FIGDATA / "fig4b_metal_level.csv", index_col=0)
rows = [f"{METAL_NAMES[m]} ({m})" for m in g.index]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(P.WIDTH_DOUBLE, (28 + 6.5 * len(g)) * P.MM),
                               gridspec_kw={"width_ratios": [g.shape[1], lv.shape[1] + 0.6]})


def heat(ax, M, xlabels, vmax):
    ax.imshow(M.values, cmap=P.SEQ_CMAP, vmin=0, vmax=vmax, aspect="auto")
    for i in range(M.shape[0]):
        for k in range(M.shape[1]):
            val = M.values[i, k]
            ax.text(k, i, "–" if val == 0 else str(int(val)), ha="center", va="center", fontsize=6.3,
                    color="white" if val > 0.55 * vmax else (P.GREY if val == 0 else P.INK))
    ax.set_xticks(range(M.shape[1]))
    ax.set_xticklabels(xlabels, rotation=45, ha="right", fontsize=6.8)
    ax.set_xticks(np.arange(-.5, M.shape[1]), minor=True)
    ax.set_yticks(np.arange(-.5, M.shape[0]), minor=True)
    ax.grid(which="minor", color="white", lw=1.2)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)


vmax = max(g.values.max(), lv.values.max())
heat(ax1, g, [f"$\\it{{{x}}}$" if " " not in x and x[0].isupper() else x for x in g.columns], vmax)
ax1.set_yticks(range(len(rows))); ax1.set_yticklabels(rows, fontsize=7)
ax1.set_xlabel("Pathogen genus (15 most studied)")
P.panel_label(ax1, "a", x=-0.2)
heat(ax2, lv, list(lv.columns), vmax)
ax2.set_yticks([])
ax2.set_xlabel("Highest test level")
P.panel_label(ax2, "b", x=-0.08)
fig.tight_layout(w_pad=1.0)
P.save(fig, "Fig4_evidence_gap_map")
