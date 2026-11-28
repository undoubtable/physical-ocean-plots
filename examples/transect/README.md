# Idealized open-ocean section

![Idealized survey line and vertical temperature section](transect.png)

**Figure caption.** (a) Thirteen hypothetical stations (circles) follow 32.5°N from A to B. Shading and labeled contours show the bottom depth of an analytical seamount in meters. (b) In situ temperature along the same line. Triangles mark the station positions, the white contour marks 12 °C, and gray marks the seafloor and its interior. Distance follows the latitude circle eastward from A. The analytical temperature field is evaluated on a fine grid independently of the stations. The bathymetry, temperatures and station positions are synthetic. The coordinates locate the example in the open Pacific.

From the repository root, run

```sh
python examples/transect/plot_transect.py --strict-font
```

The script uses NumPy, Matplotlib and the bundled style helper. It writes a 140 mm wide [PDF](transect.pdf) and a 450 dpi PNG beside the script. To use the documented serif fallback on machines without Times New Roman, omit `--strict-font`.
