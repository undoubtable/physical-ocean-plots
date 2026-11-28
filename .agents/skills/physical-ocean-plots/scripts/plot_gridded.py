"""Plot a selected CF-NetCDF scalar field on a rectilinear map or vertical section."""

import argparse
import json
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, TwoSlopeNorm
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np

from inspect_ocean import ANGLE_UNITS, identify
from ocean_style import configure_style


CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
LENGTH = {"m", "meter", "meters", "metre", "metres", "km", "cm", "mm"}
PRESSURE = {"dbar", "decibar", "decibars", "bar", "pa", "kpa", "hpa"}


def coordinate_kind(coord):
    name = str(coord.name).lower()
    standard = str(coord.attrs.get("standard_name", "")).lower()
    unit = str(coord.attrs.get("units", "")).strip().lower().replace(" ", "_")
    positive = str(coord.attrs.get("positive", "")).lower()
    role, _, _ = identify(name, coord.attrs)
    if role in {"longitude", "latitude"}:
        if unit in {"degree", "degrees"} or ANGLE_UNITS.get(unit.replace("_", "")) == role:
            return role
    if unit in PRESSURE and (standard in {"sea_water_pressure", "sea_water_pressure_due_to_sea_water"}
                             or (not standard and name in {"p", "pres", "pressure", "sea_pressure"})):
        return "pressure"
    if unit in LENGTH and (standard in {"depth", "height", "altitude"}
                           or (not standard and (name in {"depth", "height", "altitude"}
                                                 or positive in {"up", "down"}))):
        return "vertical"
    return None


def choose_axes(dataset, field, x_name, y_name):
    axes = dict(field.coords)
    for name in (x_name, y_name):
        if name:
            if name not in dataset or not set(dataset[name].dims).issubset(field.dims):
                raise ValueError(f"Coordinate {name!r} does not belong to this slice.")
            axes.setdefault(name, dataset[name])
    candidates = []
    for x in axes.values():
        x_kind = coordinate_kind(x)
        if x.ndim != 1 or x_kind not in {"longitude", "latitude"} or (x_name and x.name != x_name):
            continue
        for y in axes.values():
            y_kind = coordinate_kind(y)
            if y.ndim != 1 or x.dims == y.dims or (y_name and y.name != y_name):
                continue
            if x_kind == "longitude" and y_kind == "latitude":
                candidates.append((x, y, "map"))
            elif y_kind in {"pressure", "vertical"}:
                candidates.append((x, y, "section"))
    if len(candidates) != 1:
        raise ValueError("Expected one pair of independent 1-D longitude/latitude or geographic/"
                         "vertical axes. Confirm angular and vertical units, use --x-coord and "
                         "--y-coord for ambiguity, or use a grid-specific renderer for "
                         "curvilinear, rotated, sigma-coordinate or unstructured grids.")
    return candidates[0]


def parse_selection(arguments, field):
    indices = {}
    for item in arguments:
        dim, separator, number = item.partition("=")
        if not separator or dim not in field.dims or dim in indices:
            raise ValueError(f"Invalid or duplicate --isel {item!r}. Dimensions: {dict(field.sizes)}")
        index = int(number)
        if not 0 <= index < field.sizes[dim]:
            raise ValueError(f"{dim} index must be in 0..{field.sizes[dim] - 1}.")
        indices[dim] = index
    for dim, length in field.sizes.items():
        if length == 1:
            indices.setdefault(dim, 0)
    remaining = [dim for dim in field.dims if dim not in indices]
    if len(remaining) != 2:
        raise ValueError(f"Select exactly two varying dimensions for plotting. Remaining: "
                         f"{remaining}. Supply --isel DIM=INDEX for each other dimension.")
    return indices


def apply_qc(dataset, field, indices, rules):
    for rule in rules:
        name, sep, allowed = rule.partition("=")
        if not sep or not allowed or name not in dataset:
            raise ValueError(f"Expected --qc FLAG=CODE[,CODE...], got {rule!r}.")
        flag = dataset[name]
        flag = flag.isel({k: v for k, v in indices.items() if k in flag.dims})
        if not set(flag.dims).issubset(field.dims):
            raise ValueError(f"{name} is not defined on the selected field's grid.")
        codes = np.asarray(allowed.split(","), dtype=flag.dtype)
        field = field.where(flag.isin(codes))
    return field


