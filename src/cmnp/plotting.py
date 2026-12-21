"""Shared figure style. Change fonts/sizes/colours here once for all figures."""
import json
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from .config import FIGOUT, VALUES_JSON

MM = 1 / 25.4
WIDTH_SINGLE, WIDTH_ONEHALF, WIDTH_DOUBLE = 90 * MM, 140 * MM, 190 * MM

# categorical slots (fixed order, colour-vision-deficiency validated)
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GREY, INK, INK2 = "#9c9c9c", "#191919", "#555555"
BLUE_SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
ORDINAL_LEVELS = {"In vitro": "#9dc8f7", "Postharvest/detached": "#519ced",
                  "Greenhouse/pot": "#2370cd", "Field": "#0e3d7e", "Not clear": "#d9d9d9"}
SEQ_CMAP = LinearSegmentedColormap.from_list("seq", ["#ffffff"] + BLUE_SEQ)
DIV_CMAP = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f4a0a0", "#c62828"])


def setup(base=8):
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": base, "axes.titlesize": base + 1, "axes.labelsize": base + 0.5,
        "xtick.labelsize": base - 0.5, "ytick.labelsize": base - 0.5, "legend.fontsize": base - 0.5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.grid": False,
        "grid.color": "#e6e6e6", "grid.linewidth": 0.5, "legend.frameon": False,
        "savefig.dpi": 600, "figure.dpi": 150, "pdf.fonttype": 42, "svg.fonttype": "none",
    })


def panel_label(ax, letter, x=-0.12, y=1.04):
    ax.text(x, y, f"({letter})", transform=ax.transAxes, fontsize=10, fontweight="bold",
            va="bottom", ha="left", color=INK)


def save(fig, name):
    """Saves PNG (600 dpi, for Word) + PDF (vector, for submission)."""
    FIGOUT.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(FIGOUT / f"{name}.{ext}", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("saved", FIGOUT / f"{name}.png")


def values():
    return json.loads(VALUES_JSON.read_text(encoding="utf-8"))
