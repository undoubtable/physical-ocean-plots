"""Replot the proxy locations in Tierney et al. (2020), Nature, Figure 1."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / ".agents" / "skills" / "physical-ocean-plots" / "scripts"))
from ocean_style import configure_style


PROXIES = {
    "delo": (r"$\delta^{18}\mathrm{O}$", "#234978"),
    "mg": ("Mg/Ca", "#ba5139"),
    "uk": (r"$\mathrm{U}_{37}^{\mathrm{K}\prime}$", "#16826c"),
    "tex": (r"$\mathrm{TEX}_{86}$", "#dfa22a"),
}
# Counts from the published Figure 1 legend, independently of the source CSV.
PANELS = [
    ("LGM", "Last Glacial Maximum", "23–19 ka", {"delo": 594, "mg": 150, "uk": 192, "tex": 20}),
    ("LH", "Late Holocene", "4–0 ka", {"delo": 513, "mg": 129, "uk": 218, "tex": 19}),
]


def read_proxy_locations():
    with (HERE / "proxy_locations.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    if {row["period"] for row in rows} != {p[0] for p in PANELS}:
        raise ValueError("Unexpected time intervals in the source table.")
    locations = {}
    for period, _, _, expected in PANELS:
        records = [row for row in rows if row["period"] == period]
        if Counter(row["proxy"] for row in records) != expected:
            raise ValueError(f"{period} proxy counts do not match the published legend.")
        if [int(row["source_row"]) for row in records] != list(range(1, len(records) + 1)):
            raise ValueError(f"Missing, duplicated or reordered source rows for {period}.")
        for proxy in PROXIES:
            points = [(float(r["longitude"]), float(r["latitude"])) for r in records if r["proxy"] == proxy]
            lon, lat = np.asarray(points).T
            if not (np.all(np.abs(lon) <= 180) and np.all(np.abs(lat) <= 90)):
                raise ValueError(f"Invalid geographical coordinate in {period}, {proxy}.")
            locations[period, proxy] = np.deg2rad([lon, lat])
    return locations


def land_paths():
    with (HERE / "ne_110m_land.geojson").open(encoding="utf-8") as source:
        features = json.load(source)["features"]
    paths = []
    for feature in features:
        polygon = feature["geometry"]
        if polygon["type"] != "Polygon":
            raise ValueError(f"Unexpected geometry: {polygon['type']}")
        rings = []
        for ring in polygon["coordinates"]:
            vertices = np.deg2rad(ring)
            codes = np.full(len(vertices), MplPath.LINETO, dtype=np.uint8)
            codes[0], codes[-1] = MplPath.MOVETO, MplPath.CLOSEPOLY
            rings.append(MplPath(vertices, codes))
        paths.append(MplPath.make_compound_path(*rings))
    return paths


def draw_basemap(ax, land):
    ax.set_facecolor("#f7fafb")
    ax.spines["geo"].set_linewidth(0.45)
    ax.spines["geo"].set_edgecolor("#97a9af")
    ax.set_xticks(np.deg2rad([-120, -60, 0, 60, 120]))
    ax.set_yticks(np.deg2rad([-60, -30, 0, 30, 60]))
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    ax.grid(color="#c1ced1", linewidth=0.35, linestyle=(0, (1.8, 3.2)))
    # Project the supplied geographic vertices directly. The geographic axes
    # otherwise subdivide each short coastline segment dozens of times.
    for path in land:
        projected = MplPath(ax.transProjection.transform(path.vertices), path.codes)
        ax.add_patch(PathPatch(projected, transform=ax.transAffine + ax.transAxes,
                               facecolor="#dfddd4", edgecolor="#92938b",
                               linewidth=0.28, zorder=2))
    for latitude, label in [(-60, "60° S"), (0, "0°"), (60, "60° N")]:
        ax.annotate(label, (-np.pi, np.deg2rad(latitude)), xytext=(-3, 0),
                    textcoords="offset points", ha="right", va="center",
                    fontsize=6.7, color="#4c5b60", annotation_clip=False)
    # Longitude labels sit in the sparsely sampled southern high latitudes.
    for longitude, label in [(-120, "120° W"), (0, "0°"), (120, "120° E")]:
        ax.text(np.deg2rad(longitude), np.deg2rad(-72), label,
                ha="center", va="center", fontsize=6.4, color="#4c5b60", zorder=4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=HERE)
    parser.add_argument("--strict-font", action="store_true")
    args = parser.parse_args()
    family = configure_style(strict_font=args.strict_font)
    locations = read_proxy_locations()
    land = land_paths()

    fig = plt.figure(figsize=(153 / 25.4, 177 / 25.4))
    for index, (period, name, ages, expected) in enumerate(PANELS):
        top = 0.945 - index * 0.497
        ax = fig.add_axes([0.090, top - 0.380, 0.873, 0.380], projection="mollweide")
        draw_basemap(ax, land)
        handles = []
        for key, (label, color) in PROXIES.items():
            lon, lat = locations[period, key]
            ax.scatter(lon, lat, s=10.5, c=color, edgecolors="#293745", linewidths=0.19,
                       marker="o", zorder=3)
            handles.append(Line2D([], [], color="none", marker="o", markerfacecolor=color,
                                  markeredgecolor="white", markeredgewidth=0.2, markersize=4.8,
                                  label=f"{label} ({expected[key]})"))
        fig.text(0.055, top + 0.015, "ab"[index], fontsize=11.5, fontweight="bold", va="bottom")
        fig.text(0.105, top + 0.015, name, fontsize=12.2, fontweight="bold", va="bottom")
        fig.text(0.965, top + 0.016, f"{ages}   |   {sum(expected.values())} records",
                 fontsize=8.0, ha="right", va="bottom", color="#44535b")
        ax.legend(handles=handles, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.045),
                  fontsize=8.2, handlelength=0.8, handletextpad=0.30, columnspacing=1.45)
    args.outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.outdir / "proxy-locations.pdf")
    fig.savefig(args.outdir / "proxy-locations.png", dpi=330)
    plt.close(fig)
    print(f"Verified all eight published proxy counts. Rendered 1,835 records using {family}.")


if __name__ == "__main__":
    main()
