# Journal guidance and figure exemplars

Select the target journal and production stage before fixing the final dimensions and type. The default for ordinary work is English lettering in Times New Roman. These publisher pages were consulted on 28 November 2026. Recheck the current instructions for a submission.

| Target | How to prepare the figure |
| --- | --- |
| *Journal of Physical Oceanography* (AMS) | Compose with the final width in mind. AMS lists 80 mm for one column, 140 mm for two, and 165 mm for a wider placement. Keep a consistent typeface and inspect the embedded font. AMS lists Times among standard fonts. [Figure sizing](https://www.ametsoc.org/ams/publications/author-information/figure-information-for-authors/figure-sizing/) · [Artwork guidance](https://www.ametsoc.org/ams/publications/author-information/figure-information-for-authors/) |
| *Journal of Geophysical Research: Oceans* (AGU) | Indicate latitude and longitude on maps. Deliver multipart figures together, mark panels with lowercase letters, and keep the overall figure number and caption in the manuscript. Preserve the supporting data and generating software. [Text and graphics requirements](https://www.agu.org/publications/authors/journals/text-graphics-requirements) |
| *Ocean Science* (Copernicus) | Use a single family, embed it in vector output and consider a sans-serif family. Use lowercase letters in parentheses for panels. [Manuscript preparation](https://www.ocean-science.net/submission.html) |
| *Nature* (flagship, final artwork) | Use sans-serif type, preferably Arial or Helvetica, 5–7 pt for ordinary figure text and 8 pt bold upright lowercase panel labels. Keep vector text editable. Use `configure_style(journal="nature")` as a starting point and size the panel labels explicitly. Tell the user which family was applied. [Research figure specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) |

## Read published figures for specific design choices

- **Relate flow direction to the observing track.** Lazaneo et al. (2020), *JGR: Oceans*, Fig. 1 links the shipboard ADCP track to a section of signed meridional velocity. Distinguish northward and southward flow in the color scale and name the measured component in the label. [Paper](https://doi.org/10.1029/2019JC015338)
- **Show a section's geography and sampling.** Baumann et al. (2026), *Ocean Science*, Fig. 1 locates hydrographic transects on a map and marks the sampled stations on sections of Conservative Temperature, Absolute Salinity and velocity. The isopycnals provide a common vertical reference. Use a locator and station marks when a reader needs to judge the spatial support of a section. [Article and caption](https://os.copernicus.org/articles/22/17/2026/)
- **Show the change of sampling direction.** Scheifele, Waterman and Carpenter (2021), *Journal of Physical Oceanography*, Fig. 2 pairs vertical profiles with sections along a glider track. The section is divided where the glider changed heading. Use this solution when a single straight axis would obscure a change of direction. [Paper](https://doi.org/10.1175/JPO-D-20-0057.1)
- **Show both spatial variation and a summary.** Sallée et al. (2021), *Nature*, Fig. 3 pairs mapped trends with a zonal median and a percentile range. Label a spatial spread as such; a confidence interval answers a different question. Use the corrected article when referring to numerical values. [Paper](https://doi.org/10.1038/s41586-021-03303-x) · [Author correction](https://doi.org/10.1038/s41586-021-03745-3)

## Existing skills consulted

[Oceanography Plotting Style](https://github.com/Char0nChengg/oceanography-plotting-style/blob/main/SKILL.md) covers ocean-map layout, longitude seams, velocity keys and print readability. [Scientific Visualization](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-visualization/SKILL.md) covers accessible figures, gaps, provenance and export review. The scripts, teaching figures and wording in this repository were developed for this skill.
