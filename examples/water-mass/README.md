# An observed South Pacific temperature–salinity diagram

![Argo temperature–salinity observations colored by sea pressure, showing a salinity minimum at 1,026 dbar](argo-ts.png)

**Prompt.** “Plot the temperature–salinity relationship for this Argo profile. Use pressure to distinguish the sampled levels, mark the salinity minimum and retain the temperature and salinity definitions in the file.”

**Caption.** Argo float 5900446, cycle 1, sampled the South Pacific near 41.731° S, 164.016° W on 30 April 2004. Each point is one paired delayed-mode measurement of in situ temperature (ITS-90) and Practical Salinity (PSS-78). Color shows sea pressure. The sampled salinity minimum is 34.324 at 1,026 dbar. At the deepest sampled level (1,806 dbar), salinity reaches 34.557 while temperature falls to 2.776 °C. The diagram uses the 56 observed pairs directly.

## Reproduce

Run from the repository root. The bundled [CSV](argo_5900446_001.csv) is sufficient for offline rendering.

```sh
python examples/water-mass/plot_argo_ts.py --strict-font
```

[Plotting script](plot_argo_ts.py) · [Vector PDF](argo-ts.pdf) · [PNG](argo-ts.png)

## Data provenance

The US Argo Project collected the ascending profile (PI Dean Roemmich, AOML data assembly center). The bundled CSV is an extract from the archived version of `D5900446_001.nc` updated 18 July 2014. Its NetCDF position flag is 1 (good) and its time flag is 8 (estimated). [Pinned archive file](https://github.com/euroargodev/argopy-data/blob/cf7732329c444929f5ff38db6d012ed5233b7874/ftp/dac/aoml/5900446/profiles/D5900446_001.nc) · [Current GDAC file](https://data-argo.ifremer.fr/dac/aoml/5900446/profiles/D5900446_001.nc)

For profile index 0, extract `PRES_ADJUSTED`, `PSAL_ADJUSTED` and `TEMP_ADJUSTED`. Retain a level only when all three variables have finite values distinct from their fill values and all three matching `*_ADJUSTED_QC` flags equal 1. All 56 levels qualify. The CSV preserves their supplied order and the source's display precision of one decimal place for pressure and three for temperature and salinity. The plot uses no smoothing or interpolation.

Data credit belongs to the International Argo Program and its contributing national programs. Argo GDAC data are openly available under CC BY 4.0. [Argo GDAC dataset DOI](https://doi.org/10.17882/42182) · [Argo attribution guidance](https://argo.ucsd.edu/data/acknowledging-argo/) · [Data license](https://registry.opendata.aws/argo-gdac-marinedata/)
