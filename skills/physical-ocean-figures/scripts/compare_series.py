"""Align two preselected ocean time series by exact timestamp and plot paired differences.

Usage: python compare_series.py comparison.json --outdir results [--strict-font]

The JSON manifest contains two objects, "left" and "right". Each describes its
CSV and the measurement as documented by its provider. Example source object:

    {"path": "gauge.csv", "label": "Gauge", "time": "timestamp", "value": "height",
     "quantity": "Sea level anomaly", "unit": "cm", "domain": "Station P surface",
     "support": "UTC daily mean, date labels interval start",
     "reference": "1991-2020 mean", "naive_timezone": "UTC", "missing_values": [-9999]}

Relative input paths start at the manifest's directory. Preselect one time
series per file and apply source-specific QC before running. Quantity, domain,
time support and reference must agree. Include the vertical datum, temperature
convention, anomaly baseline or vector sign when relevant. These declarations
are supplied by the caller. The script cannot derive them from numeric columns.

Use ISO dates or timestamps with up to six fractional digits. An explicit UTC
offset or a per-source naive_timezone of UTC is required. Each source must have
at most one row per timestamp. Choose a common aggregation, sustained coverage
criterion and interval labelling upstream for unmatched sampling schedules.
No resampling or interpolation is performed. Scaled length and speed units can
be converted to the left unit. Other units must match. Outputs are comparison.pdf,
comparison.png, comparison.csv (union of timestamps), and comparison.json.
"""

import argparse
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unicodedata

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from ocean_style import configure_style


DEFINITIONS = ("quantity", "domain", "support", "reference")
REQUIRED = ("path", "label", "time", "value", "unit", *DEFINITIONS)
COLUMNS = ("time_utc", "left_status", "right_status", "left_value",
           "right_value_in_left_unit", "left_minus_right")
OUTPUTS = ("comparison.pdf", "comparison.png", "comparison.csv", "comparison.json")
MISSING = {"", "na", "n/a", "nan", "null"}
SCALES = {
    "m": ("length", 1), "cm": ("length", 0.01), "mm": ("length", 0.001),
    "km": ("length", 1000),
    "m/s": ("speed", 1), "cm/s": ("speed", 0.01), "mm/s": ("speed", 0.001),
}


def normalized_text(value):
    return " ".join(value.split()).casefold()


def unit_scale(left, right):
    """Multiplicative conversion from the right unit to the displayed left unit."""
    def key(unit):
        value = unicodedata.normalize("NFKC", unit).replace("−", "-")
        value = " ".join(value.split())
        value = re.sub(r"\s*/\s*", "/", value)
        return re.sub(r"^(m|cm|mm) s\^?-1$", r"\1/s", value)

    left_key, right_key = key(left), key(right)
    # Preserve the spelling of arbitrary units, e.g. "m s" differs from "ms".
    if left.strip() == right.strip():
        return 1.0
    if left_key in SCALES and right_key in SCALES:
        left_kind, left_meters = SCALES[left_key]
        right_kind, right_meters = SCALES[right_key]
        if left_kind == right_kind:
            return right_meters / left_meters
    raise ValueError(f"Incompatible or unsupported conversion from {right!r} to {left!r}.")


def read_manifest(path):
    with path.open(encoding="utf-8-sig") as stream:
        manifest = json.load(stream)
    if not isinstance(manifest, dict):
        raise ValueError("The manifest must contain left and right source objects.")
    for side in ("left", "right"):
        source = manifest.get(side)
        if not isinstance(source, dict):
            raise ValueError(f"Missing {side} source object.")
        for key in REQUIRED:
            val = source.get(key)
            if not isinstance(val, str) or not val.strip():
                raise ValueError(f"Set {side}.{key} from source metadata.")
            if key in (*DEFINITIONS, "unit") and normalized_text(val) in {"unknown", "unspecified", "?"}:
                raise ValueError(f"Resolve {side}.{key} from source metadata before comparing.")
        if source["time"] == source["value"]:
            raise ValueError(f"Choose different time and value columns for {side}.")
        if source.get("naive_timezone") not in (None, "UTC"):
            raise ValueError(f"{side}.naive_timezone supports UTC. Use explicit offsets for local times.")
        sentinels = source.get("missing_values", [])
        if not isinstance(sentinels, list) or any(type(v) not in (int, float, str) for v in sentinels):
            raise ValueError(f"{side}.missing_values must be a list of numeric or text markers.")
    left, right = manifest["left"], manifest["right"]
    for key in DEFINITIONS:
        if normalized_text(left[key]) != normalized_text(right[key]):
            raise ValueError(f"Different {key}: {left[key]!r} and {right[key]!r}. "
                             "Harmonize the source data and verify their definitions first.")
    if normalized_text(left["label"]) == normalized_text(right["label"]):
        raise ValueError("Choose distinct labels for the two input series.")
    return left, right, unit_scale(left["unit"], right["unit"])


def parse_time(raw, naive_timezone):
    stamp = raw.strip()
    # datetime.fromisoformat silently truncates fractional seconds after digit six.
    if not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}(?:[Tt ]\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})?)?",
        stamp,
    ):
        raise ValueError(f"Invalid ISO timestamp or unsupported precision: {stamp!r}.")
    time = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if time.tzinfo is None:
        if naive_timezone != "UTC":
            raise ValueError(f"Timezone missing for {stamp!r}. Verify the source, then declare UTC "
                             "or provide an explicit offset for each timestamp.")
        time = time.replace(tzinfo=timezone.utc)
    return time.astimezone(timezone.utc)


