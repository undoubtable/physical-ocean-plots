"""Plot delayed-mode Argo float 5900446, cycle 1, in temperature–salinity space."""

import argparse
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.ticker import MultipleLocator
import numpy as np

EXAMPLE = Path(__file__).resolve().parent
sys.path.insert(0, str(EXAMPLE.parents[1] / ".agents" / "skills" / "physical-ocean-plots" / "scripts"))
from ocean_style import configure_style


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict-font", action="store_true")
    parser.add_argument("--outdir", type=Path, default=EXAMPLE)
    args = parser.parse_args()
    family = configure_style(strict_font=args.strict_font)

    cast = np.genfromtxt(EXAMPLE / "argo_5900446_001.csv", delimiter=",", names=True)
    p, sal, temp = (cast[key] for key in cast.dtype.names)
    minimum = np.argmin(sal)

    fig, ax = plt.subplots(figsize=(140 / 25.4, 103 / 25.4))
    fig.subplots_adjust(left=.135, right=.79, top=.87, bottom=.15)
    ax.set_title("South Pacific · Argo float 5900446", loc="left", pad=10, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e5e9ea", linewidth=.45)
    ax.set_axisbelow(True)
    colors = ListedColormap(plt.colormaps["viridis_r"](np.linspace(.10, .94, 256)))
    samples = ax.scatter(sal, temp, c=p, vmin=0, vmax=1900, cmap=colors,
                         s=16, linewidths=.32, edgecolors="#303936", zorder=3)
    ax.set(xlabel="Practical Salinity (PSS-78)", ylabel="In situ temperature (°C)",
           xlim=(34.29, 34.66), ylim=(1.8, 16.5))
    ax.xaxis.set_major_locator(MultipleLocator(.1))
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.tick_params(direction="out", length=3)

    # Anchor each label to a measured point, using its exact value from the CSV.
    leader = dict(arrowstyle="-", color="#575f63", linewidth=.55, shrinkB=3)
    annotations = [
        (0, f"{p[0]:g} dbar", (34.448, 15.05)),
        (minimum, f"Salinity minimum\n{p[minimum]:,.0f} dbar", (34.313, 8.65)),
        (-1, f"{p[-1]:,.0f} dbar", (34.575, 4.65)),
    ]
    for i, label, position in annotations:
        ax.annotate(label, xy=(sal[i], temp[i]), xytext=position, fontsize=8,
                    va="center", arrowprops=leader, linespacing=1.12)

    cax = fig.add_axes([.833, .265, .019, .54])
    colorbar = fig.colorbar(samples, cax=cax, ticks=[0, 500, 1000, 1500, 1900])
    colorbar.ax.invert_yaxis()
    colorbar.set_label("Sea pressure (dbar)")
    colorbar.ax.tick_params(length=2.5)
    args.outdir.mkdir(parents=True, exist_ok=True)
    for fmt in ("pdf", "png"):
        fig.savefig(args.outdir / f"argo-ts.{fmt}", dpi=320)
    plt.close(fig)
    print(f"Rendered {len(p)} levels with {family}.")


if __name__ == "__main__":
    main()
