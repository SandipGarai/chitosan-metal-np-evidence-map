# %% [markdown]
# Figure 8 - keywords most typical of 2016-2020 vs 2021-2026
# (weighted log-odds with informative Dirichlet prior; z-scores).

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import FIGDATA, PERIOD_SPLIT, YEAR_MAX, YEAR_MIN

P.setup()
d = pd.read_csv(FIGDATA / "fig8_thematic_shift.csv").sort_values("z")
fig, ax = plt.subplots(figsize=(P.WIDTH_ONEHALF, 105 * P.MM))
y = np.arange(len(d))
col = np.where(d.z > 0, P.CAT[1], P.CAT[0])
ax.hlines(y, 0, d.z, color=col, lw=1.6)
ax.scatter(d.z, y, color=col, s=26, edgecolor="white", lw=0.6, zorder=3)
ax.axvline(0, color=P.INK2, lw=0.7)
for s in (-1.96, 1.96):
    ax.axvline(s, color=P.GREY, lw=0.6, ls=":")
ax.set_yticks(y); ax.set_yticklabels(d.keyword, fontsize=6.8)
ax.set_xlabel("z-score of log-odds ratio")
ax.text(0.02, 1.01, f"More typical of {YEAR_MIN}–{PERIOD_SPLIT - 1}", transform=ax.transAxes, color=P.CAT[0], fontsize=7, ha="left")
ax.text(0.98, 1.01, f"More typical of {PERIOD_SPLIT}–{YEAR_MAX}", transform=ax.transAxes, color=P.CAT[1], fontsize=7, ha="right")
ax.xaxis.grid(True)
P.save(fig, "Fig8_thematic_shift")
