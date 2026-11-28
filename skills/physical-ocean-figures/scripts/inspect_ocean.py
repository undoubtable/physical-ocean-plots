"""Inspect local oceanographic CSV and CF-NetCDF inputs before plotting."""

import argparse
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import re
import sys
import tempfile

import numpy as np


CF_ROLES = {
    "latitude": "latitude", "longitude": "longitude", "time": "time",
    "depth": "depth", "height": "height", "sea_water_pressure": "absolute_pressure",
    "sea_water_pressure_due_to_sea_water": "sea_pressure",
    "grid_latitude": "grid_latitude", "grid_longitude": "grid_longitude",
    "projection_x_coordinate": "projection_x", "projection_y_coordinate": "projection_y",
    "sea_water_temperature": "in_situ_temperature",
    "sea_water_conservative_temperature": "conservative_temperature",
    "sea_water_potential_temperature": "potential_temperature",
    "sea_surface_temperature": "sea_surface_temperature",
    "sea_surface_temperature_anomaly": "sea_surface_temperature_anomaly",
    "sea_water_practical_salinity": "practical_salinity",
    "sea_water_absolute_salinity": "absolute_salinity", "sea_water_salinity": "salinity",
    "eastward_sea_water_velocity": "eastward_velocity",
    "northward_sea_water_velocity": "northward_velocity",
    "sea_water_x_velocity": "grid_x_velocity", "sea_water_y_velocity": "grid_y_velocity",
    "sea_water_speed": "speed", "sea_surface_height_above_geoid": "sea_surface_height",
    "sea_surface_height_above_mean_sea_level": "sea_surface_height",
}
NAME_ROLES = {
    **{role: role for role in CF_ROLES.values()},
    "lon": "longitude", "lat": "latitude", "date": "time", "datetime": "time",
    "timestamp": "time", "year": "time", "pressure": "pressure",
    "temperature": "temperature", "temp": "temperature", "salt": "salinity",
    "sst": "sea_surface_temperature", "sst_anomaly": "sea_surface_temperature_anomaly",
    "cast": "cast_id", "cast_id": "cast_id", "profile_id": "cast_id",
    "station_id": "station_id", "distance": "distance",
    "sea_surface_height_anomaly": "sea_surface_height_anomaly",
}
UNIT_SUFFIX = {
    "degrees_north": "degrees_north", "degrees_east": "degrees_east",
    "degc": "degC", "dbar": "dbar", "g_kg": "g/kg", "m": "m", "km": "km",
}
ANGLE_UNITS = {
    **{s: "longitude" for s in ("degreeeast", "degreeseast", "degreee", "degreese")},
    **{s: "latitude" for s in ("degreenorth", "degreesnorth", "degreen", "degreesn")},
}
ATTRS = (
    "standard_name", "long_name", "units", "axis", "positive", "calendar", "bounds",
    "coordinates", "grid_mapping", "grid_mapping_name", "formula_terms", "climatology",
    "cell_measures", "ancillary_variables", "flag_values", "flag_masks",
    "flag_meanings", "valid_min", "valid_max", "valid_range", "_FillValue",
    "missing_value", "scale_factor", "add_offset", "cell_methods", "cf_role",
)
MISSING_CSV = {"", "na", "nan", "n/a", "null"}


def identify(name, attrs):
    """Return a descriptive role, stated units, and the evidence for this mapping."""
    raw = str(name).strip()
    units = str(attrs.get("units", "")).strip() or None
    unit_match = re.search(r"\s*[\[(]([^\])]+)[\])]\s*$", raw)
    if unit_match:
        units = units or unit_match.group(1).strip()
        raw = raw[:unit_match.start()].strip()
    key = re.sub(r"[\s-]+", "_", raw.casefold())
    for suffix, inferred_units in UNIT_SUFFIX.items():
        if key.endswith("_" + suffix):
            key = key[:-(len(suffix) + 1)]
            units = units or inferred_units
            break
    standard = str(attrs.get("standard_name", "")).strip().lower()
    unit_role = ANGLE_UNITS.get(re.sub(r"[\s_]+", "", (units or "").lower()))
    if standard:
        role = CF_ROLES.get(standard)
        if unit_role and role and role != unit_role:
            return None, units, f"conflicting CF standard_name ({standard}) and angular units ({units})"
        return role, units, f"CF standard_name={standard}"
    cf_role = attrs.get("cf_role")
    if cf_role in ("profile_id", "timeseries_id", "trajectory_id"):
        role = {"profile_id": "cast_id", "timeseries_id": "station_id",
                "trajectory_id": "trajectory_id"}[cf_role]
        return role, units, f"CF cf_role={cf_role}"
    if "flag_meanings" in attrs or key.endswith("_qc"):
        return "quality_flag", units, "flag metadata or QC field name"
    name_role = NAME_ROLES.get(key) or CF_ROLES.get(key)
    if unit_role:
        if name_role and name_role != unit_role:
            return None, units, f"conflicting field name ({name_role}) and units ({unit_role})"
        return unit_role, units, f"directional angular units {units}"
    if units and re.search(r"\bsince\s+\d", units, flags=re.I):
        return "time", units, "CF elapsed-time units with a reference epoch"
    if name_role:
        return name_role, units, f"recognized field name {name!r}"
    return None, units, "no supported physical definition in the supplied metadata"


