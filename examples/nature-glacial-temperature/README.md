# Reconstructed glacial sea surface temperature change

![Pacific-centred map of reconstructed sea surface temperature differences. Cooling is particularly strong in the northern North Atlantic and North Pacific and in parts of the Southern Ocean.](figure2a.png)

**Figure caption.** Mean annual sea surface temperature during the Last Glacial Maximum (23–19 ka) minus the late Holocene (4–0 ka), in degrees Celsius. Blue indicates colder glacial conditions. The field comes from the data assimilation reconstruction by Tierney and colleagues. Dark cells have no reported ocean estimate. The colour key follows Figure 2a, including saturation beyond the outer colour limits. [Published study](https://doi.org/10.1038/s41586-020-2617-x) · [Original panel, p. 571](https://par.nsf.gov/servlets/purl/10337358)

## Data and comparison

The extract takes `deltaSST` directly from the authors' version 1.0 ocean product, `Tierney2020_DA_ocn_regrid.nc`. The authors provided this 1° latitude–longitude grid by bilinearly remapping their native ocean grid. It contains the reconstructed anomaly itself. For a map of proxy sampling locations, see the separate [Figure 1 example](../nature-glacial-sst/README.md).

All 37,112 finite grid-cell values are retained at source precision. Source NaNs and the declared missing-value sentinel are represented by NaN in [delta_sst.npz](delta_sst.npz). Black on the map includes continental interiors and any coastal or high-latitude cells where the authors supplied no estimate. The extract spans −9.8084 to +1.7402 °C. The 504 cells below −7.5 °C share the cold-end colour.

The plot preserves the Pacific-centred view, blue–red colour direction and printed ticks at −6, −3, 0, 3 and 6 °C. It renders individual cells explicitly on a Robinson projection and uses the authors' grid mask at its native extraction resolution. The resulting coastlines and colour boundaries retain visible grid steps. The original panel uses smoother boundaries. Panel lettering and English text use the project font preference.

| Source cell centre | `deltaSST` (°C) |
|---|---:|
| 0.5° N, 180.5° E | −3.4310315292 |
| 30.5° N, 300.5° E | −2.4396132303 |
| 50.5° S, 180.5° E | −6.1243436615 |

**Data credit.** Tierney, J. E., Zhu, J., King, J., Malevich, S. B., Hakim, G. and Poulsen, C. (2020). *Last Glacial Maximum SST proxy collection and data assimilation*. PANGAEA. Data are licensed under Creative Commons Attribution 4.0. The extract selects the two coordinates and one anomaly variable from the original file. [Dataset and licence](https://doi.org/10.1594/PANGAEA.920596) · [Pinned source file](https://github.com/jesstierney/lgmDA/blob/8eb77f20d830f5eb3d5f0064fabddd574de1e7fa/version1.0/Tierney2020_DA_ocn_regrid.nc)

## Reproduce

Run from the repository root. The script checks the coordinate axes, valid-cell count and three spatial reference values before writing the 140 × 98 mm [PDF](figure2a.pdf) and 600 dpi PNG. A shared style helper selects Times New Roman. Omit `--strict-font` to permit a serif fallback.

```sh
python examples/nature-glacial-temperature/plot_temperature.py --strict-font
python .agents/skills/physical-ocean-plots/scripts/check_pdf.py examples/nature-glacial-temperature/figure2a.pdf --width-mm 140
```

For an independent rebuild of the bundled extract, download the pinned source file, install SciPy and pass its local path. Before extraction the script verifies the input against SHA-256 `b4d23c3299a69d5f8d2fe6228d46553faada6a87c5041d818f9a7e3059657aa9`. Routine offline plotting requires NumPy and Matplotlib.

```sh
python examples/nature-glacial-temperature/plot_temperature.py --extract-from /path/to/Tierney2020_DA_ocn_regrid.nc
```
