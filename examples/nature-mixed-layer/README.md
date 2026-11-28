# Summer and winter mixed-layer depth

Sallée et al. (2021), *Nature* 591, 592–598, Figure 2e–f. This redraw uses the authors' archived monthly estimates and the seasonal calculation in their figure script. [Article](https://doi.org/10.1038/s41586-021-03303-x) · [Author manuscript and figure captions](https://eprints.soton.ac.uk/448938/)

![Two global maps of mixed-layer depth, with deeper winter layers in the North Atlantic and Southern Ocean. The color scales run from 0 to 100 m in summer and 0 to 400 m in winter.](mixed-layer.png)

**Figure caption.** Global climatological mixed-layer depth inferred from 1970–2018 hydrographic profiles, for local summer (e) and winter (f). Depth increases positively downward. The source study defines the base of the mixed layer using a potential-density increase of 0.03 kg m⁻³ relative to 10 m depth. White ocean cells lack a qualifying seasonal estimate. Beige outlines give present-day land context. The upper ends of the color scales differ by a factor of four. Triangular tips include fitted values beyond the indicated ranges.

## Data and processing

The input is `MLD_Stratification_1970_2018.mat` from version 1 of the authors' data archive. Its MD5 is `b413769cf98606310b53fb061029ded4`. Use the means from the original fit that includes the trend term. The authors later released a separate climatology fitted without a trend; it is a different product. [Original archive](https://doi.org/10.5281/zenodo.4073174) · [Later release description](https://doi.org/10.5281/zenodo.5776180)

At each native 0.5° grid cell, the extraction keeps monthly `ML_PRESSURE_WEIGHTED_MEAN` estimates where `ML_NUM_PROFS >= 200`. The authors plot this field directly and label the scale as depth in meters. This example uses the same numerical values and unit convention. It averages the eligible months within January–March and August–October, preserving cells with no eligible months as missing. The original script uses MATLAB latitude rows 1–157 for austral seasons and the remaining rows for boreal seasons. Austral summer is January–March and boreal summer is August–October. Winter uses the other three-month period in each hemisphere. The bundled array retains the fitted values, including regression outliers. The plotting limits match the paper. [Authors' figure code](https://github.com/jbsallee-ocean/GlobalMLDchange/blob/main/MLDtrend_revision_v4.m)

## Reproduce

The archived coordinate of MATLAB row 157 is 0.4°S and row 158 is 0.1°N. Each seasonal field contains 163,110 finite grid cells. At 55.1°N, 40°W in the North Atlantic, the reconstructed values are 46.92 m in summer and 196.41 m in winter.

Run these commands from the repository root.

```sh
python examples/nature-mixed-layer/plot_mixed_layer.py --strict-font
python .agents/skills/physical-ocean-plots/scripts/check_pdf.py examples/nature-mixed-layer/mixed-layer.pdf --width-mm 140
```

The [plotting script](plot_mixed_layer.py) produces the [PDF](mixed-layer.pdf) and [PNG](mixed-layer.png) offline using [seasonal_mld.npz](seasonal_mld.npz) and the repository's [Natural Earth 1:110m land polygons](../nature-glacial-sst/ne_110m_land.geojson). Styling choices include a cylindrical longitude–latitude grid, a sequential palette and Times New Roman. To regenerate the compact data from the original MATLAB file, install SciPy and run the following command.

```sh
python examples/nature-mixed-layer/extract_seasons.py /path/to/MLD_Stratification_1970_2018.mat
```

**Attribution.** The bundled seasonal fields are derived from the CC BY 4.0 dataset of J.-B. Sallée, V. Pellichero, C. Akhoudas, E. Pauthenet, L. Vignes, S. Schmidtko, A. Naveira Garabato, P. Sutherland and M. Kuusela. These derived data retain that attribution and license. Natural Earth land data are public domain. [Dataset record](https://zenodo.org/records/4073174) · [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/) · [Natural Earth terms](https://www.naturalearthdata.com/about/terms-of-use/)