def json_safe(value):
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if isinstance(value, (list, tuple, np.ndarray)):
        return json_safe(value.tolist()) if isinstance(value, np.ndarray) else [json_safe(x) for x in value]
    if isinstance(value, np.generic):
        return json_safe(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value


def date_range(values):
    dates = []
    for value in values:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        dates.append(dt.astimezone(timezone.utc) if dt.tzinfo else dt)
    if not dates or len({dt.tzinfo is None for dt in dates}) != 1:
        return None
    return [min(dates).isoformat(), max(dates).isoformat()]


def summarize(values, total, method, role):
    values = np.asarray(values).ravel()
    report = {"total": total, "inspected": int(values.size), "method": method,
              "sampled": values.size < total, "finite": None, "missing": 0,
              "min": None, "max": None}
    if values.dtype.kind in "iufb":
        finite = values[np.isfinite(values)]
        report.update(finite=int(finite.size), missing=int(values.size - finite.size))
        if finite.size:
            report.update(min=finite.min().item(), max=finite.max().item())
        return report
    text = []
    for v in values:
        item = str(json_safe(v)).strip()
        if item.lower() not in MISSING_CSV:
            text.append(item)
    report["missing"] = int(values.size - len(text))
    if not text:
        return report
    try:
        numeric = np.asarray(text, dtype=float)
    except ValueError:
        if role == "time":
            report["time_range"] = date_range(text)
        report["distinct_inspected"] = len(set(text))
        return report
    finite = numeric[np.isfinite(numeric)]
    report.update(finite=int(finite.size), missing=int(values.size - finite.size))
    if finite.size:
        report.update(min=float(finite.min()), max=float(finite.max()))
    return report


def inspect_csv(path, limit):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, delimiter="\t" if path.suffix.lower() == ".tsv" else ",")
        names = [n.strip() for n in next(reader, [])]
        if not names or any(not n for n in names) or len(names) != len(set(names)):
            raise ValueError("CSV requires a nonempty header with distinct, named columns.")
        rows, count = [], 0
        rng = random.Random(0)
        for row in reader:
            if not row:
                continue
            if len(row) != len(names):
                raise ValueError(f"CSV record ending on line {reader.line_num} has the wrong column count.")
            count += 1
            if count <= limit:
                rows.append(row)
            else:
                pos = rng.randrange(count)
                if pos < limit:
                    rows[pos] = row
    method = "all rows" if count <= limit else "deterministic reservoir sample of rows (seed 0)"
    variables = {}
    for index, name in enumerate(names):
        role, units, evidence = identify(name, {})
        stats = summarize([row[index] for row in rows], count, method, role)
        variables[name] = {"role": role, "evidence": evidence, "units": units,
                           "dtype": "CSV text", "dimensions": ["row"], "shape": [count], "metadata": {},
                           "statistics": stats}
    return {"format": "csv", "dimensions": {"row": count}, "topology": "tabular",
            "variables": variables, "metadata": {},
            "warnings": ["Confirm undocumented units, numeric fill codes, QC rules and cast identifiers from the data source."]}


def sample_slices(shape, limit):
    """Choose basic, strided slices to bound each field's summary array."""
    strides = [1] * len(shape)
    counts = list(shape)
    while math.prod(counts) > limit:
        axis = max(range(len(shape)), key=counts.__getitem__)
        strides[axis] *= 2
        counts[axis] = (shape[axis] + strides[axis] - 1) // strides[axis]
    return tuple(slice(None, None, stride) for stride in strides)


