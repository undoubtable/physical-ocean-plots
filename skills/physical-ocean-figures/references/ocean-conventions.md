# Physical oceanography plotting conventions

## Select a figure by the question

| Scientific question | Figure | What the reader needs to see |
| --- | --- | --- |
| Where does a jet flow? | Speed or signed scalar field with sparse velocity arrows | Projection, geographic coordinates, vector basis, vector scale and sampling depth or averaging interval |
| Where does a thermocline intersect a topographic feature? | Track map and vertical section | Endpoints, distance convention, station locations, temperature type, observed support, masked bottom |
| How do two casts differ? | Aligned temperature and salinity profiles with a shared vertical scale | Cast identity, instrument/QC, observed levels, gaps and vertical units |
| Which water masses occupy a layer? | Temperature–salinity diagram, optionally colored by pressure | Declared salinity and temperature types, units and potential-density reference pressure |
| How does a signal propagate? | Longitude–time or latitude–time Hovmöller plot | Coordinate across which the data were averaged, weights, time resolution, gap mask and reference period |
| When is the anomaly strongest? | Time series around an explicit baseline | Reference period or product definition, smoothing window and timestamps, coverage and uncertainty if available |

## Maps and velocities

- Inspect whether coordinates are one-dimensional, curvilinear, staggered or rotated. Pass the true source CRS to mapping calls. Select a central longitude that keeps the study region continuous. Reorder data and coordinates together when changing longitude conventions. Add a cyclic edge only to a genuinely periodic global field.
- Align velocity components at the same locations according to the model grid and wet mask. Rotate grid-aligned vectors into the source coordinate basis required by the plotting method. Plot speed as the magnitude and label signed components separately. A quiver key must share the arrows' scale and units. Check one known eastward or northward vector after projection. [Cartopy vector transformation](https://cartopy.readthedocs.io/stable/reference/generated/cartopy.vector_transform.vector_scalar_to_grid.html)
- Choose a sequential scale for speed, bathymetric depth, salinity or temperature over an ordered range. Use a diverging scale centered on the declared reference for signed anomalies; use a cyclic palette for direction. State the sign of velocity components. Separate land, missing water cells and valid zero values. Label clipped endpoints or show extensions on the colorbar. [cmocean palette guide](https://matplotlib.org/cmocean/)

## Sections, profiles and water masses

- Use monotonically increasing along-track distance for folded or oblique sections. Compute distance from the actual track. Label the origin and direction, mark the stations, and pair repeat sections on a common track only when the alignment has been established.
- Label depth in meters (positive downward in the display) or sea pressure in dbar. Read the source convention for negative height. Use location-aware conversions when required. Clip all interpolated fields and contours below the bottom. Preserve large station gaps or unsupported extrapolations as gaps and explain any interpolator and support limit.
- Read the variable's full definition. Practical Salinity on PSS-78 is dimensionless. Absolute Salinity is in g kg⁻¹. In situ temperature, potential temperature at a stated reference pressure and Conservative Temperature can all be in degrees Celsius. A unit alone cannot identify the variable.
- To plot a TEOS-10 water-mass diagram from measured Practical Salinity, sea pressure, longitude, latitude and in situ temperature, compute `SA = gsw.SA_from_SP(SP, p, lon, lat)`, then `CT = gsw.CT_from_t(SA, t, p)`. For contours on an SA–CT grid evaluate `gsw.sigma0(SA_grid, CT_grid)` and label the anomaly in kg m⁻³, referenced to 0 dbar. Keep the observed convention when inputs required for a conversion are unavailable. [Salinity conversion](https://www.teos-10.org/pubs/gsw/html/gsw_SA_from_SP.html) · [Temperature conversion](https://www.teos-10.org/pubs/gsw/html/gsw_CT_from_t.html) · [Potential density anomaly](https://www.teos-10.org/pubs/gsw/v3_06/html/gsw_sigma0.html)
- With Argo, select raw or adjusted variables using the parameter/data mode. Apply each variable's matching QC flag according to product guidance and record accepted flags. Keep cast, cycle, position and time attached to each sample. Preserve one tracer's valid sample when another tracer is missing. [Argo profile guide](https://argo.ucsd.edu/data/how-to-use-argo-files/)

## Time, anomalies and confidence

- Use the product's calendar, time bounds and averaging windows. Set a common baseline for comparisons or label the distinct baselines explicitly. For area means, use cell areas or an appropriate latitude weighting on regular geographic grids and report changing coverage.
- Distinguish signed anomalies from their absolute underlying quantities. Place a visible zero or reference line where it has a physical meaning. Preserve gaps in the time series; never silently join years across missing seasons.
- Describe what a band represents (e.g., an across-station percentile range or a confidence interval). Define the sample unit, number and method. For a trend test, address serial correlation where relevant, state the threshold and decode any hatching in the caption. Overlapping seasonal means are not independent replicates.
