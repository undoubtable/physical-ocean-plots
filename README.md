# Physical Ocean Figures

A plotting skill for physical oceanographers working with CTD casts, ocean model output and climate indices. It carries data definitions through to the axes and caption, uses English figure text and prefers Times New Roman. The three examples below include the input data or generating equations, plotting code, a PNG preview and a PDF with embedded fonts.

![An idealized survey track over a seamount and the temperature section along the same track](examples/transect/transect.png)

| Example | What to look for | Figure |
| --- | --- | --- |
| [Idealized Pacific transect](examples/transect/) | Thirteen hypothetical stations connect the map to the section. The gray seabed and the map isobaths come from the same analytical topography. | [PDF](examples/transect/transect.pdf) |
| [NOAA Oceanic Niño Index](examples/enso/) | A real 48-season record shows the 2015–16 warm peak. Dates represent the middle month of overlapping three-month SST anomalies. | [PDF](examples/enso/oni.pdf) |
| [TEOS-10 hydrographic profile](examples/profile/) | Six numerical example levels show Conservative Temperature and Absolute Salinity against sea pressure. The CSV command also accepts your own preselected cast. | [PDF](examples/profile/profile.pdf) |

## Use the skill

In an agent that supports the Agent Skills format, install the **entire** [physical-ocean-figures skill folder](skills/physical-ocean-figures/). In Codex, copy that folder into your project's `.agents/skills/` directory, then invoke `$physical-ocean-figures`. Inside this repository you can also ask the agent to follow [SKILL.md](skills/physical-ocean-figures/SKILL.md) directly.

> Use $physical-ocean-figures to plot my CTD cast. Use the metadata to label salinity and temperature, retain sampling gaps, and deliver the two profiles as a 140 mm PDF with embedded Times New Roman and an English caption.

Use the [domain guide](skills/physical-ocean-figures/references/ocean-conventions.md) for velocity maps, depth sections, temperature–salinity diagrams, Hovmöller diagrams and ocean time series. The [journal guide](skills/physical-ocean-figures/references/journals.md) links specific editorial rules and published figures from *Nature*, *Journal of Physical Oceanography*, *JGR: Oceans* and *Ocean Science*, and credits the existing plotting skills consulted.

## Reproduce or adapt a figure

Use a Python environment with NumPy, Matplotlib and PyMuPDF. Run these commands from the repository root. The examples render offline after the packages are installed.

```sh
python -m pip install -r requirements.txt
python examples/transect/plot_transect.py --strict-font
python examples/enso/plot_oni.py --strict-font
python skills/physical-ocean-figures/scripts/check_pdf.py examples/transect/transect.pdf --width-mm 140
```

To use a new CSV, follow the [worked profile command](examples/profile/README.md). Choose the input columns and declare the temperature, salinity and vertical-coordinate types. The script expects a single QC-screened cast in acquisition order. It draws breaks at missing samples and preserves independent temperature and salinity coverage.

For other data layouts, use the skill to write a plot against the actual input. Start Python figures with `configure_style()` from [ocean_style.py](skills/physical-ocean-figures/scripts/ocean_style.py). The function returns the selected installed font family. If Times New Roman is unavailable, ordinary rendering warns and tries Liberation Serif and then STIXGeneral. Strict mode requires the preferred font. For *Nature* final artwork, `configure_style(journal="nature", strict_font=True)` selects Arial or Helvetica. Install fonts separately on the rendering machine.

The [PDF checker](skills/physical-ocean-figures/scripts/check_pdf.py) reports embedded font names and page dimensions. It flags absent text, unexpected fonts and selectable CJK characters. Use `--font Arial` or repeat `--font` for other explicitly allowed families. Review the rendered page for overlaps, mathematical glyphs, clipped colorbars and text inside raster layers.
