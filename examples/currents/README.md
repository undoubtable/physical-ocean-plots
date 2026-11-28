# Sea surface height and geostrophic currents

![A clockwise current around a positive height anomaly west of a counterclockwise current around a negative anomaly. Flow between the centers is southward.](currents.png)

**Example prompt**

> Draw a Northern Hemisphere eddy pair. Overlay the surface geostrophic velocity on sea surface height anomaly, use the same physical scale in the eastward and northward directions, and include a reference arrow.

**Figure caption.** Idealized surface geostrophic circulation on a local tangent plane centered at 34°N, 150°W. Shading gives sea surface height relative to the prescribed flat background. Contours are spaced at 5 cm from ±5 to ±15 cm. Arrows show eastward and northward velocity at 20 km intervals for speeds of at least 0.05 m s⁻¹. The western positive anomaly rotates clockwise and the eastern negative anomaly counterclockwise. Between them, the current flows southward at about 0.45 m s⁻¹.

## Analytical input

Each height anomaly is a circular Gaussian with amplitude +0.20 m or −0.20 m and standard deviation 42 km. The two centers are offset from the map origin by (−70, +14) km and (+70, −14) km, respectively. The field is the sum of these Gaussians. With eastward distance $x$, northward distance $y$ and height $\eta$ in meters, the code evaluates the gradients analytically:

$$
u_g = -\frac{g}{f}\frac{\partial\eta}{\partial y},
\qquad
v_g = \frac{g}{f}\frac{\partial\eta}{\partial x}.
$$

The example uses constant gravity (9.81 m s⁻²), an $f$-plane at 34°N, and a 1 km grid. Longitude and latitude labels use a local metric approximation at the central latitude. Background and ageostrophic flows are zero by construction. [Geostrophic balance and altimetry, AVISO](https://www.aviso.altimetry.fr/fileadmin/documents/kiosque/education/Rose_cours2_2008.pdf)

## Reproduce the map

Run from the repository root:

```sh
python examples/currents/plot_currents.py --strict-font
```

The [script](plot_currents.py) generates the full height and velocity fields offline, then writes a 140 mm [PDF](currents.pdf) and a [PNG](currents.png). Strict mode requires Times New Roman.
