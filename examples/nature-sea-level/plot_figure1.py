"""Redraw Frederikse et al. (2020), Fig. 1, from the authors' plotting coordinates."""

import argparse
import hashlib
from io import BytesIO
import os
from pathlib import Path
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.legend_handler import HandlerTuple
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / ".agents" / "skills" / "physical-ocean-plots" / "scripts"))
from ocean_style import configure_style

COMMIT = "eb3155da7255cd7e17cd574464e730b6ba16cb7d"
ARCHIVE = f"https://codeload.github.com/thomasfrederikse/sealevelbudget_20c/zip/{COMMIT}"
CHECKSUM = "f02f313bc101ad4894aa72468bd1415138b32a1eeec51fb127a0690780a18ede"
YEARS = np.arange(1900, 2019)

# Names used by the source files, display labels and published line colours.
SERIES = {
    "obs": ("Observed", "#0072b2"),
    "alt": ("Altimetry", "#56b4e9"),
    "budget": ("Sum", "#141414"),
    "steric": ("Thermosteric", "#ff7f0e"),
    "grd": ("Barystatic", "#d62728"),
    "glac": ("Glaciers", "#9467bd"),
    "GrIS": ("Greenland Ice Sheet", "#8c564b"),
    "AIS": ("Antarctic Ice Sheet", "#e377c2"),
    "tws": ("TWS", "#bcbd22"),
    "nat": ("Natural TWS", "#2ca02c"),
    "dam": ("Dam impoundment", "#17becf"),
    "gwd": ("Groundwater depletion", "#7f7f7f"),
}
WATER_TERMS = {"nat", "dam", "gwd"}
PANELS = (
    ("tseries", ("steric", "grd", "budget", "obs", "alt")),
    ("tseries", ("AIS", "nat", "gwd", "dam", "tws", "GrIS", "glac", "grd")),
    ("sliding", ("steric", "grd", "budget", "obs")),
    ("sliding", ("AIS", "tws", "GrIS", "glac", "grd")),
)


def read_coordinates(archive):
    """Decode the line files and the two oppositely ordered halves of each CI polygon."""
    with ZipFile(archive) as source:
        contents = {Path(path).name: source.read(path) for path in source.namelist()
                    if "/Global_tseries_trends/" in path and path.endswith(("_m.txt", "_ci.txt"))}
    digest = hashlib.sha256()
    for name, text in sorted(contents.items()):
        digest.update(name.encode("ascii") + b"\0" + text)
    if len(contents) != 40 or digest.hexdigest() != CHECKSUM:
        raise ValueError("The plotting files do not match the pinned author release.")

    data = {}
    for kind, series in PANELS:
        for key in series:
            cache_key = f"{key}_{kind}"
            if cache_key in data:
                continue
            prefix = cache_key if key == "budget" else f"{key}_glb_{kind}"
            central = np.loadtxt(BytesIO(contents[prefix + "_m.txt"]), delimiter=";")
            polygon = np.loadtxt(BytesIO(contents[prefix + "_ci.txt"]), delimiter=";")
            lower, reverse_upper = np.split(polygon, 2)
            upper = reverse_upper[::-1]
            if not np.array_equal(central[:, 0], YEARS) or not np.array_equal(lower[:, 0], upper[:, 0]):
                raise ValueError(f"Unexpected time axis in {prefix}")
            valid = np.isfinite(central[:, 1])
            if not np.array_equal(YEARS[valid], lower[:, 0]) or np.any(lower[:, 1] > upper[:, 1]):
                raise ValueError(f"Inconsistent uncertainty interval in {prefix}")
            matrix = np.full((len(YEARS), 3), np.nan)
            matrix[:, 1] = central[:, 1]
            matrix[valid, 0] = lower[:, 1]
            matrix[valid, 2] = upper[:, 1]
            data[cache_key] = matrix
    return data


