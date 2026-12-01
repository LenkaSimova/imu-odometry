"""Shared plot style for the experiments."""

import matplotlib.pyplot as plt

AXES = ("x", "y", "z")
COLORS = ("#2a78d6", "#eb6834", "#1baf7a")
INK, MUTED, GRID = "#1f1f1e", "#6b6a66", "#e4e3df"
STANCE = "#cde2fb"


def use_style() -> None:
    plt.rcParams.update({
        "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False,
        "lines.linewidth": 0.7, "legend.frameon": False, "font.size": 9,
    })
