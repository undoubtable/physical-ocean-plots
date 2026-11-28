# Physical Ocean Figures

Create physical oceanography figures with English labels and Times New Roman. Every example includes a finished figure, the code that draws it, and either the source data or the equations that generate them.

## Figure gallery

[Eddy currents](#how-does-the-sea-surface-tilt-drive-the-flow) · [Argo temperature–salinity diagram](#where-is-the-salinity-minimum-in-this-argo-cast) · [Hydrographic section](#how-does-the-thermocline-change-along-the-transect) · [El Niño time series](#when-did-the-equatorial-pacific-warming-peak) · [Vertical profiles](#at-which-pressure-is-this-profile-saltiest)

### How does the sea surface tilt drive the flow?

![An idealized Northern Hemisphere eddy pair. Arrows circulate clockwise around elevated sea level in the west and counterclockwise around depressed sea level in the east.](examples/currents/currents.png)

The idealized height field produces a **southward current of about 0.45 m/s** between the two eddies. A reference arrow gives the velocity scale, while color and contours show sea surface height anomaly in centimeters. [Equations and prompt](examples/currents/) · [Plotting code](examples/currents/plot_currents.py) · [PDF](examples/currents/currents.pdf)

### Where is the salinity minimum in this Argo cast?

![Temperature–salinity diagram for South Pacific Argo float 5900446; sample colors indicate sea pressure.](examples/water-mass/argo-ts.png)

The 56 quality-controlled samples in this South Pacific cast place the lowest sampled Practical Salinity at **1,026 dbar**. The diagram uses the float's adjusted in situ temperature and Practical Salinity, with pressure encoded by color. [Argo data extract](examples/water-mass/argo_5900446_001.csv) · [Plotting code](examples/water-mass/plot_argo_ts.py) · [Source and caption](examples/water-mass/) · [PDF](examples/water-mass/argo-ts.pdf)

### How does the thermocline change along the transect?

![Locator map with thirteen stations above a temperature section showing the 12 °C isotherm and seafloor.](examples/transect/transect.png)

Thirteen hypothetical stations connect the map to the section along 32.5°N. The white 12 °C isotherm deepens toward B. A single analytical seamount supplies both the map contours and the gray seabed in the section. [Plotting code](examples/transect/plot_transect.py) · [Caption and reproduction](examples/transect/) · [PDF](examples/transect/transect.pdf)

### When did the equatorial Pacific warming peak?

![Oceanic Niño Index from 2014 to 2017, with a marked positive peak and negative anomalies in later seasons.](examples/enso/oni.png)

The largest anomaly in these 48 NOAA Oceanic Niño Index values was **+2.6 °C**, averaged over November 2015 through January 2016. The horizontal axis places each overlapping three-month season at its central month. [NOAA data extract](examples/enso/oni_ersstv6_2014_2017.csv) · [Plotting code](examples/enso/plot_oni.py) · [PDF](examples/enso/oni.pdf)

### At which pressure is this profile saltiest?

![Paired profiles of Conservative Temperature and Absolute Salinity against sea pressure, with six sample markers on each.](examples/profile/profile.png)

In the six-level TEOS-10 worked example, the highest sampled Absolute Salinity occurs at **125 dbar**. Both panels use the same downward-increasing pressure axis. The same script accepts a single QC-screened CTD cast in CSV format. [Sample CSV](examples/profile/gsw_profile.csv) · [Run it on your cast](examples/profile/) · [PDF](examples/profile/profile.pdf)

## Use the skill

In an agent that supports the Agent Skills format, install the **entire** [physical-ocean-figures skill folder](skills/physical-ocean-figures/). In Codex, copy that folder into your project's `.agents/skills/` directory, then invoke `$physical-ocean-figures`. Inside this repository you can also ask the agent to follow [SKILL.md](skills/physical-ocean-figures/SKILL.md) directly.

> Use $physical-ocean-figures to plot my CTD cast. Use the metadata to label salinity and temperature, retain sampling gaps, and deliver the two profiles as a 140 mm PDF with embedded Times New Roman and an English caption.

Use the [domain guide](skills/physical-ocean-figures/references/ocean-conventions.md) for velocity maps, depth sections, temperature–salinity diagrams, Hovmöller diagrams and ocean time series. The [journal guide](skills/physical-ocean-figures/references/journals.md) links specific editorial rules and published figures from *Nature*, *Journal of Physical Oceanography*, *JGR: Oceans* and *Ocean Science*, and credits the existing plotting skills consulted.

## Reproduce or adapt a figure

Use a Python environment with NumPy, Matplotlib and PyMuPDF. Run these commands from the repository root. The examples render offline after the packages are installed.

```sh
python -m pip install -r requirements.txt
python examples/currents/plot_currents.py --strict-font
python examples/water-mass/plot_argo_ts.py --strict-font
python examples/transect/plot_transect.py --strict-font
python examples/enso/plot_oni.py --strict-font
python skills/physical-ocean-figures/scripts/check_pdf.py examples/transect/transect.pdf --width-mm 140
```

To use a new CSV, follow the [worked profile command](examples/profile/README.md). Choose the input columns and declare the temperature, salinity and vertical-coordinate types. The script expects a single QC-screened cast in acquisition order. It draws breaks at missing samples and preserves independent temperature and salinity coverage.

For other data layouts, use the skill to write a plot against the actual input. Start Python figures with `configure_style()` from [ocean_style.py](skills/physical-ocean-figures/scripts/ocean_style.py). The function returns the selected installed font family. If Times New Roman is unavailable, ordinary rendering warns and tries Liberation Serif and then STIXGeneral. Strict mode requires the preferred font. For *Nature* final artwork, `configure_style(journal="nature", strict_font=True)` selects Arial or Helvetica. Install fonts separately on the rendering machine.

The [PDF checker](skills/physical-ocean-figures/scripts/check_pdf.py) reports embedded font names and page dimensions. It flags absent text, unexpected fonts and selectable CJK characters. Use `--font Arial` or repeat `--font` for other explicitly allowed families. Review the rendered page for overlaps, mathematical glyphs, clipped colorbars and text inside raster layers.
