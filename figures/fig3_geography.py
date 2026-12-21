# %% [markdown]
# Figure 3 - (a) leading countries of included studies (single- vs multi-country papers);
# (b) leading journals.

# %%
import _bootstrap  # noqa: F401
import textwrap
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import FIGDATA
from cmnp.geo import ISO2

P.setup()
c = pd.read_csv(FIGDATA / "fig3a_countries.csv", keep_default_na=False).head(15).iloc[::-1]
j = pd.read_csv(FIGDATA / "fig3b_journals.csv")
j = j.head(10).iloc[::-1]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(P.WIDTH_DOUBLE, 85 * P.MM), gridspec_kw={"width_ratios": [1, 1.25]})
names = [ISO2.get(x, x) for x in c.country]
other = c.papers - c.scp - c.mcp
ax1.barh(names, c.scp, color=P.CAT[0], height=0.7, label="Single-country (first author)", edgecolor="white", lw=0.5)
ax1.barh(names, c.mcp, left=c.scp, color=P.CAT[1], height=0.7, label="Multi-country (first author)", edgecolor="white", lw=0.5)
ax1.barh(names, other.clip(lower=0), left=c.scp + c.mcp, color="#d9d9d9", height=0.7,
         label="Co-author only", edgecolor="white", lw=0.5)
for y, n in enumerate(c.papers):
    ax1.text(n + 0.3, y, str(n), va="center", fontsize=6.5, color=P.INK2)
ax1.set_xlabel("Included studies (n)")
ax1.legend(loc="lower right")
ax1.xaxis.grid(True); ax1.set_axisbelow(True)
P.panel_label(ax1, "a", x=-0.28)

jn = ["\n".join(textwrap.wrap(x, 38)) for x in j.journal]
ax2.barh(jn, j.papers, color=P.CAT[0], height=0.65)
for y, n in enumerate(j.papers):
    ax2.text(n + 0.15, y, str(n), va="center", fontsize=6.5, color=P.INK2)
ax2.set_xlabel("Included studies (n)")
ax2.tick_params(axis="y", labelsize=6.5)
ax2.xaxis.grid(True); ax2.set_axisbelow(True)
P.panel_label(ax2, "b", x=-0.62)
fig.tight_layout(w_pad=1.5)
P.save(fig, "Fig3_geography_journals")
