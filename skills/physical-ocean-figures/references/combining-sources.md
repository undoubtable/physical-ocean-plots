# Combining observations, models and contextual layers

Ask what relationship the plot should show. Two variables may help explain one another without being measurements of the same quantity. Keep the native data, units and identifiers available after every alignment.

| Intended relationship | Example | Operation and evidence |
| --- | --- | --- |
| Context at a sample location | Bottom depth at each CTD station | Match positions to a bathymetry grid within a justified distance. Report the matched cell, offset, unmatched stations, vertical sign and bathymetric datum. Keep the sampled tracer and bottom depth on their own units and encodings. |
| Comparison on common support | Two records of SST at one buoy | Establish the temperature definition, sensor depth, location, timestamp convention and averaging interval. Compare only the aligned finite observations. Report how much of each record contributes. |
| Point versus evolving field | An Argo temperature profile versus a model | Check Argo parameter mode and paired QC flags. Select the model time and level from their coordinates, then match space using actual coordinates. Apply time, horizontal and vertical tolerances separately. Carry the actual offsets with each paired observation. |
| Two gridded fields | Sea level and surface current vectors | Check native grids, CRSs, time/depth and calendar. Align vector components and rotate them into the plotting basis. Retain each stencil's wet mask. Use a shared valid domain when calculating quantitative comparisons. |
| Several views of related phenomena | Monthly SLA and a daily wind record | Plot separate labeled panels on aligned time axes when their sampling or quantities differ. If a common aggregation answers the question, state the interval, weights and minimum within-bin coverage, then recompute the paired sample count. |

## Checks before arithmetic

- **Quantity and reference.** Confirm the measurement definition in both sources. Match absolute versus anomaly, anomaly reference period, vertical datum, direction and units. A change of length unit is a scale factor. A vertical datum change needs a datum transformation. Absolute Salinity and Practical Salinity require a thermodynamic treatment; matching column labels is insufficient.
- **Time support.** Check calendars, time zones, bounds, timestamp placement and averaging. A date label alone does not distinguish a daily mean from an instantaneous sample. Use the explicit comparison window or the intersection appropriate to the scientific question. Leave unmatched samples visible in the individual series. If comparing a short event, report how many independent samples fall within the event.
- **Spatial and vertical support.** Distinguish points, cells, area means, sensor depths, sea pressure and model layers. For an asset on a track, retain its time and location together. Match against wet cells using a tolerance supported by the product resolution and the physical feature of interest. Check boundary behavior at coasts and the antimeridian. A shared timestamp is not evidence of a shared location.
- **Regridding and aggregation.** For a continuous scalar, justify nearest-cell, bilinear or another operator from the grid and mask. For an area-integrated budget, use cell areas and an appropriate conservation method. For categorical flags use native categories. Record the target support, weights and missing-data rule. Do not interpolate through land, unsupported time windows or below the seafloor.
- **Quality and uncertainty.** Apply each source's own flags, fill values and calibration information before estimating overlap. Preserve the valid data from each source separately. Report excluded counts and inspect at least one matched and one unmatched row. Label the meaning of any spread or uncertainty band.

## Two practical stopping points

When temperature is reported as “°C” without a quantity definition, inspect the product documentation. If the definition remains unknown, label a single-source view using the documented information and request the missing definition before computing a temperature bias.

When spatial locations coincide but the target date or vertical level is unknown, use a static contextual layer if the question allows it. A residual against a time-varying model needs the missing support. If the model has a 360-day calendar, choose and document a scientifically meaningful time mapping before comparative arithmetic.

[CF metadata conventions](https://cfconventions.org/cf-conventions/cf-conventions.html) · [Argo profile guidance](https://argo.ucsd.edu/data/how-to-use-argo-files/) · [Physical oceanography conventions](ocean-conventions.md)
