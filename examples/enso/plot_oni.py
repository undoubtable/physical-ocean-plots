"""Render the ERSSTv6 Oceanic Niño Index example from the bundled NOAA table."""

import argparse
import csv
from datetime import date
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / ".agents" / "skills" / "physical-ocean-plots" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from ocean_style import configure_style

SEASONS = "DJF JFM FMA MAM AMJ MJJ JJA JAS ASO SON OND NDJ".split()


def read_oni():
    """Align each reported season with its central month in the source year."""
    dates, anomalies = [], []
    with (HERE / "oni_ersstv6_2014_2017.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            for month, season in enumerate(SEASONS, start=1):
                dates.append(date(int(row["Year"]), month, 1))
                anomalies.append(float(row[season]))
    return dates, np.array(anomalies)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=HERE)
    parser.add_argument("--strict-font", action="store_true",
                        help="Require Times New Roman before rendering.")
    args = parser.parse_args()
    family = configure_style(strict_font=args.strict_font)

    dates, anomalies = read_oni()
    fig, ax = plt.subplots(figsize=(140 / 25.4, 69 / 25.4), layout="constrained")
    ax.fill_between(dates, 0, anomalies, where=anomalies >= 0, interpolate=True,
                    facecolor="#eec2a8", linewidth=0)
    ax.fill_between(dates, 0, anomalies, where=anomalies <= 0, interpolate=True,
                    facecolor="#a9cbd8", linewidth=0)
    ax.axhline(0, color="#63686a", linewidth=0.7)
    ax.plot(dates, anomalies, color="#283c46", linewidth=1.1, marker="o",
            markersize=2.5, markeredgewidth=0)

    peak = int(np.argmax(anomalies))
    peak_date = dates[peak]
    season_label = SEASONS[peak_date.month - 1]
    ax.annotate(
        f"{season_label} {peak_date.year}   {anomalies[peak]:+.1f} °C",
        xy=(peak_date, anomalies[peak]), xytext=(-37, 6), textcoords="offset points",
        ha="right", va="center", fontsize=8, color="#253945",
        arrowprops={"arrowstyle": "-", "color": "#637480", "lw": 0.6},
    )
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(dates[0], date(dates[-1].year + 1, 1, 1))
    ax.set_ylim(-1.15, 3.12)
    ax.set_yticks([-1, 0, 1, 2, 3])
    ax.set_xlabel("Year (central month of season)")
    ax.set_ylabel("Oceanic Niño Index (°C)")
    ax.spines[["right", "top"]].set_visible(False)
    args.outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.outdir / "oni.pdf")
    fig.savefig(args.outdir / "oni.png", dpi=600)
    plt.close(fig)
    print(f"Rendered {len(dates)} overlapping seasons using {family}.")


if __name__ == "__main__":
    main()
