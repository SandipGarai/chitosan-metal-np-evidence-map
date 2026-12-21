# %% [markdown]
# Figure 6 - (a) share of studies reporting each attribute (95% Clopper-Pearson CI);
# (b) change in the odds of reporting per publication year (logistic regression, 95% CI).

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import FIGDATA

P.setup()
r = pd.read_csv(FIGDATA / "fig6_reporting.csv").sort_values("pct")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(P.WIDTH_DOUBLE, 70 * P.MM), sharey=True,
                               gridspec_kw={"width_ratios": [1.2, 1]})
y = np.arange(len(r))
ax1.hlines(y, r.lo, r.hi, color=P.CAT[0], lw=1.4)
ax1.plot(r.pct, y, "o", color=P.CAT[0], ms=5, mec="white", mew=0.6)
for yy, p, n in zip(y, r.pct, r.n):
    ax1.text(102, yy, f"{p:.0f}% (n = {n})", va="center", fontsize=6.5, color=P.INK2)
ax1.set_yticks(y); ax1.set_yticklabels(r.attribute)
ax1.set_xlim(0, 125); ax1.set_xticks([0, 25, 50, 75, 100])
ax1.set_xlabel("Studies reporting (%)")
ax1.xaxis.grid(True); ax1.set_axisbelow(True)
P.panel_label(ax1, "a", x=-0.5)

col = np.where(r.q_BH < 0.05, P.CAT[1], P.GREY)
ax2.hlines(y, r.OR_lo, r.OR_hi, color=col, lw=1.4)
ax2.scatter(r.OR_year, y, color=col, s=24, edgecolor="white", lw=0.6, zorder=3)
ax2.axvline(1, color=P.INK2, lw=0.7, ls=":")
ax2.set_xlabel("Odds ratio per publication year")
ax2.xaxis.grid(True)
ax2.set_axisbelow(True)
ax2.text(0.99, 1.01, "orange: BH-adjusted q < 0.05; grey: not significant", transform=ax2.transAxes,
         fontsize=6.3, color=P.INK2, ha="right", va="bottom")
P.panel_label(ax2, "b", x=-0.06)
fig.tight_layout(w_pad=1.2)
P.save(fig, "Fig6_reporting")
