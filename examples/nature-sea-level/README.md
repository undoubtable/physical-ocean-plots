# Global sea-level budget, 1900–2018

An independent, four-panel reconstruction of **Figure 1** in Frederikse et al., “The causes of sea-level rise since 1900,” *Nature* 584, 393–397 (2020). [Published figure](https://www.nature.com/articles/s41586-020-2591-3/figures/1) · [Paper](https://doi.org/10.1038/s41586-020-2591-3) · [Vector reproduction](figure1.pdf)

![Observed sea level, contributions from heating and ocean mass, and their rates of change in four panels.](figure1.png)

**Figure caption.** Global mean sea level (GMSL) and its contributors. Panel a compares the tide-gauge reconstruction and satellite altimetry with ocean thermal expansion, changes in ocean mass and the sum of those two contributions. Panel b separates the ocean-mass contribution into glaciers, the Greenland and Antarctic ice sheets, and terrestrial water storage (TWS). The broken lines separate three TWS components. Panels c and d show the corresponding 30-year rate estimates. Curves represent ensemble means. Shading spans the 5th to 95th percentiles. Heights in a and b use the 2002–2018 reference mean. TWS subcomponents are shown through 2003 and altimetry starts in 1993, matching the source coverage.

## Figure-to-data mapping

The independent renderer uses the authors' published plotting coordinates for the lines and both sides of each uncertainty band. It decodes the native GMT confidence polygons, then draws the four panels in Matplotlib. All 20 distinct series retain their supplied time coordinates. Rate curves have valid values from 1908 through 2010. The published PDF supplies the color assignments, panel order, labels, scale limits and dashed-line conventions. This version uses Times New Roman and a different font metric. [Author PDF, p. 394](https://zanna-researchteam.github.io/files/Frederikse-et-al-2020.pdf) · [Authors' coordinate export code](https://github.com/thomasfrederikse/sealevelbudget_20c/blob/eb3155da7255cd7e17cd574464e730b6ba16cb7d/figures/figure_global_tseries_trends.py)

| Panel | Source files in `Global_tseries_trends` | Coverage and units |
| --- | --- | --- |
| a | `tseries` for obs, alt, budget, steric, grd | Annual heights in mm |
| b | `tseries` for grd, glac, GrIS, AIS, tws, nat, dam, gwd | Annual height contributions in mm |
| c | `sliding` for obs, budget, steric, grd | 30-year rates in mm yr⁻¹ |
| d | `sliding` for grd, glac, GrIS, AIS, tws | 30-year rates in mm yr⁻¹ |

## Reproduce

Install Python 3.9+, NumPy and Matplotlib 3.6+. From the repository root, fetch the pinned numerical inputs and render the figure.

```sh
python examples/nature-sea-level/plot_figure1.py --fetch
```

The first command validates all 40 source coordinate files and writes a local NumPy cache. To rerender offline, run the same script without `--fetch`. For a computer with Times New Roman installed, add `--strict-font`. If you have already downloaded the pinned [author archive](https://codeload.github.com/thomasfrederikse/sealevelbudget_20c/zip/eb3155da7255cd7e17cd574464e730b6ba16cb7d), use `--source-archive PATH` on first use. Pass `--cache PATH` to choose the cache file location, or `--outdir DIR` to choose where the 183 × 89 mm PDF and 600 dpi PNG are written.

## Numerical checks

Source revision `eb3155da7255cd7e17cd574464e730b6ba16cb7d`. The importer checks a SHA-256 digest over the names and original bytes of the 40 coordinate files. Its checksum is `f02f313bc101ad4894aa72468bd1415138b32a1eeec51fb127a0690780a18ede`. All 3,513 finite annual lower, mean and upper estimates represented in the authors' `Global` worksheet agree with their plotting tables to within 0.0005 mm. They have the same missing-value masks. The workbook omits a separate combined barystatic column. For that series and all rate estimates, the drawing uses the authors' files directly. The workbook's published MD5 is `1d5080c0f925b0e33ad558eedb733da6`. [Supporting workbook](https://doi.org/10.5281/zenodo.3862995)

| Plotted landmark | Lower | Mean | Upper |
| --- | ---: | ---: | ---: |
| a · Observed GMSL, 1900 (mm) | −203.557 | −173.261 | −141.003 |
| a · Observed GMSL, 2018 (mm) | 24.994 | 35.636 | 46.214 |
| b · Glaciers, 1900 (mm) | −95.500 | −79.554 | −62.500 |
| c · Observed rate, 2010 (mm yr⁻¹) | 2.836 | 3.288 | 3.729 |
| d · TWS rate, 1970 (mm yr⁻¹) | −0.851 | −0.640 | −0.435 |

## Credit and reuse

Underlying estimates and original figure design are credited to Thomas Frederikse, Felix Landerer, Lambert Caron, Surendra Adhikari, David Parkes, Vincent W. Humphrey, Sönke Dangendorf, Peter Hogarth, Laure Zanna, Lijing Cheng and Yun-Hao Wu (2020). Please cite the paper and data DOI when reusing the results. The authors' repository and Zenodo description carry all-rights-reserved notices. This example supplies newly written rendering code and a redrawn figure. The first-run command retrieves the upstream numeric inputs directly into a local cache. The original article artwork, workbook, plotting scripts and coordinate tables remain with their publishers. [Data supplement](https://doi.org/10.5281/zenodo.3862995) · [Original plotting files and scripts](https://github.com/thomasfrederikse/sealevelbudget_20c/tree/eb3155da7255cd7e17cd574464e730b6ba16cb7d/GMT/Budget_20c/Global_tseries_trends)
