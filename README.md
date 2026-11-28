# physical-ocean-plots

An installable skill for plotting and combining unfamiliar oceanographic datasets. Give it the files and the scientific question. It inspects variables, coordinates, units and sampling, chooses an appropriate plot, and records how observations were selected or matched. Figure text defaults to English and Times New Roman.

## Use the skill

### 1. Open the example project

Clone the repository and install the Python dependencies in the environment you will use for plotting.

```sh
git clone https://github.com/undoubtable/physical-ocean-plots.git
cd physical-ocean-plots
python -m pip install -r requirements.txt
```

You can also [download the ZIP](https://github.com/undoubtable/physical-ocean-plots/archive/refs/heads/main.zip), extract it, and run the pip command from the extracted folder. Open the folder containing `requirements.txt` in Codex. It already includes the [installed project skill](.agents/skills/physical-ocean-plots/).

### 2. Make a first plot with the sample CSV

Paste this prompt into **Codex chat**. The [sample CSV](.agents/skills/physical-ocean-plots/assets/gsw_profile.csv) and the [quick start](.agents/skills/physical-ocean-plots/SKILL.md#quick-start) travel with the skill when you copy it to another project.

```text
$physical-ocean-plots Plot the bundled gsw_profile.csv as two panels showing Conservative Temperature and Absolute Salinity against sea pressure. Which sampled pressure has the highest salinity? Save the PDF and PNG to results/profile/.
```

The example has six levels. The saved files are `results/profile/profile.pdf` and `results/profile/profile.png`. The salinity maximum occurs at **125 dbar**. After setup, this example runs offline.

### 3. Use it in your own project

Copy the entire [`physical-ocean-plots` skill folder](.agents/skills/physical-ocean-plots/) into `.agents/skills/` in your project. The installed file should be at `.agents/skills/physical-ocean-plots/SKILL.md`. Open that project in Codex. From its root, install the dependencies in your plotting environment.

```sh
python -m pip install -r .agents/skills/physical-ocean-plots/requirements.txt
```

Attach the files or name their paths in your project. Tell Codex the scientific question and, where relevant, the region, date range or depth. Include a data dictionary if your column names or units are specific to your cruise. For example, with a station table and a bathymetry grid you could ask the following.

```text
$physical-ocean-plots Use data/stations.csv and data/bathymetry.nc to show where we sampled on the shelf. Map the stations over bathymetry and label water depth in metres. Return a table with the nearest grid-cell depth and distance for each station. Choose a distance limit from the grid spacing, explain it, and keep unmatched stations in the table.
```

| If you supply | What the skill adapts |
| --- | --- |
| A CTD cast with unfamiliar column names | Maps source columns and units to their physical meanings, shares the vertical axis between tracers and preserves their individual gaps. |
| A field with time, depth, latitude and longitude | Selects the requested coordinates, then draws a horizontal map or a vertical section. Scales respond to the selected values and the distinction between absolute quantities and anomalies. |
| A station or track table plus a gridded layer | Attaches nearby grid values within a justified spatial tolerance. Keeps distances, unmatched rows and missing cells so coverage is visible. |
| Two records of the same variable | Checks observable, spatial domain, averaging interval, units and reference. Aligns exact UTC times and shows both records, their differences and the paired count. |

The [multi-source guide](.agents/skills/physical-ocean-plots/references/combining-sources.md) explains when comparisons need additional metadata. The [command examples](.agents/skills/physical-ocean-plots/references/script-usage.md) give runnable patterns for these helpers. For published figures, use the [journal guide](.agents/skills/physical-ocean-plots/references/journals.md) and the reproductions below.

For a real-data check, we gave the skill the [position of Argo float 5900446, cycle 1](examples/water-mass/) and the [1970–2018 mixed-layer climatology](examples/nature-mixed-layer/). The closest grid center was 18.84 km from the float. It gave seasonal mixed-layer depths of 29.95 m in local summer and 73.22 m in local winter. The float supplied the location. Both depths came from the climatology. The [workflow tests](tests/test_adaptive_workflows.py) reproduce the matchup offline.

## Figure gallery

### Figures from research papers

#### How deep is the winter mixed layer?

![Two maps show summer and winter mixed-layer depths estimated from hydrographic profiles, with a separate depth scale for each season.](examples/nature-mixed-layer/mixed-layer.png)

**Sallée et al., Nature (2021), Fig. 2e–f.** The maps use the original monthly fits to hydrographic profiles collected in 1970–2018. At 55.1°N, 40°W, the depth increases from **46.92 m in summer to 196.41 m in winter**. The summer color scale ends at 100 m and the winter scale at 400 m. [Published figure](https://www.nature.com/articles/s41586-021-03303-x/figures/2) · [Seasonal fields, code and checks](examples/nature-mixed-layer/) · [Figure PDF](examples/nature-mixed-layer/mixed-layer.pdf)

#### What drove global sea-level rise from 1900 to 2018?

![Four panels show global mean sea-level change, contributions from thermal expansion and changing ocean mass, and the corresponding 30-year rates with uncertainty bands.](examples/nature-sea-level/figure1.png)

**Frederikse et al., Nature (2020), Fig. 1a–d.** The upper row shows sea level relative to the 2002–2018 mean. The lower row shows 30-year rates in mm per year. Shading follows the authors' 90% intervals. Compare the observed and summed curves in panel a, then use panel b to see how glaciers, ice sheets and terrestrial water storage contribute. [Published figure](https://www.nature.com/articles/s41586-020-2591-3/figures/1) · [Inputs, code and numerical checks](examples/nature-sea-level/) · [Vector PDF](examples/nature-sea-level/figure1.pdf)

#### Where was the glacial ocean cooler?

![A global ocean map of reconstructed sea surface temperature change from the late Holocene to the Last Glacial Maximum.](examples/nature-glacial-temperature/figure2a.png)

**Tierney et al., Nature (2020), Fig. 2a.** This panel shows reconstructed sea surface temperature in the Last Glacial Maximum minus the late Holocene. All **37,112 ocean cells** match the authors' version 1.0 field on their 1° grid. The strongest cooling extends below the published color scale's −7.5 °C limit. [Published figure](https://www.nature.com/articles/s41586-020-2617-x/figures/2) · [Source grid, code and checks](examples/nature-glacial-temperature/) · [Figure PDF](examples/nature-glacial-temperature/figure2a.pdf)

#### Which marine records informed the reconstruction?

![World maps show four geochemical proxy types in the Last Glacial Maximum and the late Holocene, with record counts in each legend.](examples/nature-glacial-sst/proxy-locations.png)

**Tierney et al., Nature (2020), Fig. 1a–b.** Each dot uses the archived coordinates of a geochemical record. The legends account for **956 records** from the Last Glacial Maximum and **879** from the late Holocene. Several records can share a site. [Published figure](https://www.nature.com/articles/s41586-020-2617-x/figures/1) · [Data, code and counts](examples/nature-glacial-sst/) · [Vector PDF](examples/nature-glacial-sst/proxy-locations.pdf)

### Plotting examples

The following examples cover shorter plotting tasks. The Argo and NOAA figures use observations and observation-based products. The transect and eddy pair use analytical fields, and the six-level profile uses a TEOS-10 worked example.

[Eddy currents](#how-does-the-sea-surface-tilt-drive-the-flow) · [Argo temperature–salinity diagram](#where-is-the-salinity-minimum-in-this-argo-cast) · [Hydrographic section](#how-does-the-thermocline-change-along-the-transect) · [El Niño time series](#when-did-the-equatorial-pacific-warming-peak) · [Vertical profiles](#at-which-pressure-is-this-profile-saltiest)

#### How does the sea surface tilt drive the flow?

![An idealized Northern Hemisphere eddy pair. Arrows circulate clockwise around elevated sea level in the west and counterclockwise around depressed sea level in the east.](examples/currents/currents.png)

The idealized height field produces a **southward current of about 0.45 m/s** between the two eddies. A reference arrow gives the velocity scale, while color and contours show sea surface height anomaly in centimeters. [Equations and prompt](examples/currents/) · [Plotting code](examples/currents/plot_currents.py) · [PDF](examples/currents/currents.pdf)

#### Where is the salinity minimum in this Argo cast?

![Temperature–salinity diagram for South Pacific Argo float 5900446; sample colors indicate sea pressure.](examples/water-mass/argo-ts.png)

The 56 quality-controlled samples in this South Pacific cast place the lowest sampled Practical Salinity at **1,026 dbar**. The diagram uses the float's adjusted in situ temperature and Practical Salinity, with pressure encoded by color. [Argo data extract](examples/water-mass/argo_5900446_001.csv) · [Plotting code](examples/water-mass/plot_argo_ts.py) · [Source and caption](examples/water-mass/) · [PDF](examples/water-mass/argo-ts.pdf)

#### How does the thermocline change along the transect?

![Locator map with thirteen stations above a temperature section showing the 12 °C isotherm and seafloor.](examples/transect/transect.png)

Thirteen hypothetical stations connect the map to the section along 32.5°N. The white 12 °C isotherm deepens toward B. A single analytical seamount supplies both the map contours and the gray seabed in the section. [Plotting code](examples/transect/plot_transect.py) · [Caption and reproduction](examples/transect/) · [PDF](examples/transect/transect.pdf)

#### When did the equatorial Pacific warming peak?

![Oceanic Niño Index from 2014 to 2017, with a marked positive peak and negative anomalies in later seasons.](examples/enso/oni.png)

The largest anomaly in these 48 NOAA Oceanic Niño Index values was **+2.6 °C**, averaged over November 2015 through January 2016. The horizontal axis places each overlapping three-month season at its central month. [NOAA data extract](examples/enso/oni_ersstv6_2014_2017.csv) · [Plotting code](examples/enso/plot_oni.py) · [PDF](examples/enso/oni.pdf)

#### At which pressure is this profile saltiest?

![Paired profiles of Conservative Temperature and Absolute Salinity against sea pressure, with six sample markers on each.](examples/profile/profile.png)

In the six-level TEOS-10 worked example, the highest sampled Absolute Salinity occurs at **125 dbar**. Both panels use the same downward-increasing pressure axis. The same script accepts a single QC-screened CTD cast in CSV format. [Sample CSV](examples/profile/gsw_profile.csv) · [Run it on your cast](examples/profile/) · [PDF](examples/profile/profile.pdf)

## Reproduce or adapt a figure

Use a Python environment with NumPy, Matplotlib and PyMuPDF. Run these commands from the repository root. The ocean plotting tutorials and the Tierney and Sallée figures include their inputs for offline use. For the Frederikse figure, the first run retrieves and verifies the authors' plotting coordinates. Later runs can read the local cache.

```sh
python -m pip install -r requirements.txt
python examples/nature-mixed-layer/plot_mixed_layer.py --strict-font
python examples/nature-sea-level/plot_figure1.py --fetch --strict-font
python examples/nature-glacial-temperature/plot_temperature.py --strict-font
python examples/nature-glacial-sst/plot_proxy_map.py --strict-font
python examples/currents/plot_currents.py --strict-font
python examples/water-mass/plot_argo_ts.py --strict-font
python examples/transect/plot_transect.py --strict-font
python examples/enso/plot_oni.py --strict-font
python .agents/skills/physical-ocean-plots/scripts/check_pdf.py examples/transect/transect.pdf --width-mm 140
```

To use a new CSV, follow the [worked profile command](examples/profile/README.md). Choose the input columns and declare the temperature, salinity and vertical-coordinate types. The script expects a single QC-screened cast in acquisition order. It draws breaks at missing samples and preserves independent temperature and salinity coverage.

For other data layouts, use the skill to write a plot against the actual input. Start Python figures with `configure_style()` from [ocean_style.py](.agents/skills/physical-ocean-plots/scripts/ocean_style.py). The function returns the selected installed font family. If Times New Roman is unavailable, ordinary rendering warns and tries Liberation Serif and then STIXGeneral. Strict mode requires the preferred font. For *Nature* final artwork, `configure_style(journal="nature", strict_font=True)` selects Arial or Helvetica. Install fonts separately on the rendering machine.

The [PDF checker](.agents/skills/physical-ocean-plots/scripts/check_pdf.py) reports embedded font names and page dimensions. It flags absent text, unexpected fonts and selectable CJK characters. Use `--font Arial` or repeat `--font` for other explicitly allowed families. Review the rendered page for overlaps, mathematical glyphs, clipped colorbars and text inside raster layers.