def read_series(path, source, factor):
    configured = source.get("missing_values", [])
    text_missing = MISSING | {x.strip().casefold() for x in configured if isinstance(x, str)}
    numeric_missing = {x for x in configured if type(x) in (int, float)}
    values = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames or []
        if len(header) != len(set(header)) or any(k not in header for k in (source["time"], source["value"])):
            raise ValueError(f"{path.name}: missing mapped column or duplicate header.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}, line {reader.line_num}: malformed row.")
            try:
                time = parse_time(row[source["time"]], source.get("naive_timezone"))
                if time in values:
                    raise ValueError(f"Repeated UTC timestamp {time.isoformat()}. "
                                     "Select one station/depth and resolve duplicates upstream.")
                raw = row[source["value"]].strip()
                val = None
                if raw.casefold() not in text_missing:
                    original = float(raw)
                    if original not in numeric_missing:
                        val = original * factor
                        if not math.isfinite(val):
                            raise ValueError(f"Nonfinite measurement {raw!r}.")
                values[time] = val
            except (ValueError, OverflowError) as error:
                raise ValueError(f"{path.name}, line {reader.line_num}: {error}") from error
    if not values:
        raise ValueError(f"{path.name} contains no timestamped records.")
    return values


def status(values, time):
    if time not in values:
        return "absent"
    return "missing" if values[time] is None else "valid"


def iso_utc(time):
    return time.isoformat().replace("+00:00", "Z")


def render(left, right, a, b, paired, output):
    fig, (ax, diff_ax) = plt.subplots(2, 1, sharex=True, figsize=(160 / 25.4, 112 / 25.4),
                                      height_ratios=(1.65, 1), layout="constrained")
    for metadata, values, marker, color in ((left, a, "o", "#146478"), (right, b, "+", "#b44e25")):
        points = [(t, v) for t, v in sorted(values.items()) if v is not None]
        times, ys = zip(*points)
        ax.plot(times, ys, linestyle="none", marker=marker, markerfacecolor="none",
                markersize=4.5, markeredgewidth=0.8, color=color,
                label=f"{metadata['label']} (n = {len(points):,})")
    times, differences = zip(*paired.items())
    diff_ax.axhline(0, color="0.63", lw=0.7)
    diff_ax.plot(times, differences, ".", color="#413b63", markersize=4)
    for panel in (ax, diff_ax):
        panel.spines[["right", "top"]].set_visible(False)
    ax.set_title(f"(a)  {left['quantity']}", loc="left")
    ax.set_ylabel(left["unit"])
    ax.legend(loc="best")
    diff_ax.set_title(f"(b)  {left['label']} − {right['label']}  (n = {len(paired):,})", loc="left")
    diff_ax.set_ylabel(f"Difference ({left['unit']})")
    diff_ax.set_xlabel("Time (UTC)")
    locator = mdates.AutoDateLocator(minticks=3, maxticks=7, tz=timezone.utc)
    diff_ax.xaxis.set_major_locator(locator)
    diff_ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator, tz=timezone.utc))
    first = mdates.date2num(min(min(a), min(b)))
    last = mdates.date2num(max(max(a), max(b)))
    pad = (last - first) * 0.04 if first != last else 0.5
    diff_ax.set_xlim(first - pad, last + pad)
    for suffix in ("pdf", "png"):
        fig.savefig(output / f"comparison.{suffix}", dpi=320)
    plt.close(fig)


def compare(manifest, outdir, strict_font=False):
    left, right, factor = read_manifest(manifest)
    paths = [(manifest.parent / source["path"]).resolve() for source in (left, right)]
    outputs = {(outdir / name).resolve() for name in OUTPUTS}
    if outputs.intersection([manifest.resolve(), *paths]):
        raise ValueError("An output path would overwrite the manifest or an input CSV. Choose another --outdir.")
    a, b = read_series(paths[0], left, 1), read_series(paths[1], right, factor)
    times = sorted(a.keys() | b.keys())
    paired = {t: a[t] - b[t] for t in times if a.get(t) is not None and b.get(t) is not None}
    if not paired:
        raise ValueError(f"No finite exact timestamp pairs. Input ranges: "
                         f"{iso_utc(min(a))} to {iso_utc(max(a))} and "
                         f"{iso_utc(min(b))} to {iso_utc(max(b))}. "
                         "Review matchable coverage, sampling intervals and timestamp labels.")
    if not all(math.isfinite(v) for v in paired.values()):
        raise ValueError("A paired subtraction overflowed the available numeric range.")
    family = configure_style(strict_font=strict_font)
    report = {"alignment": "exact UTC timestamp", "output_unit": left["unit"],
              "right_to_left_scale": factor, "difference": "left minus right", "font": family,
              "n_union": len(times), "n_common_timestamps": len(a.keys() & b.keys()),
              "n_valid_pairs": len(paired)}
    for key, source, values in (("left", left, a), ("right", right, b)):
        report[key] = {"declared_source": source, "n_rows": len(values),
                       "n_valid": sum(v is not None for v in values.values()),
                       "start_utc": iso_utc(min(values)), "end_utc": iso_utc(max(values))}
    outdir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=outdir) as temp:
        stage = Path(temp)
        render(left, right, a, b, paired, stage)
        with (stage / "comparison.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(COLUMNS)
            for t in times:
                writer.writerow((iso_utc(t), status(a, t), status(b, t), a.get(t), b.get(t), paired.get(t)))
        (stage / "comparison.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
        for name in OUTPUTS:
            (stage / name).replace(outdir / name)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--strict-font", action="store_true")
    args = parser.parse_args()
    try:
        result = compare(args.manifest, args.outdir, args.strict_font)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(2, f"{error}\n")
    print(f"Matched {result['n_valid_pairs']} finite pairs across {result['n_union']} timestamps. "
          f"Output unit: {result['output_unit']}. Font: {result['font']}.")


if __name__ == "__main__":
    main()
