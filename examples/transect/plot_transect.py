"""Draw an analytical hydrographic section and its survey geometry."""

import argparse
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / ".agents" / "skills" / "physical-ocean-plots" / "scripts"))
from ocean_style import configure_style


LATITUDE = 32.5
START_LON, END_LON = -154.5, -151.5
KM_PER_DEGREE = np.pi * 6371.0 / 180
KM_PER_LON = KM_PER_DEGREE * np.cos(np.deg2rad(LATITUDE))
SECTION_LENGTH = (END_LON - START_LON) * KM_PER_LON


def bottom_depth(x, y):
    """Positive-down bottom depth (m) on a synthetic Gaussian seamount."""
    return 740 - 435 * np.exp(-((x - 172) / 46) ** 2 - ((y - 5) / 43) ** 2)


def temperature(x, depth):
    """Analytical in situ temperature (degrees Celsius) for the section."""
    thermocline = 127 + 62 * np.tanh((x - 145) / 42)
    surface_amplitude = 13.5 + 1.1 * np.tanh((x - 145) / 55)
    return (
        4 + 3.6 * np.exp(-depth / 475)
        + surface_amplitude / (1 + np.exp((depth - thermocline) / 31))
    )


def draw_locator(ax, station_lon):
    lon = np.linspace(START_LON - 0.25, END_LON + 0.25, 320)
    lat = np.linspace(LATITUDE - 0.52, LATITUDE + 0.52, 160)
    xx, yy = np.meshgrid((lon - START_LON) * KM_PER_LON, (lat - LATITUDE) * KM_PER_DEGREE)
    floor = bottom_depth(xx, yy)
    ax.contourf(lon, lat, floor, levels=[0, 400, 550, 700, 800],
                colors=["#d5e3e7", "#e1eaed", "#eef3f4", "#f8fafb"])
    contours = ax.contour(lon, lat, floor, levels=[400, 550, 700],
                          colors="#56717b", linewidths=0.55)
    # Place depth labels away from the transect, along the same bathymetry
    # evaluated below for the section.
    ax.clabel(contours, fmt=lambda d: f"{d:.0f} m", fontsize=7, inline_spacing=2,
              manual=[(-152.7, 32.77), (-152.67, 32.89), (-153.27, 32.88)])
    ax.plot(station_lon, np.full(station_lon.size, LATITUDE), color="#182d35",
            lw=0.85, marker="o", markersize=3.1, markerfacecolor="white",
            markeredgewidth=0.85)
    for x, label in [(START_LON, "A"), (END_LON, "B")]:
        ax.annotate(label, (x, LATITUDE), xytext=(0, -6), textcoords="offset points",
                    va="top", ha="center", fontweight="bold", fontsize=8)
    ax.set(xlim=(lon[0], lon[-1]), ylim=(lat[0], lat[-1]),
           xticks=[-154.5, -153.5, -152.5, -151.5],
           yticks=[32.0, 32.5, 33.0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{abs(x):.1f}°W"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.1f}°N"))
    ax.set_aspect(1 / np.cos(np.deg2rad(LATITUDE)))
    ax.set_title("(a)  Idealized survey line", loc="left", fontsize=9, pad=5)


def draw_section(ax, station_lon):
    distance = np.linspace(0, SECTION_LENGTH, 480)
    depth = np.linspace(0, 800, 321)
    xx, zz = np.meshgrid(distance, depth)
    floor = bottom_depth(distance, 0)
    seawater = np.ma.masked_where(zz > floor, temperature(xx, zz))
    field = ax.pcolormesh(distance, depth, seawater, shading="auto", cmap="viridis",
                          vmin=4, vmax=24, rasterized=True)
    contour = ax.contour(distance, depth, seawater, levels=[12], colors="white",
                         linewidths=0.9)
    ax.clabel(contour, fmt={12: "12 °C"}, fontsize=8, manual=[(68, 80)],
              inline_spacing=3)
    ax.fill_between(distance, floor, 800, facecolor="#c4c1b9", zorder=3)
    ax.plot(distance, floor, lw=0.75, color="#625f58", zorder=4)
    station_x = (station_lon - START_LON) * KM_PER_LON
    ax.plot(station_x, np.zeros_like(station_x), linestyle="none", marker="v",
            markersize=3.6, clip_on=False, markeredgewidth=0.45, markeredgecolor="white",
            markerfacecolor="#182d35", zorder=5)
    ax.set(xlim=(0, SECTION_LENGTH), ylim=(800, 0), xticks=[0, 50, 100, 150, 200, 250],
           yticks=np.arange(0, 801, 200), xlabel="Distance from A (km)", ylabel="Depth (m)")
    ax.set_title("(b)  Temperature along A–B", loc="left", fontsize=9, pad=7)
    return field


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--strict-font", action="store_true",
                        help="Require Times New Roman to be installed.")
    args = parser.parse_args()
    family = configure_style(strict_font=args.strict_font)
    station_lon = np.linspace(START_LON, END_LON, 13)

    fig = plt.figure(figsize=(140 / 25.4, 142 / 25.4), facecolor="white")
    locator = fig.add_axes([0.15, 0.628, 0.805, 0.29])
    section = fig.add_axes([0.15, 0.245, 0.805, 0.277])
    colorbar_axis = fig.add_axes([0.269, 0.091, 0.568, 0.018])
    draw_locator(locator, station_lon)
    field = draw_section(section, station_lon)
    colorbar = fig.colorbar(field, cax=colorbar_axis, orientation="horizontal",
                            ticks=[4, 8, 12, 16, 20, 24])
    colorbar.set_label("In situ temperature (°C)", labelpad=2)
    for ax in [locator, section, colorbar_axis]:
        ax.tick_params(labelsize=8)
    args.outdir.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(args.outdir / f"transect.{ext}", dpi=450, facecolor="white")
    plt.close(fig)
    print(f"Exported transect.png and transect.pdf with {family}")


if __name__ == "__main__":
    main()