def horizontal_topology(variables):
    coords = [[v["dimensions"] for v in variables.values() if v["role"] == role]
              for role in ("longitude", "latitude")]
    if not all(coords):
        return "undetermined"
    if any(len(group) != 1 for group in coords):
        return "multiple_or_incompatible_horizontal_coordinates"
    lon, lat = coords[0][0], coords[1][0]
    if len(lon) == len(lat) == 1:
        return "paired_points" if lon == lat else "rectilinear"
    if lon == lat and len(lon) == 2:
        return "curvilinear"
    return "multiple_or_incompatible_horizontal_coordinates"


def inspect_netcdf(path, limit):
    try:
        import xarray as xr
    except ImportError as exc:
        raise ValueError("NetCDF inspection requires xarray and a backend for the file format.") from exc
    variables, warnings = {}, []
    with xr.open_dataset(path, decode_times=False, decode_timedelta=False,
                         mask_and_scale=True, cache=False) as ds:
        bounds = {v.attrs[key] for v in ds.variables.values() for key in ("bounds", "climatology")
                  if isinstance(v.attrs.get(key), str)}
        for name in ds.variables:
            var = ds[name]
            attrs = {k: json_safe(var.attrs.get(k, var.encoding.get(k)))
                     for k in ATTRS if k in var.attrs or k in var.encoding}
            role, units, evidence = identify(name, attrs)
            if name in bounds:
                role, evidence = "coordinate_bounds", "referenced as CF coordinate or climatology bounds"
            selectors = sample_slices(var.shape, limit)
            data = var.isel(dict(zip(var.dims, selectors))).values
            method = "all values" if var.size <= limit else "regular strided grid sample"
            stats = summarize(data, var.size, method, role)
            if role == "time" and units and "since" in units.lower() and stats["min"] is not None:
                try:
                    ends = xr.coding.times.decode_cf_datetime(
                        [stats["min"], stats["max"]], units, attrs.get("calendar", "standard"))
                    stats["time_range"] = [str(item) for item in ends]
                except (ValueError, ImportError, OverflowError, KeyError) as exc:
                    warnings.append(f"{name}: dates kept in native units ({type(exc).__name__}); check the calendar.")
            variables[name] = {"role": role, "evidence": evidence, "units": units, "dtype": str(var.dtype),
                               "storage_dtype": str(var.encoding.get("dtype", var.dtype)),
                               "dimensions": list(var.dims), "shape": list(var.shape),
                               "metadata": attrs, "statistics": stats}
        dimensions = dict(ds.sizes)
        metadata = {k: json_safe(ds.attrs[k]) for k in ("title", "source", "institution",
                    "Conventions", "featureType", "version", "references") if k in ds.attrs}
    warnings.append("CF fill/scale decoding applied. QC flags and valid-range metadata are reported for review before plotting.")
    if any(v["statistics"]["sampled"] for v in variables.values()):
        warnings.append("Sampled ranges describe inspected values only. A backend may read full coordinate indexes or storage chunks.")
    return {"format": "netcdf", "dimensions": dimensions, "topology": horizontal_topology(variables),
            "variables": variables, "metadata": metadata, "warnings": warnings}


def inspect_file(path, sample_limit=4096):
    """Return a JSON-compatible single-input report without modifying the file."""
    if not isinstance(sample_limit, int) or sample_limit < 1:
        raise ValueError("sample_limit must be a positive integer.")
    path = Path(path)
    if path.suffix.lower() in (".csv", ".tsv"):
        result = inspect_csv(path, sample_limit)
    elif path.suffix.lower() in (".nc", ".nc4", ".cdf", ".netcdf"):
        result = inspect_netcdf(path, sample_limit)
    else:
        raise ValueError(f"Unsupported input extension: {path.suffix}. Supply CSV, TSV or NetCDF.")
    result["path"] = str(path)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--sample-limit", type=int, default=4096,
                        help="Maximum records per CSV or values per NetCDF variable (default 4096).")
    parser.add_argument("--output", type=Path, help="Write the JSON report to this file.")
    args = parser.parse_args()
    try:
        if args.output and args.output.resolve() in {p.resolve() for p in args.inputs}:
            raise ValueError("Choose an output file distinct from the input files.")
        result = {"datasets": [inspect_file(p, args.sample_limit) for p in args.inputs]}
        payload = json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
        if args.output:
            with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as tmp:
                tmp_path = Path(tmp.name)
            try:
                tmp_path.write_text(payload, encoding="utf-8")
                tmp_path.replace(args.output)
            finally:
                tmp_path.unlink(missing_ok=True)
        else:
            sys.stdout.write(payload)
    except (ImportError, OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()
