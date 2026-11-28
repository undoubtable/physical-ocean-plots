"""Redraw global seasonal mixed-layer depth in Sallée et al. (2021), Figure 2e–f."""

import argparse
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / ".agents" / "skills" / "physical-ocean-plots" / "scripts"))
from ocean_style import configure_style


def make_figure(grid):
    with (HERE.parent / "nature-glacial-sst" / "ne_110m_land.geojson").open(encoding="utf-8") as stream:
        features = json.load(stream)["features"]
    # Use the global exterior outlines. Data are drawn over the retained ocean grid.
    land = [feature["geometry"]["coordinates"][0] for feature in features]
    palette = LinearSegmentedColormap.from_list(
        "mixed_layer_depth", ["#eef7f5", "#abdbd0", "#51adab", "#1c7694", "#17466a", "#142746"])
    figure = plt.figure(figsize=(140 / 25.4, 145 / 25.4))
    panels = [
        ("summer_m", "(e)  Summer mixed-layer depth", 0.568, [0, 25, 50, 75, 100]),
        ("winter_m", "(f)  Winter mixed-layer depth", 0.100, [0, 100, 200, 300, 400]),
    ]
    for field, title, baseline, ticks in panels:
        ax = figure.add_axes([0.096, baseline, 0.774, 0.359])
        ax.set_facecolor("white")
        ax.add_collection(PolyCollection(land, facecolor="#d6d4c9", edgecolor="#9d9d94",
                                         linewidth=0.26, zorder=1))
        mesh = ax.pcolormesh(grid["longitude"], grid["latitude"],
                             np.ma.masked_invalid(grid[field]), shading="nearest",
                             cmap=palette, vmin=0, vmax=ticks[-1], rasterized=True,
                             zorder=2)
        ax.set(xlim=(-180, 180), ylim=(-90, 90), aspect="equal",
               xticks=[-120, -60, 0, 60, 120], yticks=[-60, 0, 60])
        ax.set_xticklabels(["120°W", "60°W", "0°", "60°E", "120°E"])
        ax.set_yticklabels(["60°S", "0°", "60°N"])
        ax.tick_params(labelsize=8, length=2.6, pad=2)
        ax.set_title(title, loc="left", fontsize=10, pad=5)
        cax = figure.add_axes([0.892, baseline + 0.046, 0.018, 0.267])
        cb = figure.colorbar(mesh, cax=cax, ticks=ticks, extend="both", extendfrac=0.045)
        cb.ax.tick_params(labelsize=7.5, length=2, pad=2)
        cb.ax.set_title("m", fontsize=8, pad=5)
    return figure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=HERE)
    parser.add_argument("--strict-font", action="store_true")
    args = parser.parse_args()
    family = configure_style(strict_font=args.strict_font)
    with np.load(HERE / "seasonal_mld.npz", allow_pickle=False) as grid:
        fig = make_figure(grid)
    args.outdir.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(args.outdir / f"mixed-layer.{ext}", dpi=280, facecolor="white")
    plt.close(fig)
    print(f"Exported mixed-layer.pdf and mixed-layer.png with {family}.")


if __name__ == "__main__":
    main()
