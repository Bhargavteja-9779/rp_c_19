"""Shared figure style: validated light-mode categorical slots, marker + line-style redundancy (grayscale-safe)."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, INK2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"      # categorical slots 1-4 (validated adjacent)
NEUTRAL = "#8a8a8a"

# method -> (colour, marker, linestyle); everything outside the four focal methods is neutral grey
STYLE = {
    "GB-MRM": (BLUE, "o", "-"), "GB-native": (ORANGE, "s", "--"), "GB-MCAR": (AQUA, "^", "-."), "GB-presence": (YELLOW, "D", ":"),
    "LR-imp": (NEUTRAL, "v", "-"), "MLP-imp": (NEUTRAL, "P", "-"), "XGB-native": (NEUTRAL, "X", "-"),
    "CatBoost-native": (NEUTRAL, "<", "-"), "GB-impute": (NEUTRAL, ">", "-"), "GB-IW": (NEUTRAL, "h", "-"),
}
PRETTY = {"GB-MRM": "GB-MRM (proposed)"}
FOCAL = ["GB-MRM", "GB-native", "GB-MCAR", "GB-presence"]


def sty(m):
    return STYLE.get(m, (NEUTRAL, "o", "-"))


def setup():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.04,
        "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 1.6,
        "lines.markersize": 5, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def panel_label(ax, s, dx=-0.12, dy=1.04):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom", ha="left", color=INK)


def save(fig, path_stem):
    for ext in ("png", "pdf"):
        fig.savefig(f"{path_stem}.{ext}")
    plt.close(fig)
