"""Attach a static rectilinear geographic grid value to each CSV track position."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import xarray as xr


RADIUS_KM = 6371.0088
OUTPUT_COLUMNS = [
    "match_status", "grid_distance_km", "grid_latitude", "grid_longitude", "grid_value",
]
UNITS = {
    "latitude": {"degrees_north", "degree_north", "degreen", "degreesn", "degree_n", "degrees_n"},
    "longitude": {"degrees_east", "degree_east", "degreee", "degreese", "degree_e", "degrees_e"},
}


def coordinate(field, role, name):
    def recognized(coord):
        units = str(coord.attrs.get("units", "")).strip().lower()
        standard = coord.attrs.get("standard_name")
        return coord.ndim == 1 and units in UNITS[role] and standard in (None, role)

    if name:
        if name not in field.coords or not recognized(field[name]):
            raise ValueError(f"{name!r} must be a 1-D geographic {role} coordinate on the field with CF degree units.")
        return field[name]
    candidates = [c for c in field.coords.values() if recognized(c)]
    if len(candidates) != 1:
        raise ValueError(f"Expected one 1-D geographic {role} coordinate with CF degree units; found {len(candidates)}.")
    return candidates[0]


def validated_axis(coord, role):
    values = np.asarray(coord.values, dtype=float)
    if values.size < 2 or not np.isfinite(values).all():
        raise ValueError(f"The {role} axis needs at least two finite cell centres.")
    if role == "latitude":
        if np.any(np.abs(values) > 90):
            raise ValueError("Grid latitude lies outside [-90, 90].")
        ordered = values
    else:
        if np.any((values < -180) | (values > 360)):
            raise ValueError("Use geographic longitudes in [-180, 180] or [0, 360].")
        ordered = np.rad2deg(np.unwrap(np.deg2rad(values)))
        if np.ptp(ordered) >= 360 - 1e-8:
            raise ValueError("The longitude axis repeats a meridian or spans more than one revolution.")
    steps = np.diff(ordered)
    if not (np.all(steps > 0) or np.all(steps < 0)):
        raise ValueError(f"The {role} centres must be strictly monotonic after longitude unwrapping.")
    return values, ordered


def open_field(ds, args):
    field = ds[args.var]
    if field.ndim != 2 or field.dtype.kind not in "iuf":
        raise ValueError("Supply a numeric 2-D field. Select any time, depth, or member before matching.")
    lat = coordinate(field, "latitude", args.grid_lat)
    lon = coordinate(field, "longitude", args.grid_lon)
    if lat.dims == lon.dims or {lat.dims[0], lon.dims[0]} != set(field.dims):
        raise ValueError("The two 1-D geographic coordinates must index different field dimensions.")
    lat_values, _ = validated_axis(lat, "latitude")
    lon_values, unwrapped = validated_axis(lon, "longitude")
    cell_dims = (lat.dims[0], lon.dims[0])
    mask = None
    if args.wet_mask:
        mask = ds[args.wet_mask]
        if set(mask.dims) != set(cell_dims) or mask.ndim != 2 or mask.dtype.kind not in "biuf":
            raise ValueError("The wet mask must be numeric and occupy the same two dimensions as the field.")
        for ref in (lat, lon):
            if ref.name in mask.coords and not np.array_equal(mask[ref.name].values, ref.values):
                raise ValueError("The wet mask coordinates differ from the field.")
    return field, mask, lat_values, lon_values, unwrapped, cell_dims


def match_positions(source_csv, dest_csv, ds, args):
    field, mask, latitudes, longitudes, unwrapped, cell_dims = open_field(ds, args)
    phi = np.deg2rad(latitudes)
    step = np.abs(np.diff(unwrapped))
    cyclic = np.allclose(step, step[0]) and np.isclose(np.ptp(unwrapped) + step[0], 360)
    left_edge = unwrapped.min()
    lon_span = np.ptp(unwrapped)
    lat_min, lat_max = latitudes.min(), latitudes.max()
    counts = Counter()
    with source_csv.open(encoding="utf-8-sig", newline="") as inp, dest_csv.open(
        "w", encoding="utf-8", newline=""
    ) as out:
        reader = csv.DictReader(inp)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or "" in header:
            raise ValueError("The observation table needs distinct, nonempty column names.")
        if args.track_lat == args.track_lon or not {args.track_lat, args.track_lon} <= set(header):
            raise ValueError("Provide two different existing CSV latitude and longitude columns.")
        if set(OUTPUT_COLUMNS) & set(header):
            raise ValueError("An input column already uses a match output name.")
        writer = csv.DictWriter(out, fieldnames=header + OUTPUT_COLUMNS)
        writer.writeheader()
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Malformed CSV row ending on line {reader.line_num}.")
            try:
                lat = float(row[args.track_lat])
                lon = float(row[args.track_lon])
            except ValueError:
                lat, lon = np.nan, np.nan
            status = "invalid_position"
            if -90 <= lat <= 90 and -180 <= lon <= 360:
                # For any latitude, the smallest angular longitude difference
                # minimizes great-circle distance. Evaluate every grid latitude
                # at that meridian (rounding axes separately can be wrong).
                dlons = (longitudes - lon + 180) % 360 - 180
                j = int(np.argmin(np.abs(dlons)))
                obs_phi = np.deg2rad(lat)
                h = np.sin((phi - obs_phi) / 2) ** 2 + np.cos(phi) * np.cos(obs_phi) * np.sin(
                    np.deg2rad(dlons[j]) / 2
                ) ** 2
                i = int(np.argmin(h))
                indices = {cell_dims[0]: i, cell_dims[1]: j}
                dist = 2 * RADIUS_KM * np.arcsin(np.sqrt(np.clip(h[i], 0, 1)))
                row.update(grid_distance_km=format(dist, ".9g"),
                           grid_latitude=latitudes[i], grid_longitude=longitudes[j])
                # Conservative regional support is bounded by the outermost
                # cell centres. A regular global grid also covers its seam.
                along = (lon - left_edge) % 360
                in_lon = cyclic or along <= lon_span + 1e-8 or along >= 360 - 1e-8
                if not (lat_min <= lat <= lat_max and in_lon):
                    status = "outside_grid_domain"
                elif dist > args.max_km:
                    status = "beyond_radius"
                elif mask is not None and mask.isel(indices).item() != args.wet_value:
                    status = "masked_cell"
                else:
                    value = field.isel(indices).item()
                    status = "missing_grid_value"
                    if np.isfinite(value):
                        status = "matched"
                        row["grid_value"] = value
            row["match_status"] = status
            counts[status] += 1
            writer.writerow(row)
    return {
        "track": str(source_csv), "grid": str(args.grid), "variable": args.var,
        "units": field.attrs.get("units"), "standard_name": field.attrs.get("standard_name"),
        "cell_methods": field.attrs.get("cell_methods"),
        "scalar_coordinates": {
            name: {"value": str(coord.values), "units": coord.attrs.get("units"),
                   "calendar": coord.attrs.get("calendar"), "standard_name": coord.attrs.get("standard_name")}
            for name, coord in field.coords.items() if coord.ndim == 0
        },
        "track_coordinates": {"latitude": args.track_lat, "longitude": args.track_lon, "units": "degrees north/east"},
        "grid_coordinates": {"latitude": coordinate(field, "latitude", args.grid_lat).name,
                             "longitude": coordinate(field, "longitude", args.grid_lon).name},
        "max_distance_km": args.max_km, "wet_mask": args.wet_mask, "wet_value": args.wet_value,
        "context": args.context, "matching": "Spatial nearest cell centre on a sphere; no time/depth alignment.",
        "coverage": "Outer cell centres bound the regional domain. Regular global longitude grids include the seam.",
        "validity": "CF fill and missing values decoded; use QC-screened inputs and an explicit wet mask where required.",
        "rows": sum(counts.values()), "status_counts": dict(counts),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("track", type=Path, help="UTF-8 CSV, positions in degrees north and east.")
    parser.add_argument("grid", type=Path, help="NetCDF with a static or explicitly preselected 2-D field.")
    parser.add_argument("--track-lat", required=True)
    parser.add_argument("--track-lon", required=True)
    parser.add_argument("--var", required=True)
    parser.add_argument("--max-km", required=True, type=float)
    parser.add_argument("--context", required=True, help="Describe the grid period, vertical support and intended spatial comparison.")
    parser.add_argument("--grid-lat", help="Override the geographic latitude coordinate name.")
    parser.add_argument("--grid-lon", help="Override the geographic longitude coordinate name.")
    parser.add_argument("--wet-mask", help="Optional 2-D wet/dry mask variable aligned to the field.")
    parser.add_argument("--wet-value", type=float, help="Mask code for a valid cell; specify with --wet-mask.")
    parser.add_argument("--output", required=True, type=Path, help="CSV output path; adjacent JSON records source and match counts.")
    args = parser.parse_args()
    if not (np.isfinite(args.max_km) and args.max_km > 0) or not args.context.strip():
        parser.error("Supply a positive finite --max-km and nonempty --context.")
    if (args.wet_mask is None) != (args.wet_value is None):
        parser.error("Specify --wet-mask and --wet-value together.")
    if args.wet_value is not None and not np.isfinite(args.wet_value):
        parser.error("--wet-value must be finite.")
    metadata = args.output.with_suffix(".json")
    inputs = {path.resolve() for path in (args.track, args.grid)}
    if args.output.suffix.lower() != ".csv" or {args.output.resolve(), metadata.resolve()} & inputs:
        parser.error("Choose a .csv output distinct from the source files.")
    if args.output.is_dir() or metadata.is_dir():
        parser.error("The CSV and its JSON sidecar must be regular file destinations.")
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.output.parent) as temp:
            data_path, meta_path = Path(temp) / "data.csv", Path(temp) / "metadata.json"
            with xr.open_dataset(args.grid, decode_coords="all", decode_times=False) as ds:
                result = match_positions(args.track, data_path, ds, args)
            digest = hashlib.sha256()
            with data_path.open("rb") as file:
                for block in iter(lambda: file.read(1 << 20), b""):
                    digest.update(block)
            result["csv_sha256"] = digest.hexdigest()
            meta_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            data_path.replace(args.output)
            meta_path.replace(metadata)
    except (KeyError, OSError, ValueError, TypeError) as error:
        parser.exit(2, f"Cannot match positions: {error}\n")
    print(f"{result['status_counts'].get('matched', 0)} of {result['rows']} rows matched. Wrote {args.output} and {metadata}.")


if __name__ == "__main__":
    main()