def prepare_cache(data, cache):
    cache.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=cache.parent, suffix=".npz", delete=False) as temp:
        path = Path(temp.name)
    try:
        np.savez_compressed(path, **data)
        os.replace(path, cache)
    finally:
        path.unlink(missing_ok=True)


def render(data, outdir):
    fig, axes = plt.subplots(2, 2, figsize=(183 / 25.4, 89 / 25.4), sharex=True, sharey="row")
    fig.subplots_adjust(left=0.089, right=0.795, bottom=0.115, top=0.982,
                        hspace=0.16, wspace=0.10)
    for index, (ax, (kind, keys)) in enumerate(zip(axes.flat, PANELS)):
        for key in keys:
            low, mean, high = data[f"{key}_{kind}"].T
            ax.fill_between(YEARS, low, high, color=SERIES[key][1],
                            alpha=0.25 if key in WATER_TERMS else 0.30, linewidth=0)
        for key in keys:
            ax.plot(YEARS, data[f"{key}_{kind}"][:, 1], color=SERIES[key][1], lw=0.82,
                    linestyle=(0, (2, 2)) if key in WATER_TERMS else "-")
        ax.set_xlim(1900, 2018)
        ax.set_xticks(np.arange(1900, 2019, 20))
        if kind == "tseries":
            ax.set_ylim(-200, 50)
            ax.set_yticks(np.arange(-200, 41, 40))
        else:
            ax.set_ylim(-1, 4)
            ax.set_yticks(np.arange(-1, 6) * 0.8)
            ax.set_xlabel("Year", fontsize=8)
        ax.tick_params(axis="both", labelsize=7, length=2, width=0.48,
                       top=True, right=True, pad=2)
        for spine in ax.spines.values():
            spine.set_linewidth(0.5)
        ax.text(-0.128 if index % 2 == 0 else -0.050, 1.0, "abcd"[index],
                transform=ax.transAxes, ha="right", va="top", weight="bold", fontsize=9)
    axes[0, 0].set_ylabel("GMSL (mm)", fontsize=8)
    axes[1, 0].set_ylabel("GMSL trend (mm yr⁻¹)", fontsize=8)
    handles = [
        (Patch(facecolor=color, edgecolor="none", alpha=0.30),
         Line2D([], [], color=color, lw=0.82, linestyle=(0, (2, 2)) if key in WATER_TERMS else "-"))
        for key, (_, color) in SERIES.items()
    ]
    fig.legend(handles, [label for label, _ in SERIES.values()], handler_map={tuple: HandlerTuple()},
               loc="center left", bbox_to_anchor=(0.798, 0.56), fontsize=7.1,
               handlelength=1.28, handletextpad=0.36, labelspacing=0.75, frameon=False)
    outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(outdir / "figure1.pdf")
    fig.savefig(outdir / "figure1.png", dpi=600)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--fetch", action="store_true", help="Download the pinned archive and prepare the cache.")
    source.add_argument("--source-archive", type=Path, help="Prepare the cache from a local copy of the pinned ZIP.")
    parser.add_argument("--cache", type=Path, default=HERE / ".cache" / "figure1.npz")
    parser.add_argument("--outdir", type=Path, default=HERE)
    parser.add_argument("--strict-font", action="store_true")
    args = parser.parse_args()
    family = configure_style(strict_font=args.strict_font)
    if args.fetch:
        with urlopen(ARCHIVE, timeout=60) as response:
            data = read_coordinates(BytesIO(response.read()))
        prepare_cache(data, args.cache)
    elif args.source_archive:
        prepare_cache(read_coordinates(args.source_archive), args.cache)
    elif not args.cache.is_file():
        parser.error("Prepare the source data once with --fetch or --source-archive PATH.")
    with np.load(args.cache, allow_pickle=False) as data:
        render(data, args.outdir)
    print(f"Rendered panels a–d from 20 series using {family}.")


if __name__ == "__main__":
    main()
