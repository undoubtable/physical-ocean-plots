"""Exercise the skill helpers on unfamiliar inputs and an observed Argo station."""

import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import xarray as xr


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents" / "skills" / "physical-ocean-plots" / "scripts"


class AdaptiveWorkflows(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def run_tool(self, script, *args, expect=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPTS / script), *args],
            cwd=self.work, capture_output=True, text=True, encoding="utf-8", timeout=90,
        )
        self.assertEqual(result.returncode, expect, result.stderr)
        return result

    def write_grid(self):
        values = np.arange(12, dtype=float).reshape(2, 2, 3) - 4
        values[0, 0, 1] = np.nan
        grid = xr.Dataset(coords={
            "level7": ("level7", [2, 40], {"standard_name": "depth", "units": "m", "positive": "down"}),
            "yy": ("yy", [5, 6], {"standard_name": "latitude", "units": "degrees_north"}),
            "xx": ("xx", [178, 180, -178], {"standard_name": "longitude", "units": "degrees_east"}),
        })
        grid["sensor_q"] = (("level7", "yy", "xx"), values,
                            {"long_name": "Temperature anomaly", "units": "degC"})
        grid["bottom"] = (("yy", "xx"), [[12, np.nan, 31], [33, 42, 41]], {"units": "m"})
        grid["ocean"] = (("yy", "xx"), [[1, 1, 1], [0, 1, 1]])
        grid["run_id_value"] = (("member", "xx"), [[1, 2, 3], [2, 3, 4]], {"units": "m"})
        grid.to_netcdf(self.work / "survey.nc", engine="scipy")

    def test_anonymous_csv_does_not_imply_salinity(self):
        (self.work / "new.csv").write_text("channel_14\n34.9\n35.0\n34.8\n", encoding="utf-8")
        inventory = self.run_tool("inspect_ocean.py", "new.csv", "--sample-limit", "2")
        dataset = json.loads(inventory.stdout)["datasets"][0]
        channel = dataset["variables"]["channel_14"]
        self.assertIsNone(channel["role"])
        self.assertFalse(channel["units"])
        self.assertEqual(dataset["dimensions"]["row"], 3)
        self.assertTrue(channel["statistics"]["sampled"])

    def test_selected_grid_adapts_to_map_and_section(self):
        self.write_grid()
        for selector, layout, expected_range, finite in [
            ("level7=0", "map", [-4, 1], 5),
            ("xx=2", "section", [-2, 7], 4),
        ]:
            with self.subTest(layout=layout):
                result = self.run_tool("plot_gridded.py", "survey.nc", "--var", "sensor_q",
                                       "--isel", selector, "--out", layout)
                report = json.loads(result.stdout)
                self.assertEqual(report["layout"], layout)
                self.assertEqual(report["valid_cells"], finite)
                self.assertEqual(report["data_range"], expected_range)
                self.assertEqual(report["scale"], "diverging")
                self.assertEqual(report["limits"], [-max(map(abs, expected_range)), max(map(abs, expected_range))])
                self.assertTrue((self.work / f"{layout}.pdf").read_bytes().startswith(b"%PDF"))
                self.assertTrue((self.work / f"{layout}.png").read_bytes().startswith(b"\x89PNG"))

    def test_grids_with_unselected_or_unrecognized_dimensions_stop(self):
        self.write_grid()
        for variable in ("sensor_q", "run_id_value"):
            with self.subTest(variable=variable):
                self.run_tool("plot_gridded.py", "survey.nc", "--var", variable, "--out", "unused", expect=2)
                self.assertFalse((self.work / "unused.pdf").exists())

    def test_spatial_match_preserves_all_dateline_observations(self):
        self.write_grid()
        (self.work / "track.csv").write_text(
            "latitude_1,longitude_1\n6,-178\n5,-179.9\n5,179.2\n6,178\n8,-178\n", encoding="utf-8")
        self.run_tool("match_track_grid.py", "track.csv", "survey.nc", "--track-lat", "latitude_1",
                      "--track-lon", "longitude_1", "--var", "bottom", "--wet-mask", "ocean",
                      "--wet-value", "1", "--max-km", "20", "--context", "Static bathymetry",
                      "--output", "matched.csv")
        with (self.work / "matched.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([r["match_status"] for r in rows], [
            "matched", "missing_grid_value", "beyond_radius", "masked_cell", "outside_grid_domain",
        ])
        self.assertEqual(float(rows[0]["grid_value"]), 41)
        self.assertTrue(all(r["grid_value"] == "" for r in rows[1:]))
        self.assertEqual(float(rows[1]["grid_longitude"]), 180)
        self.assertLess(float(rows[1]["grid_distance_km"]), 12)

    def test_argo_position_against_published_seasonal_mixed_layer(self):
        # Position and date are from the delayed-mode cast in examples/water-mass.
        (self.work / "cast.csv").write_text(
            "cast,date,north,east\n5900446/001,2004-04-30,-41.731,-164.016\n", encoding="utf-8")
        with np.load(ROOT / "examples/nature-mixed-layer/seasonal_mld.npz") as source:
            lat, lon = source["latitude"], source["longitude"]
            near_lat = np.flatnonzero((lat > -43) & (lat < -40))
            near_lon = np.flatnonzero((lon > -166) & (lon < -162))
            region = xr.Dataset(coords={
                "row8": ("row8", lat[near_lat], {"standard_name": "latitude", "units": "degrees_north"}),
                "col3": ("col3", lon[near_lon], {"standard_name": "longitude", "units": "degrees_east"}),
            })
            for name in ("summer_m", "winter_m"):
                region[name] = (("row8", "col3"), source[name][np.ix_(near_lat, near_lon)], {"units": "m"})
        region.to_netcdf(self.work / "region.nc", engine="scipy")
        for season, depth_m in (("summer_m", 29.95), ("winter_m", 73.22)):
            with self.subTest(season=season):
                self.run_tool("match_track_grid.py", "cast.csv", "region.nc", "--var", season,
                              "--track-lat", "north", "--track-lon", "east", "--max-km", "35",
                              "--context", "Seasonal climatology at cast position, 1970–2018",
                              "--output", f"{season}.csv")
                with (self.work / f"{season}.csv").open(encoding="utf-8") as stream:
                    row, = csv.DictReader(stream)
                self.assertEqual(row["match_status"], "matched")
                self.assertEqual(row["cast"], "5900446/001")
                # Check published-grid extractions to within 10 m horizontally and 1 cm vertically.
                self.assertAlmostEqual(float(row["grid_distance_km"]), 18.84, delta=0.01)
                self.assertAlmostEqual(float(row["grid_value"]), depth_m, delta=0.01)

    def test_time_match_checks_support_and_uses_exact_utc_pairs(self):
        (self.work / "a.csv").write_text(
            "t,x\n2023-04-01T00:00Z,110\n2023-04-01T01:00Z,122\n2023-04-01T02:00Z,140\n",
            encoding="utf-8")
        (self.work / "b.csv").write_text(
            "t,x\n2023-04-01T02:00+02:00,1\n2023-04-01T04:00+02:00,1.25\n2023-04-01T05:00+02:00,1.30\n",
            encoding="utf-8")
        common = dict(time="t", value="x", quantity="Sea level", domain="Station K",
                      support="Instantaneous", reference="Tide gauge datum")
        manifest = {"left": dict(common, path="a.csv", label="Gauge", unit="cm"),
                    "right": dict(common, path="b.csv", label="Model", unit="m")}
        path = self.work / "comparison.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        self.run_tool("compare_series.py", path, "--outdir", "paired")
        metadata = json.loads((self.work / "paired/comparison.json").read_text(encoding="utf-8"))
        self.assertEqual((metadata["n_union"], metadata["n_valid_pairs"]), (4, 2))
        with (self.work / "paired/comparison.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([float(r["left_minus_right"]) if r["left_minus_right"] else None for r in rows],
                         [10, None, 15, None])
        manifest["right"]["support"] = "Daily mean"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        self.run_tool("compare_series.py", path, "--outdir", "incompatible", expect=2)
        self.assertFalse((self.work / "incompatible/comparison.csv").exists())


if __name__ == "__main__":
    unittest.main()
