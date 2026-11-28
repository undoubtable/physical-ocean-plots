# Run the helpers on a new dataset

The bundled profile command runs from the project root. In the other examples, script paths start at the installed skill folder. Resolve data paths against the user's project and write outputs there. Inspect each tool's `--help` for supported options. Select the actual filenames and variable names from the input inventory.

Use Python with NumPy and Matplotlib for plots, and PyMuPDF for the PDF check. The NetCDF helpers use xarray with an engine for the specific file format. Install SciPy for classic NetCDF or netCDF4 for NetCDF-4/HDF5 and nonstandard calendar support. CSV inspection uses NumPy and the Python standard library.

## Plot the bundled profile

Run this example from the **project root**, including when the skill folder was copied to a new project. The input travels with the skill. The commands below write and check the figure in the project's `results/profile/` directory.

```sh
python .agents/skills/physical-ocean-plots/scripts/plot_profile.py .agents/skills/physical-ocean-plots/assets/gsw_profile.csv --single-cast --vertical-col pressure_dbar --vertical-kind sea-pressure --temperature-col conservative_temperature --temperature-kind conservative --salinity-col absolute_salinity --salinity-kind absolute --outdir results/profile
python .agents/skills/physical-ocean-plots/scripts/check_pdf.py results/profile/profile.pdf
```

## Inspect and slice a field

```sh
python scripts/inspect_ocean.py cast.csv model.nc --output inventory.json
python scripts/plot_gridded.py model.nc --var thetao --isel time=2 --isel lev=0 --out results/surface --strict-font
```

Read the coordinate values at index 2 and index 0 and confirm they answer the request. To get a latitude–depth section from the same variable, keep latitude and depth and select the relevant time and longitude. The helper can choose a map or section from the two retained axes. For comparing maps, set identical numeric `--limits MIN MAX` after unit conversion. If an unusual variable name hides a known signed anomaly, set `--scale diverging` and record the reference period.

Where a gridded product supplies a QC flag, use `--qc FLAG=CODE[,CODE...]` with the accepted codes from its documentation. For a preselected monotonic cast, map the file's own columns to the physical quantities, as in the command below.

```sh
python scripts/plot_profile.py cruise.csv --cast-col station_id --vertical-col p --vertical-kind sea-pressure --temperature-col t90 --temperature-kind in-situ --salinity-col sp --salinity-kind practical --outdir results/cast
```

## Join a track to a grid

```sh
python scripts/match_track_grid.py stations.csv bathy.nc --track-lat lat_deg --track-lon lon_deg --var bottom_depth --max-km 8 --context "Static bathymetry sampled at survey stations" --output results/stations_bathy.csv
```

Here 8 km is an illustrative limit for a particular cruise. Set the actual tolerance from cell size, position accuracy and the purpose of the comparison. This operation attaches a contextual value and the distance to a grid cell. If the product includes a separate wet/dry mask, supply `--wet-mask MASK --wet-value CODE` using the documented wet-cell code. Inputs must identify geographic coordinates. Match time and vertical support separately when using a selected model or satellite slice.

## Compare two time series

Create `comparison.json` next to the source CSVs. Use the source documentation to fill in quantity, support, spatial domain and reference for each record. Identical text must reflect independent evidence from each source. Paths in the manifest resolve relative to the manifest.

```json
{
  "left": {
    "path": "gauge_a.csv", "label": "Gauge A",
    "time": "stamp", "value": "height_cm", "unit": "cm",
    "quantity": "Sea level anomaly", "domain": "Station P",
    "support": "Daily mean, UTC day labelled at start",
    "reference": "1991–2020 Station P mean", "naive_timezone": "UTC"
  },
  "right": {
    "path": "sensor_b.csv", "label": "Sensor B",
    "time": "utc_date", "value": "sla_m", "unit": "m",
    "quantity": "Sea level anomaly", "domain": "Station P",
    "support": "Daily mean, UTC day labelled at start",
    "reference": "1991–2020 Station P mean", "naive_timezone": "UTC"
  }
}
```

```sh
python scripts/compare_series.py comparison.json --outdir results/paired --strict-font
python scripts/check_pdf.py results/paired/comparison.pdf
```

The comparison uses exact UTC timestamps, displays native coverage and computes left minus right for finite pairs. For data requiring aggregation or a different calendar mapping, perform and document that step before running the helper. Read [combining sources](combining-sources.md) for the scientific checks.
