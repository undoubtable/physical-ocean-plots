# Temperature and salinity profiles

![Two profiles from six example pressure levels. Conservative Temperature falls from 28.81 to 4.32 °C. Absolute Salinity reaches its highest sampled value at 125 dbar.](profile.png)

**Figure caption.** (a) Conservative Temperature and (b) Absolute Salinity at six sea pressures in the TEOS-10 Gibbs SeaWater Toolbox worked example. Pressure increases downward. Markers show the tabulated values, and straight segments join neighboring samples.

The CSV preserves the example's sea pressures (dbar), Absolute Salinities (g kg⁻¹), and calculated Conservative Temperatures (°C) at the precision published by the toolbox. The extra digits reproduce its numerical example and do not express measurement accuracy. [GSW `gsw_CT_from_t` worked example](https://www.teos-10.org/pubs/gsw/html/gsw_CT_from_t.html)

From the repository root, run the following command to rebuild the [vector PDF](profile.pdf) and PNG at the same size. The supplied figures use Times New Roman. Add `--strict-font` to require it on your machine.

```sh
python .agents/skills/physical-ocean-plots/scripts/plot_profile.py examples/profile/gsw_profile.csv --single-cast --vertical-col pressure_dbar --vertical-kind sea-pressure --temperature-col conservative_temperature --temperature-kind conservative --salinity-col absolute_salinity --salinity-kind absolute --outdir examples/profile
```
