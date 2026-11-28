"""Plot an idealized eddy pair and the surface geostrophic current it drives."""

import argparse
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents" / "skills" / "physical-ocean-plots" / "scripts"))
from ocean_style import configure_style


LATITUDE, LONGITUDE = 34.0, -150.0
RADIUS = 42_000.0
GRAVITY = 9.81
CORIOLIS = 2 * 7.292115e-5 * np.sin(np.deg2rad(LATITUDE))
METERS_PER_DEGREE = np.deg2rad(1) * 6_371_000
METERS_PER_LON_DEGREE = METERS_PER_DEGREE * np.cos(np.deg2rad(LATITUDE))
CENTERS = [(-70_000.0, 14_000.0, 0.20), (70_000.0, -14_000.0, -0.20)]


def eddy_pair(x, y):
    """Return height (m), eastward and northward velocity (m/s) on the local grid."""
    height, dh_dx, dh_dy = np.zeros((3, *np.broadcast_shapes(np.shape(x), np.shape(y))))
    for xc, yc, amplitude in CENTERS:
        dx, dy = x - xc, y - yc
        anomaly = amplitude * np.exp(-(dx**2 + dy**2) / (2 * RADIUS**2))
        height += anomaly
        dh_dx -= dx * anomaly / RADIUS**2
        dh_dy -= dy * anomaly / RADIUS**2
    return height, -GRAVITY / CORIOLIS * dh_dy, GRAVITY / CORIOLIS * dh_dx


def make_figure():
    x = np.linspace(-198_000, 198_000, 397)
    y = np.linspace(-110_000, 110_000, 221)
    xx, yy = np.meshgrid(x, y)
    height, eastward, northward = eddy_pair(xx, yy)
    colors = LinearSegmentedColormap.from_list(
        "height", ["#36799b", "#98c7d8", "#f3f3ed", "#efc99d", "#c6783c"]
    )
    fig = plt.figure(figsize=(140 / 25.4, 96 / 25.4))
    ax = fig.add_axes([0.095, 0.226, 0.865, 0.655], aspect="equal")
    mesh = ax.pcolormesh(x, y, 100 * height, cmap=colors, vmin=-20, vmax=20,
                         shading="auto", rasterized=True)
    ax.contour(x, y, 100 * height, levels=[-15, -10, -5, 5, 10, 15], colors="#465254",
               linewidths=0.4, linestyles="solid", alpha=0.63)
    sample = (slice(10, None, 20), slice(8, None, 20))
    u, v = eastward[sample], northward[sample]
    show = np.hypot(u, v) >= 0.05
    arrows = ax.quiver(xx[sample][show], yy[sample][show], u[show], v[show],
                       angles="uv", scale_units="inches", scale=1.68, units="inches",
                       width=0.010, headwidth=3.25, headlength=4.1, headaxislength=3.8,
                       color="#13282e", pivot="middle")
    ax.set(xlim=(x[0], x[-1]), ylim=(y[0], y[-1]))
    lon_ticks = np.arange(-152, -147.5, 1.0)
    lat_ticks = np.arange(33.25, 34.9, 0.5)
    ax.set_xticks((lon_ticks - LONGITUDE) * METERS_PER_LON_DEGREE)
    ax.set_yticks((lat_ticks - LATITUDE) * METERS_PER_DEGREE)
    ax.xaxis.set_major_formatter(FuncFormatter(
        lambda val, _: f"{abs(LONGITUDE + val / METERS_PER_LON_DEGREE):.0f}°W"))
    ax.yaxis.set_major_formatter(FuncFormatter(
        lambda val, _: f"{LATITUDE + val / METERS_PER_DEGREE:.2f}°N"))
    ax.tick_params(length=3, pad=3)
    ax.set_title("Geostrophic flow in an idealized eddy pair", loc="left", fontsize=11, pad=8)

    cax = fig.add_axes([0.18, 0.112, 0.405, 0.030])
    cbar = fig.colorbar(mesh, cax=cax, orientation="horizontal", ticks=[-20, -10, 0, 10, 20])
    cbar.set_label("Sea surface height anomaly (cm)", labelpad=2)
    cbar.ax.tick_params(length=2.5, pad=2)
    ax.quiverkey(arrows, 0.70, 0.127, 0.25, "0.25 m s⁻¹", labelpos="E",
                 labelsep=0.04, coordinates="figure", fontproperties={"size": 9})
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--strict-font", action="store_true", help="Require Times New Roman.")
    args = parser.parse_args()
    family = configure_style(strict_font=args.strict_font)
    fig = make_figure()
    args.outdir.mkdir(exist_ok=True, parents=True)
    for ext in ("png", "pdf"):
        fig.savefig(args.outdir / f"currents.{ext}", dpi=320, facecolor="white")
    plt.close(fig)
    print(f"Exported currents.png and currents.pdf using {family}.")


if __name__ == "__main__":
    main()
