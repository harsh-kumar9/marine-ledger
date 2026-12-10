"""Plot six previously measured tooth drawings from Page and Willan, figure 2C."""

import json
import math
from pathlib import Path
from statistics import mean
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
teeth = json.loads((root / "figure.json").read_text())["teeth"]
lengths = {
    row: [math.dist(t["apical_tip_xy"], t["base_xy"]) for t in teeth if t["row"] == row]
    for row in (1, 7, 28)
}
baseline = mean(lengths[1])
fig, ax = plt.subplots(figsize=(5.8, 3.55), layout="constrained")
for x, (row, values) in enumerate(lengths.items()):
    ratios = [v / baseline for v in values]
    ax.plot([x - 0.14, x + 0.14], [mean(ratios)] * 2, c="#4a5355", lw=1.7, zorder=1)
    ax.scatter(
        [x - 0.065, x + 0.065],
        ratios,
        marker="D" if row == 28 else "o",
        s=68,
        color="#a74825" if row == 28 else "#146779",
        edgecolors="white",
        linewidths=0.8,
        zorder=3,
    )
ax.set(
    xlim=(-0.5, 2.5),
    ylim=(0.65, 1.58),
    xticks=[0, 1, 2],
    xticklabels=["Row 1\nSerrated", "Row 7\nSerrated", "Row 28\nSmooth"],
    yticks=[0.7, 0.9, 1.1, 1.3, 1.5],
    ylabel="Length relative to row 1 mean",
)
ax.set_title(
    "Six teeth on one snail’s feeding ribbon",
    loc="left",
    fontsize=15,
    pad=16,
    weight="bold",
)
ax.set_xlabel("Row 1 is oldest. Each point is one tooth.", labelpad=9)
ax.grid(axis="y", color="#dde3e5", linewidth=0.8)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(length=0, pad=6)
fig.savefig(root / "tooth-rows.png", dpi=200)
