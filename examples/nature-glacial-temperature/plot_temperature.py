"""Replot the LGM minus late-Holocene SST field in Tierney et al. (2020), Fig. 2a."""

import argparse
import hashlib
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / ".agents" / "skills" / "physical-ocean-plots" / "scripts"))
from ocean_style import configure_style

RAW_SHA256 = "b4d23c3299a69d5f8d2fe6228d46553faada6a87c5041d818f9a7e3059657aa9"
GRID_FILE = HERE / "delta_sst.npz"

# Central meridian 180°E. Standard tabular Robinson projection evaluated by
# linear interpolation between its 5° parallels. Longitude and latitude are in degrees.
ROBINSON_X = [1, .9986, .9954, .99, .9822, .973, .96, .9427, .9216,
              .8962, .8679, .835, .7986, .7597, .7186, .6732, .6213, .5722, .5322]
ROBINSON_Y = [0, .062, .124, .186, .248, .31, .372, .434, .4958, .5571,
              .6176, .6769, .7346, .7903, .8435, .8936, .9394, .9761, 1]
# Anchors matched at half-degree Celsius intervals on the published colour key.
COLOURS = [
    "#313695", "#313695", "#34419a", "#3f61aa", "#436fb1", "#4d7fb9",
    "#6399c7", "#71aacf", "#7db5d5", "#99cbe1", "#a6d5e7", "#b4deec",
    "#cdeaf2", "#dcf2f7", "#e5f1e8", "#f5e6b1", "#fbe29a", "#fed788",
    "#fdc072", "#fdb366", "#fca55d", "#f7814c", "#f57346", "#ef633e",
    "#e14631", "#da362a", "#d02a27", "#b61026", "#ab0526", "#a50026", "#a50026",
]


def extract_grid(raw_file):
    """Use SciPy only when rebuilding the lossless extract from the upstream file."""
    from scipy.io import netcdf_file

    if hashlib.sha256(raw_file.read_bytes()).hexdigest() != RAW_SHA256:
        raise ValueError("Input differs from the published version 1.0 ocean regrid.")
    with netcdf_file(raw_file, mmap=False) as source:
        variable = source.variables["deltaSST"]
        if variable.dimensions != ("lat", "lon") or variable.units != b"degree C":
            raise ValueError("Unexpected deltaSST coordinates or units.")
        delta = variable[:].astype(np.float64)
        delta[delta == variable._FillValue] = np.nan
        lat = source.variables["lat"][:].copy()
        lon = source.variables["lon"][:].copy()
    np.savez_compressed(GRID_FILE, lat=lat, lon=lon, delta_sst=delta)


def load_grid():
    with np.load(GRID_FILE, allow_pickle=False) as data:
        lon, lat, delta = data["lon"], data["lat"], data["delta_sst"]
    np.testing.assert_array_equal(lon, np.arange(0.5, 360, 1))
    np.testing.assert_array_equal(lat, np.arange(-89.5, 90, 1))
    if delta.shape != (180, 360) or np.isfinite(delta).sum() != 37112:
        raise ValueError("Unexpected ocean grid shape or valid-cell count.")
    # Spatially separate reference cells detect a sign reversal or swapped longitude origins.
    np.testing.assert_allclose(
        [delta[90, 180], delta[120, 300], delta[39, 180]],
        [-3.4310315292, -2.4396132303, -6.1243436615], rtol=0, atol=1e-8,
    )
    return lon, lat, delta


def project(lon, lat):
    parallels = np.arange(0, 91, 5)
    x = 0.8487 * np.deg2rad(lon - 180) * np.interp(np.abs(lat), parallels, ROBINSON_X)
    y = 1.3523 * np.sign(lat) * np.interp(np.abs(lat), parallels, ROBINSON_Y)
    return x, y


def draw(outdir, strict_font):
    family = configure_style(strict_font=strict_font)
    lon, lat, delta = load_grid()
    # Source variables are cell centres. Extending to half-cell edges includes
    # each ocean cell once, with the original 0°/360° seam on the map boundary.
    lon_edges = np.r_[lon - 0.5, lon[-1] + 0.5]
    lat_edges = np.r_[lat - 0.5, lat[-1] + 0.5]
    x, y = project(*np.meshgrid(lon_edges, lat_edges))
    cmap = LinearSegmentedColormap.from_list("glacial_sst", COLOURS)
    cmap.set_bad("#17191b")
    levels = np.arange(-7.5, 7.51, 0.5)
    norm = BoundaryNorm(levels, cmap.N, clip=True)

    fig = plt.figure(figsize=(140 / 25.4, 98 / 25.4), facecolor="white")
    ax = fig.add_axes([0.035, 0.226, 0.93, 0.67])
    field = ax.pcolormesh(x, y, np.ma.masked_invalid(delta), cmap=cmap, norm=norm,
                          shading="flat", rasterized=True, edgecolors="none")
    rim_x = np.r_[x[0, :], x[1:, -1], x[-1, -2::-1], x[-2::-1, 0]]
    rim_y = np.r_[y[0, :], y[1:, -1], y[-1, -2::-1], y[-2::-1, 0]]
    ax.plot(rim_x, rim_y, color="#17191b", lw=0.55)
    ax.set(xlim=(x.min(), x.max()), ylim=(y.min(), y.max()), aspect="equal")
    ax.axis("off")
    fig.text(0.035, 0.937, "a", fontsize=12, fontweight="bold")
    fig.text(0.088, 0.937, "Sea surface temperature change", fontsize=12,
             fontweight="bold")
    bar_ax = fig.add_axes([0.22, 0.134, 0.56, 0.034])
    bar = fig.colorbar(field, cax=bar_ax, orientation="horizontal",
                       ticks=[-6, -3, 0, 3, 6])
    bar.ax.minorticks_off()
    bar.set_label("LGM − late Holocene (°C)", labelpad=1)
    outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(outdir / "figure2a.pdf", dpi=600)
    fig.savefig(outdir / "figure2a.png", dpi=600)
    plt.close(fig)
    print(f"Verified 37,112 ocean cells. Exported Figure 2a using {family}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=HERE)
    parser.add_argument("--strict-font", action="store_true")
    parser.add_argument("--extract-from", type=Path, metavar="ORIGINAL_NETCDF",
                        help="Rebuild the bundled field from the pinned upstream file.")
    args = parser.parse_args()
    if args.extract_from:
        extract_grid(args.extract_from)
    draw(args.outdir, args.strict_font)
