# %% [markdown]
# Figure S1 - cross-validated recall of the screening classifier against the share of records screened.

# %%
import _bootstrap  # noqa: F401
import pandas as pd
import matplotlib.pyplot as plt
from cmnp import plotting as P
from cmnp.config import ML_CURVE

P.setup()
d = pd.read_csv(ML_CURVE)
v = P.values()
fig, ax = plt.subplots(figsize=(P.WIDTH_SINGLE, 70 * P.MM))
ax.plot(d.screened_frac * 100, d.recall * 100, color=P.CAT[0], lw=1.6, label="Classifier ranking")
ax.plot([0, 100], [0, 100], color=P.GREY, lw=0.8, ls="--", label="Random order")
ax.axhline(95, color=P.CAT[1], lw=0.7, ls=":")
ax.set_xlabel("Records screened (%)"); ax.set_ylabel("Relevant records found (%)")
ax.set_xlim(0, 100); ax.set_ylim(0, 102)
ax.legend(loc="lower right")
ax.text(3, 97, f"AUC = {v['ml_auc']}; WSS@95 = {v['ml_wss95']}%", fontsize=6.8, color=P.INK2)
ax.grid(True)
P.save(fig, "FigS1_ml_recall")
