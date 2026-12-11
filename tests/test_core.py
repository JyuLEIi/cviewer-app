"""Fast regression tests for configuration and periodogram helpers."""

from __future__ import annotations

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cviewer import Config, bin_series, csp  # noqa: E402


class ConfigTests(unittest.TestCase):
    def test_json_round_trip_and_default(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            config = Config(config_path)
            self.assertTrue(config_path.exists())
            self.assertFalse((Path(temp_dir) / "config.cfg").exists())

            config.config["double_plot"]["bin_length"] = 10
            config.renew()
            saved = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["double_plot"]["bin_length"], 10)

            config.to_default("double_plot")
            self.assertEqual(config.config["double_plot"]["bin_length"], 6)


class AlgorithmTests(unittest.TestCase):
    def test_bin_series_preserves_last_partial_bin_mean(self):
        values = np.array([1, 2, 3, 4, 24], dtype=float)
        np.testing.assert_allclose(bin_series(values, 3), [2.0, 14.0])

    def test_csp_recovers_synthetic_24_hour_period(self):
        minutes = np.arange(3 * 1440)
        values = np.round(5 + 5 * np.sin(2 * math.pi * minutes / 1440)).astype(float)
        result = csp(
            values,
            bin_len=6,
            test_range=(18, 32),
            interval=0.1,
            threshold=0.01,
        )
        best_cycle = float(result.loc[result["Qp"].idxmax(), "cycle"])
        self.assertAlmostEqual(best_cycle, 24.0, delta=0.11)
        self.assertEqual(result["cycle"].min(), 18.0)
        self.assertEqual(result["cycle"].max(), 32.0)


class DemoProjectTests(unittest.TestCase):
    def test_committed_demo_project_has_standard_dam_layout_and_segments(self):
        table = pd.read_csv(ROOT / "examples" / "cycledata.csv", index_col=0)
        self.assertEqual(len(table), 64)
        self.assertEqual(table.groupby("file").size().to_dict(), {
            "Monitor1.txt": 32,
            "Monitor2.txt": 32,
        })
        for _, group in table.groupby("file"):
            self.assertEqual(set(group["region_id"]), set(range(1, 33)))
        self.assertTrue(table["segment"].dropna().astype(str).str.len().gt(0).any())
        self.assertTrue(table["start_datetime"].astype(str).str.contains("09:00:00").all())


if __name__ == "__main__":
    unittest.main()
