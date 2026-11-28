# Equatorial Pacific sea surface temperature

![Plot of 48 seasonal index values peaking at +2.6 °C in late 2015 and ending at −0.8 °C in late 2017.](oni.png)

**Figure caption.** Oceanic Niño Index in the equatorial Pacific, January 2014 to December 2017 (season centers). Each point represents an overlapping three-month mean sea surface temperature anomaly in Niño 3.4 (5° S–5° N, 170° W–120° W), derived from NOAA ERSSTv6. The warmest season in this interval was November 2015–January 2016 (NDJ 2015), at +2.6 °C. Shading distinguishes positive and negative anomalies relative to zero. The line connects adjacent seasons.

## Data and reproduction

The CSV preserves four complete rows from the NOAA Climate Prediction Center's historical ERSSTv6 ONI table, including its one-decimal precision and original column order. The source uses 30-year reference climatologies updated at five-year intervals. The year in each row is the year of the central month. For example, DJF 2014 spans December 2013 through February 2014. The script places DJF at January and NDJ at December and uses the tabulated values directly. Snapshot retrieved 28 November 2026. [NOAA CPC historical ONI table](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/)

From the repository root, run the following command. It renders a 140 mm wide vector PDF and a 600 dpi PNG using the bundled data. Add `--strict-font` to require Times New Roman.

```sh
python examples/enso/plot_oni.py
```
