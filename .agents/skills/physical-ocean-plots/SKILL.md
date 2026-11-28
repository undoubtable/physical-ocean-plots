---
name: physical-ocean-plots
description: Adapt physical oceanography plots to new CSV, NetCDF, CTD, Argo, mooring, satellite and model data. Inspect unfamiliar inputs, select a view from their coordinates, align compatible sources and verify the figure. Use for maps, profiles, sections, time series, water-mass diagrams, observation–model comparisons or reproductions of published figures. Default to English labels and Times New Roman.
---

# physical-ocean-plots

Start with the user's scientific question and the files they supplied. Resolve bundled scripts and assets relative to this file. Resolve user inputs and output directories relative to the user's project.

## Quick start

Open a clone of [physical-ocean-plots](https://github.com/undoubtable/physical-ocean-plots) in Codex, or copy the entire skill folder into `.agents/skills/physical-ocean-plots/` in your own project. From that project's root, install the dependencies in your plotting environment.

```sh
python -m pip install -r .agents/skills/physical-ocean-plots/requirements.txt
```

**Try the bundled profile.** Paste this request into Codex chat.

```text
$physical-ocean-plots Plot the bundled gsw_profile.csv as two panels showing Conservative Temperature and Absolute Salinity against sea pressure. Which sampled pressure has the highest salinity? Save the PDF and PNG to results/profile/.
```

Use [gsw_profile.csv](assets/gsw_profile.csv) for this request. Its six levels come from the [TEOS-10 GSW worked example](https://www.teos-10.org/pubs/gsw/html/gsw_CT_from_t.html). Verify that the maximum sampled Absolute Salinity is 35.0256 g/kg at 125 dbar. The outputs are `results/profile/profile.pdf` and `results/profile/profile.png`. The [profile command](references/script-usage.md#plot-the-bundled-profile) reproduces them after setup.

**Use your own data.** Attach the files or name their paths. State the scientific question and any region, time or depth constraints. This request combines a station table with a bathymetry grid.

```text
$physical-ocean-plots Map the stations in data/stations.csv over data/bathymetry.nc. At each station report the nearest grid-cell depth and distance. Choose a distance limit from the local grid spacing, explain it and keep unmatched stations in the table.
```

Read the supplied columns, units and coordinates before choosing the mappings. Keep figure text and captions in English and prefer Times New Roman for both examples and user data.

## Inspect the inputs

1. Run [inspect_ocean.py](scripts/inspect_ocean.py) on each CSV or NetCDF. Inspect the source metadata, column headers and accompanying methods. For a different format, use an appropriate reader to inventory the same information. Record variable definitions, units, QC and fill values, coordinate roles, topology, time/calendar, vertical convention, sampling interval and actual spatial coverage. Treat sampled ranges as provisional.
2. Resolve columns by documented meaning. Prefer CF metadata and the user's data dictionary over aliases. A variable named `temp` with units of °C still needs a temperature definition before a thermodynamic conversion or comparison. A row with a missing tracer may still locate a valid measurement of another tracer.
3. Identify which choices the question fixes. “Surface” can mean an SST product, a shallowest valid model level, or the shallowest observation within a specified range. Check the available levels and their metadata. If several scientifically different choices remain, ask one focused question. Continue any supported inspection or per-source plotting while waiting.

## Choose and execute the workflow

| Evidence in the inputs | Action |
| --- | --- |
| A single QC-screened cast with pressure or depth and temperature/salinity | Map its actual column names to [plot_profile.py](scripts/plot_profile.py). Keep both tracers on the same vertical scale and preserve each one's gaps. Split multiple casts by ID and acquisition direction before plotting. |
| A gridded field with longitude and latitude | Use [plot_gridded.py](scripts/plot_gridded.py) for supported rectilinear slices. Select remaining time/depth dimensions from the question and record the coordinate values. Use source coordinates and the wet mask. |
| A vertical coordinate and a horizontal axis | Draw a section on the native levels. If reducing an extra axis, record its index or the averaging region, weights and coverage. Mark an observational section's station locations and bottom where available. |
| Profiles in temperature–salinity space | Retain the documented temperature/salinity pair. Color by pressure or cast when this answers the question. For density contours use the conversions and reference pressure in [ocean conventions](references/ocean-conventions.md). |
| Two time series of the same physical quantity | Read [combining sources](references/combining-sources.md). If their definitions and support agree, build the manifest and run [compare_series.py](scripts/compare_series.py). Show both sources, paired differences and match counts. |
| Stations or a ship track plus a static or explicitly selected gridded layer | Run [match_track_grid.py](scripts/match_track_grid.py) with a justified spatial tolerance. Use the output to color observations by a contextual variable, or for a comparison after checking the remaining supports. Inspect distances and unmatched rows. |
| Curvilinear/staggered model data, vector rotation, irregular transects, nonstandard calendars or another unsupported layout | Write a dataset-specific plot using native geometry and metadata. Read [ocean conventions](references/ocean-conventions.md). Preserve masks, verify vector orientation and report any unresolved coordinate system. |

Use the bundled helpers where their stated inputs match. For a new format, metric or geometry, adapt the analysis to the source and carry the figure checks below into the new script. Choose a map, section, series or companion panels that answer the actual question. Refer to [script usage](references/script-usage.md) for command patterns and dependencies.

## Adapt the visual encoding

- Compute limits from the selected, QC-screened data. Use a sequential scale for an absolute scalar or speed, a zero-centered diverging scale for signed anomalies or residuals, and a cyclic scale for direction. Check the definition of zero. Record any robust clipping and indicate values beyond the color limits.
- Put like quantities on common units and limits when comparing panels. Where different limits reveal structure, show distinct scales and say so in the caption. Use the sampling density to choose markers, vector thinning and panel layout. Preserve gaps and show observation locations where gridding could suggest extra support.
- Label pressure in dbar or depth in m according to the actual coordinate; orient the vertical axis correctly. Label vectors with their physical units, reference arrow and component frame. Keep English labels, legends and captions. Call [configure_style](scripts/ocean_style.py) before creating axes. Prefer Times New Roman and disclose fallbacks. For an explicit submission target check [journal guidance](references/journals.md).

## Verify and deliver

Render an editable-text PDF and PNG preview, unless the user requested different formats. Inspect at final width. Check a source value or extremum against each panel and check units, masks, signs, time window and deep/shallow orientation. Run [check_pdf.py](scripts/check_pdf.py) for font embedding and final size. Deliver the figure, a reproducible command or script, an English caption and a brief account of the decisions that affected the result. For combined sources, include the alignment method, conversions, paired and excluded counts, and one checked pair. Make clear which support or processing information is still unknown.

For a requested paper reproduction, identify its DOI, panels and corrections, retrieve the authors' versioned figure inputs, and match baselines, spatial support, axis limits, uncertainties and encodings. Verify numerical landmarks and document visual departures. If a panel's inputs are unavailable, specify which other panels can be reproduced faithfully.