def axis_grid(dataset, coord):
    """Represent contiguous cell edges, leaving unsupported intervals empty."""
    kind = coordinate_kind(coord)
    centres = np.asarray(coord.values, dtype=float)
    if not np.isfinite(centres).all():
        raise ValueError(f"{coord.name} contains missing coordinates.")
    if kind == "longitude":
        centres = np.rad2deg(np.unwrap(np.deg2rad(centres)))
        if np.ptp(centres) >= 360 - 1e-8:
            raise ValueError("Longitude contains a repeated cyclic endpoint or multiple wraps.")
    if kind == "latitude" and np.any(np.abs(centres) > 90):
        raise ValueError("Latitude outside [-90, 90] degrees.")
    order = np.arange(len(centres))
    if centres[0] > centres[-1]:
        order = order[::-1]
    centres = centres[order]
    steps = np.diff(centres)
    if np.any(steps <= 0):
        raise ValueError(f"{coord.name} must be strictly monotonic after longitude unwrapping.")

    bounds_name = coord.attrs.get("bounds")
    if bounds_name:
        if bounds_name not in dataset:
            raise ValueError(f"Missing declared bounds {bounds_name!r}.")
        bound_var = dataset[bounds_name]
        other = [dim for dim in bound_var.dims if dim != coord.dims[0]]
        if len(other) != 1 or coord.dims[0] not in bound_var.dims or bound_var.sizes[other[0]] != 2:
            raise ValueError(f"Expected two bounds per cell in {bounds_name}.")
        bounds = np.asarray(bound_var.transpose(coord.dims[0], other[0]).values, dtype=float)[order]
        if kind == "longitude":
            bounds = centres[:, None] + (bounds - centres[:, None] + 180) % 360 - 180
        left, right = np.sort(bounds, axis=1).T
        if (not np.isfinite(bounds).all() or np.any(left >= right)
                or np.any(centres < left - 1e-8) or np.any(centres > right + 1e-8)):
            raise ValueError(f"Invalid bounds for {coord.name}.")
        gaps = ~np.isclose(right[:-1], left[1:], atol=1e-7, rtol=1e-8)
        if np.any(gaps & (right[:-1] > left[1:])):
            raise ValueError(f"Overlapping {coord.name} cells.")
        method = "CF bounds"
    else:
        spacing = np.median(steps)
        # Without explicit bounds, avoid extending adjacent cells across large
        # internal geographic gaps. Nonuniform vertical levels keep their spacing.
        gaps = steps > 3 * spacing if kind in {"longitude", "latitude"} else np.zeros_like(steps, bool)
        widths = np.where(gaps, spacing, steps)
        left = centres - np.r_[widths[0], widths] / 2
        right = centres + np.r_[widths, widths[-1]] / 2
        method = "midpoints; geographic gaps >3 median spacings left empty"
    if kind == "latitude":
        left, right = np.clip(left, -90, 90), np.clip(right, -90, 90)
    if kind == "longitude" and right[-1] - left[0] > 360.000001:
        raise ValueError("Longitude cell edges extend past a full cycle; supply verified cell bounds.")
    blocks = []
    for indices in np.split(np.arange(len(centres)), np.flatnonzero(gaps) + 1):
        edges = np.r_[left[indices], right[indices[-1]]]
        blocks.append((slice(indices[0], indices[-1] + 1), edges))
    return order, blocks, method


def english_label(field, override):
    unit = str(field.attrs.get("units", "")).strip()
    standard = field.attrs.get("standard_name", "")
    name = str(standard or field.attrs.get("long_name") or field.name).replace("_", " ")
    if not override and not unit:
        raise ValueError("Field units are missing. Supply --label with a verified quantity and unit.")
    unit = {"degrees_Celsius": "°C", "degree_Celsius": "°C", "degC": "°C"}.get(unit, unit)
    label = override or f"{name[:1].upper()}{name[1:]} ({unit})"
    if CJK.search(label):
        raise ValueError("Supply an English --label for this field.")
    return label


