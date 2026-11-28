# Where the glacial ocean temperature proxies were collected

![Two global maps show uneven proxy coverage, with clusters in the North Atlantic and along continental margins and few locations in the central Pacific.](proxy-locations.png)

**Figure caption.** Locations of geochemical sea surface temperature proxies in Tierney et al. (2020), replotting Figure 1a–b from the authors’ tables. Panel a covers the Last Glacial Maximum (23–19 thousand years ago). Panel b covers the late Holocene (4–0 thousand years ago). Each circle represents one proxy record. Records can share coordinates, so some circles overlap. Colour indicates the geochemical proxy, and parentheses give the number of records. The two maps use the same Greenwich-centred Mollweide equal-area projection and present-day coastlines for orientation. [Published study](https://doi.org/10.1038/s41586-020-2617-x) · [Published figure and legend, p. 570](https://par.nsf.gov/servlets/purl/10337358)

## What is reproduced

Both maps preserve the published record coordinates and four legend categories. They show where the evidence came from. Neither temperature estimates nor uncertainty intervals are encoded in the original Figure 1. The maps here use an independently chosen projection, new coastlines, graticules and typography. The original caption does not specify the projection.

| Proxy | Source code | Last Glacial Maximum | Late Holocene |
|---|---|---:|---:|
| Foraminiferal oxygen isotope ratio (δ¹⁸O) | `delo` | 594 | 513 |
| Foraminiferal magnesium/calcium ratio (Mg/Ca) | `mg` | 150 | 129 |
| Alkenone unsaturation index (Uᴷ′₃₇) | `uk` | 192 | 218 |
| Tetraether index (TEX₈₆) | `tex` | 20 | 19 |
| **Total records** | | **956** | **879** |

## Sources and reproduction

[proxy_locations.csv](proxy_locations.csv) retains the core ID, latitude, longitude and proxy type from all rows of `Tierney2020_LGMProxyData.csv` and `Tierney2020_LHProxyData.csv`. The added `period` and `source_row` fields identify the source table and its one-based data-row number. Coordinates are in decimal degrees east and north. Data credit: Tierney, J. E., Zhu, J., King, J., Malevich, S. B., Hakim, G. J. and Poulsen, C. J. (2020), *Last Glacial Maximum SST proxy collection and data assimilation*, PANGAEA, CC BY 4.0. [Dataset and licence](https://doi.org/10.1594/PANGAEA.920596) · [Authors’ mirrored CSVs](https://github.com/jesstierney/lgmDA/tree/master/proxyData)

[ne_110m_land.geojson](ne_110m_land.geojson) contains the land polygon geometries from Natural Earth at 1:110 million scale. Non-geometric attributes were removed. [Original geographic data](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson) · [Public domain terms](https://www.naturalearthdata.com/about/terms-of-use/)

Run from the repository root. The program checks the eight counts against the published legend, validates the coordinates and verifies that each source row appears once. It writes a 153 × 177 mm [vector PDF](proxy-locations.pdf) and a 330 dpi PNG preview, using the bundled data. Add `--strict-font` to require Times New Roman.

```sh
python examples/nature-glacial-sst/plot_proxy_map.py
python .agents/skills/physical-ocean-plots/scripts/check_pdf.py examples/nature-glacial-sst/proxy-locations.pdf --width-mm 153
```
