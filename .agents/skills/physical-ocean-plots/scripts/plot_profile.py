"""Plot paired temperature and salinity profiles from one QC-screened CSV cast."""

import argparse
import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ocean_style import configure_style


VERTICAL_LABEL = {
    "depth": "Depth (m)",
    "sea-pressure": "Sea pressure (dbar)",
}
TEMPERATURE_LABEL = {
    "in-situ": "In situ temperature (°C)",
    "potential-0": "Potential temperature at 0 dbar (°C)",
    "conservative": "Conservative Temperature (°C)",
}
SALINITY_LABEL = {
    "practical": "Practical Salinity (PSS-78)",
    "absolute": "Absolute Salinity (g kg⁻¹)",
}
CAST_HEADERS = {
    "cast", "castid", "castno", "castnumber", "profile", "profileid",
    "profileno", "profilenumber", "cyclenumber", "platformnumber",
}
MISSING_TEXT = {"", "na", "n/a", "nan", "null"}


def read_cast(args):
    columns = [args.vertical_col, args.temperature_col, args.salinity_col]
    required = columns + ([args.cast_col] if args.cast_col else [])
    if len(set(required)) != len(required):
        raise ValueError("Map each quantity and the cast identifier to distinct columns.")

    rows = []
    with args.csv.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames or []
        if len(set(header)) != len(header):
            raise ValueError("Duplicate CSV column names make the mapping ambiguous.")
        absent = set(required).difference(header)
        if absent:
            raise ValueError(f"Column(s) absent from CSV: {', '.join(sorted(absent))}.")
        id_columns = [name for name in header
                      if "".join(c for c in name.lower() if c.isalnum()) in CAST_HEADERS]
        if args.cast_col and args.cast_col not in id_columns:
            id_columns.append(args.cast_col)
        first_ids = {}
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV row {reader.line_num} has the wrong number of fields.")
            for name in id_columns:
                value = row[name].strip()
                if value.casefold() in MISSING_TEXT:
                    raise ValueError(f"Missing {name!r} at CSV row {reader.line_num}.")
                if first_ids.setdefault(name, value) != value:
                    raise ValueError(f"Multiple values in {name!r}. Select one cast before plotting.")
            observation = []
            for name in columns:
                token = row[name].strip()
                if token.casefold() in MISSING_TEXT:
                    observation.append(np.nan)
                    continue
                try:
                    value = float(token)
                except ValueError as exc:
                    raise ValueError(f"Invalid number in {name!r} at CSV row {reader.line_num}: {token!r}.") from exc
                if not math.isfinite(value):
                    raise ValueError(f"Nonfinite number in {name!r} at CSV row {reader.line_num}.")
                observation.append(np.nan if value in args.missing_value else value)
            rows.append(observation)
    if not rows:
        raise ValueError("The CSV contains no data rows.")
    vertical, temperature, salinity = np.array(rows).T
    usable_levels = np.isfinite(vertical)
    steps = np.diff(vertical[usable_levels])
    if not steps.size or not (np.all(steps > 0) or np.all(steps < 0)):
        raise ValueError("Select one strictly monotonic cast with at least two distinct vertical levels.")
    for tracer, column in ((temperature, args.temperature_col), (salinity, args.salinity_col)):
        if not np.any(usable_levels & np.isfinite(tracer)):
            raise ValueError(f"No valid measurement with a vertical coordinate in {column!r}.")
    return vertical, temperature, salinity


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Supply °C, positive-down metres or sea pressure in dbar, and PSS-78 "
               "or g/kg as declared. Values are displayed in their supplied units. "
               "Blank, NA, N/A, NaN and null cells mark missing samples.",
    )
    parser.add_argument("csv", type=Path, help="UTF-8 CSV, one row per level.")
    parser.add_argument("--vertical-col", required=True)
    parser.add_argument("--vertical-kind", choices=VERTICAL_LABEL, required=True)
    parser.add_argument("--temperature-col", required=True)
    parser.add_argument("--temperature-kind", choices=TEMPERATURE_LABEL, required=True)
    parser.add_argument("--salinity-col", required=True)
    parser.add_argument("--salinity-kind", choices=SALINITY_LABEL, required=True)
    cast = parser.add_mutually_exclusive_group(required=True)
    cast.add_argument("--cast-col", help="Column identifying a single cast.")
    cast.add_argument("--single-cast", action="store_true",
                      help="Declare that this input was extracted for a single cast.")
    parser.add_argument("--missing-value", action="append", type=float, default=[],
                        help="Additional numeric fill value, applied to all three fields. Repeat as needed.")
    parser.add_argument("--outdir", type=Path, default=Path("."))
    parser.add_argument("--strict-font", action="store_true", help="Require Times New Roman.")
    args = parser.parse_args()
    try:
        vertical, temperature, salinity = read_cast(args)
        family = configure_style(strict_font=args.strict_font)
    except (OSError, UnicodeError, csv.Error, ValueError, RuntimeError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")

    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(140 / 25.4, 92 / 25.4),
                             layout="constrained")
    panels = [
        (temperature, TEMPERATURE_LABEL[args.temperature_kind], "#8b4b28", "(a)"),
        (salinity, SALINITY_LABEL[args.salinity_kind], "#285b73", "(b)"),
    ]
    for ax, (values, label, color, letter) in zip(axes, panels):
        ax.plot(values, vertical, marker="o", markersize=2.4, color=color, linewidth=0.85)
        ax.set_xlabel(label)
        ax.set_title(letter, loc="left")
        ax.spines[["right", "top"]].set_visible(False)
    axes[0].set_ylabel(VERTICAL_LABEL[args.vertical_kind])
    axes[0].invert_yaxis()
    args.outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.outdir / "profile.pdf")
    fig.savefig(args.outdir / "profile.png", dpi=600)
    plt.close(fig)
    counts = [int(np.sum(np.isfinite(vertical) & np.isfinite(v))) for v in (temperature, salinity)]
    print(f"Rendered {counts[0]} temperature and {counts[1]} salinity samples using {family}.")


if __name__ == "__main__":
    main()