def valid_values(field):
    if field.dtype.kind not in "iuf":
        raise ValueError("Expected a real-valued numeric scalar field.")
    values = np.array(field.values, dtype=float, copy=True)
    attrs = field.attrs
    if "valid_range" in attrs:
        low, high = np.asarray(attrs["valid_range"], dtype=float)
    else:
        low, high = float(attrs.get("valid_min", -np.inf)), float(attrs.get("valid_max", np.inf))
    if low > high:
        raise ValueError("Invalid valid_min/valid_max or valid_range metadata.")
    # CF validity attributes are in packed units; xarray decoded the values.
    scale = float(field.encoding.get("scale_factor", 1))
    offset = float(field.encoding.get("add_offset", 0))
    low, high = sorted([low * scale + offset, high * scale + offset])
    values[(values < low) | (values > high) | ~np.isfinite(values)] = np.nan
    if not np.isfinite(values).any():
        raise ValueError("No valid data remain in the selected field.")
    return values


def colour_scale(field, data_range, mode, limits):
    if mode == "auto":
        standard = str(field.attrs.get("standard_name", "")).lower()
        description = f"{standard or field.name} {field.attrs.get('long_name', '')}".lower().replace("_", " ")
        signed = bool(re.search(r"\b(anomal(y|ies)|departure|difference)\b", description))
        signed |= standard.startswith(("eastward_", "northward_", "upward_", "downward_")) and "velocity" in standard
        mode = "diverging" if signed else "sequential"
    lo, hi = limits if limits is not None else data_range
    if limits is not None and (not np.isfinite([lo, hi]).all() or lo >= hi):
        raise ValueError("--limits must contain two increasing finite numbers.")
    if limits is None and mode == "diverging":
        amplitude = max(abs(lo), abs(hi), np.finfo(float).eps)
        lo, hi = -amplitude, amplitude
    elif limits is None and lo == hi:
        step = max(abs(lo) * 1e-6, 1e-6)
        lo, hi = lo - step, hi + step
    if mode == "diverging" and not lo < 0 < hi:
        raise ValueError("Diverging limits must bracket zero.")
    norm = TwoSlopeNorm(vmin=lo, vcenter=0, vmax=hi) if mode == "diverging" else Normalize(lo, hi)
    return mode, norm


def degree_label(value, axis):
    if axis == "longitude":
        value = (value + 180) % 360 - 180
        if np.isclose(abs(value), 180):
            return "180°"
    if abs(value) < 1e-9:
        return "0°"
    direction = ("E" if value > 0 else "W") if axis == "longitude" else ("N" if value > 0 else "S")
    return f"{abs(value):g}°{direction}"


