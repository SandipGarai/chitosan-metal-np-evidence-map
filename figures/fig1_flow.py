# %% [markdown]
# Figure 1 - ROSES/PRISMA-style flow diagram. All numbers come from results/values.json.

# %%
import _bootstrap  # noqa: F401
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from cmnp import plotting as P

P.setup(7.5)
v = P.values()
prov = v.get("provisional", False)

fig, ax = plt.subplots(figsize=(P.WIDTH_DOUBLE, 135 * P.MM))
ax.set_xlim(0, 100); ax.set_ylim(8 if prov else 19, 99); ax.axis("off")


def box(x, y, w, h, text, fc="#eef5fd", ec="#2370cd", bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                fc=fc, ec=ec, lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7.2,
            fontweight="bold" if bold else "normal", color=P.INK, wrap=True, linespacing=1.35)


def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=P.INK2))


side = dict(fc="#f5f5f5", ec="#9c9c9c")
box(2, 84, 44, 13, f"Records identified (n = {v['n_ident_total']})\n"
                   f"Scopus web export Q1/Q2: {v['n_ident_scopus_web']}\n"
                   f"Scopus, PubMed, Google Scholar,\nSemantic Scholar (Publish or Perish): {v['n_ident_previous']}")
box(54, 84, 44, 13, f"Removed before screening (n = {int(str(v['n_ident_total']).replace(',', '')) - int(str(v['n_corpus']).replace(',', '')):,})\n"
                    f"Duplicates: {v['n_dup_total']}; books/chapters: {v['n_books']}\n"
                    f"Non-English: {v['n_nonenglish_total']}; no title: {v['n_blank']}", **side)
arrow(46, 90.5, 54, 90.5)
box(2, 63, 44, 13, f"Records screened (n = {v['n_corpus']})\n"
                   f"Rule-based tiering: human tier {v['n_tier_H']};\nlow-likelihood {v['n_tier_L']}; rule-excluded {v['n_tier_X']}")
arrow(24, 84, 24, 76)
box(54, 63, 44, 13, f"Excluded at title/abstract (n = {v['n_ta_excluded']})\n"
                    f"Audit of rule-excluded records: {v['n_audit_missed']} of {v.get('n_audit_total', 'NA')} relevant\n"
                    f"ML-ranked unscreened records checked: {v['n_ml_checked']}", **side)
arrow(46, 69.5, 54, 69.5)
box(2, 42, 44, 13, f"Reports sought / assessed in full text\n(n = {v['n_ft_assessed']})")
arrow(24, 63, 24, 55)
box(54, 42, 44, 13, f"Full text not obtained: {v['n_ft_not_retrieved']} ({v.get('n_ft_abstract_only', 'NA')} kept on abstract)\n"
                    f"Reports excluded: {v['n_ft_excluded']}\n(incl. {v.get('n_ft_excl_unavailable', 'NA')} full text unavailable; reasons in Table S3)", **side)
arrow(46, 48.5, 54, 48.5)
box(2, 21, 44, 13, f"Studies included in the systematic map\n(n = {v['n_included']})", fc="#d6e8fb", bold=True)
arrow(24, 42, 24, 34)
box(54, 21, 44, 13, f"Scopus core corpus for bibliometric mapping\n(n = {v['n_core_2016_2026']} records, 2016-2026)", fc="#fff4e5", ec="#f47230")
for y, lab in [(90.5, "Identification"), (69.5, "Screening"), (48.5, "Eligibility"), (27.5, "Included")]:
    pass
if prov:
    ax.text(50, 14, "PROVISIONAL: numbers will update automatically after human screening",
            ha="center", color="#c62828", fontsize=7.5, fontweight="bold")
P.save(fig, "Fig1_flow")
