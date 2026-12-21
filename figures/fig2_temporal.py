# %% [markdown]
# Figure 2 - (a) annual publications with negative-binomial fits; (b) highest evidence level by year.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import FIGDATA, LAST_COMPLETE_YEAR

P.setup()
a = pd.read_csv(FIGDATA / "fig2a_annual_counts.csv")
lv = pd.read_csv(FIGDATA / "fig2b_level_by_year.csv").set_index("year")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(P.WIDTH_DOUBLE, 72 * P.MM), gridspec_kw={"width_ratios": [1, 1.15]})
series = [("core", "Scopus core corpus", P.CAT[0]), ("included", "Included primary studies", P.CAT[1])]
for col, lab, c in series:
    comp = a[a.complete_year]
    ax1.fill_between(comp.year, comp[f"{col}_lo"], comp[f"{col}_hi"], color=c, alpha=0.15, lw=0)
    ax1.plot(comp.year, comp[f"{col}_fit"], color=c, lw=1.2, ls="--")
    ax1.plot(a.year, a[col], "o", color=c, ms=4, mec="white", mew=0.6, label=lab)
    part = a[~a.complete_year]
    ax1.plot(part.year, part[col], "o", mfc="white", mec=c, ms=4, mew=1)
ax1.set_yscale("log")
lo_, hi_ = ax1.get_ylim()
ax1.set_ylim(lo_, hi_ * 4)
ax1.set_ylabel("Records per year (log scale)")
ax1.set_xlabel("Publication year")
ax1.set_xticks(a.year[::2])
ax1.yaxis.grid(True, which="major")
ax1.legend(loc="upper left", handletextpad=0.3)
ax1.text(a.year.max(), ax1.get_ylim()[0] * 1.3, f"open = partial\nyear ({a.year.max()})", ha="right",
         va="bottom", fontsize=6.5, color=P.INK2)
P.panel_label(ax1, "a")

cols = [c for c in ["In vitro", "Postharvest/detached", "Greenhouse/pot", "Field", "Not clear"] if c in lv.columns]
tot = lv[cols].sum(1).replace(0, np.nan)
prop = lv[cols].div(tot, axis=0) * 100
bottom = np.zeros(len(prop))
for c in cols:
    ax2.bar(prop.index, prop[c].fillna(0), bottom=bottom, color=P.ORDINAL_LEVELS[c], width=0.8,
            edgecolor="white", linewidth=0.6, label=c)
    bottom += prop[c].fillna(0).values
for x, n in zip(prop.index, tot.fillna(0).astype(int)):
    ax2.text(x, 101.5, str(n), ha="center", va="bottom", fontsize=6.3, color=P.INK2)
ax2.set_ylim(0, 108)
ax2.set_ylabel("Share of included studies (%)")
ax2.set_xlabel("Publication year")
ax2.set_xticks(prop.index[::2])
ax2.legend(title="Highest test level", loc="upper left", bbox_to_anchor=(1.0, 1.0), title_fontsize=7)
P.panel_label(ax2, "b")
fig.tight_layout(w_pad=2.5)
P.save(fig, "Fig2_temporal")