def render(dataset, args):
    if args.var not in dataset.data_vars:
        raise ValueError(f"Unknown field {args.var!r}. Available: {list(dataset.data_vars)}")
    original = dataset[args.var]
    if any(key in original.attrs for key in ("flag_values", "flag_masks", "flag_meanings")):
        raise ValueError("A flag variable requires categorical labels and a discrete key.")
    indices = parse_selection(args.isel, original)
    field = original.isel(indices)
    x, y, layout = choose_axes(dataset, field, args.x_coord, args.y_coord)
    x_order, x_blocks, x_edges = axis_grid(dataset, x)
    y_order, y_blocks, y_edges = axis_grid(dataset, y)
    # Apply validity metadata before masking with ancillary flags so decoded
    # packing information remains available.
    field = field.copy(data=valid_values(field))
    field = apply_qc(dataset, field, indices, args.qc)
    values = field.transpose(y.dims[0], x.dims[0]).values[np.ix_(y_order, x_order)]
    finite = np.isfinite(values)
    if not finite.any():
        raise ValueError("No data remain after applying the supplied QC rules.")
    data_range = [float(np.nanmin(values)), float(np.nanmax(values))]
    mode, norm = colour_scale(original, data_range, args.scale, args.limits)
    label = english_label(original, args.label)
    if CJK.search(args.title or ""):
        raise ValueError("Supply an English --title.")
    family = configure_style(strict_font=args.strict_font)
    fig, ax = plt.subplots(figsize=(args.width_mm / 25.4, args.width_mm * 0.74 / 25.4),
                           layout="constrained")
    cmap = "RdBu_r" if mode == "diverging" else "viridis"
    for xs, xe in x_blocks:
        for ys, ye in y_blocks:
            mesh = ax.pcolormesh(xe, ye, np.ma.masked_invalid(values[ys, xs]),
                                 cmap=cmap, norm=norm, shading="flat", rasterized=True)
    x_role, y_role = coordinate_kind(x), coordinate_kind(y)
    ax.set_xlabel(x_role.capitalize())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda val, _: degree_label(val, x_role)))
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
    if layout == "map":
        mid_lat = (y_blocks[0][1][0] + y_blocks[-1][1][-1]) / 2
        ax.set_aspect(1 / np.cos(np.deg2rad(mid_lat)))
        ax.set_ylabel("Latitude")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda val, _: degree_label(val, "latitude")))
    else:
        positive = y.attrs.get("positive", "").lower()
        std = str(y.attrs.get("standard_name") or y.name).lower()
        if not positive:
            positive = "up" if std in {"height", "altitude"} else "down"
        if positive not in {"up", "down"}:
            raise ValueError(f"Unknown vertical direction on {y.name}.")
        vertical_label = ("Sea pressure" if y_role == "pressure" else
                          {"depth": "Depth", "altitude": "Altitude", "height": "Height"}.get(std, "Vertical coordinate"))
        ax.set_ylabel(f"{vertical_label} ({y.attrs['units']}, positive {positive})")
        if positive == "down":
            ax.invert_yaxis()
    if args.title:
        ax.set_title(args.title, loc="left")
    below, above = data_range[0] < norm.vmin, data_range[1] > norm.vmax
    extend = "both" if below and above else "min" if below else "max" if above else "neither"
    bar = fig.colorbar(mesh, ax=ax, orientation="horizontal", shrink=0.88, pad=0.1, extend=extend)
    bar.set_label(label)
    if args.limits is None and data_range[0] == data_range[1]:
        bar.set_ticks([data_range[0]])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    for fmt in ("pdf", "png"):
        fig.savefig(f"{args.out}.{fmt}", dpi=300)
    plt.close(fig)
    scalar_coords = {k: {"value": str(c.values), "units": c.attrs.get("units"),
                         "calendar": c.attrs.get("calendar")} for k, c in field.coords.items() if c.ndim == 0}
    return {"layout": layout, "variable": args.var, "label": label, "selected_indices": indices,
            "scalar_coordinates": scalar_coords, "axes": [str(x.name), str(y.name)],
            "cell_edges": [x_edges, y_edges], "qc_rules": args.qc,
            "valid_cells": int(finite.sum()), "missing_cells": int((~finite).sum()),
            "data_range": data_range, "scale": mode, "limits": [norm.vmin, norm.vmax],
            "font_family": family, "outputs": [f"{args.out}.pdf", f"{args.out}.png"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--var", required=True, help="Data variable name")
    parser.add_argument("--isel", action="append", default=[], metavar="DIM=INDEX",
                        help="Select a zero-based index; repeat for each extra dimension")
    parser.add_argument("--x-coord", help="Explicit CF geographic coordinate for the horizontal axis")
    parser.add_argument("--y-coord", help="Explicit CF latitude or vertical coordinate")
    parser.add_argument("--qc", action="append", default=[], metavar="FLAG=CODE[,CODE...]",
                        help="Keep these exact flag values from an aligned QC variable")
    parser.add_argument("--scale", choices=["auto", "sequential", "diverging"], default="auto")
    parser.add_argument("--limits", nargs=2, type=float, metavar=("MIN", "MAX"))
    parser.add_argument("--label", help="English colorbar label including verified units")
    parser.add_argument("--title", help="Optional English panel title")
    parser.add_argument("--width-mm", type=float, default=140)
    parser.add_argument("--strict-font", action="store_true")
    parser.add_argument("--out", required=True, type=Path, help="Output path stem")
    args = parser.parse_args()
    if not np.isfinite(args.width_mm) or args.width_mm <= 0:
        parser.error("--width-mm must be finite and positive.")
    try:
        import xarray as xr
        with xr.open_dataset(args.file, decode_times=False, mask_and_scale=True) as dataset:
            report = render(dataset, args)
    except ImportError as exc:
        parser.exit(2, f"NetCDF rendering requires xarray and a backend for this file: {exc}\n")
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
