"""Integration tests for the source-derived CViewer sequence collector."""

from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
import sys

import numpy as np
import pandas as pd

COLLECTOR_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(COLLECTOR_ROOT))

from DAM.MetaData import extract_data_cycle, segment_decode
from collect_sequences import CollectorPeriod
from preview_sequences import load_pickle


START = datetime(2024, 1, 1)


def write_fixture(project: Path) -> None:
    rows = []
    for minute in range(3 * 1440):
        timestamp = START + timedelta(minutes=minute)
        channels = [str(minute % 17), str((minute * 3) % 23)]
        fixed = [
            str(minute),
            timestamp.strftime("%d %b %y"),
            timestamp.strftime("%H:%M:%S"),
            *(["0"] * 7),
        ]
        rows.append("\t".join(fixed + channels))
    (project / "Monitor1.txt").write_text("\n".join(rows) + "\n", encoding="ascii")

    labels = pd.DataFrame(
        [
            {
                "file": "Monitor1.txt",
                "region_id": 1,
                "dead": "No",
                "genotype": "synthetic",
                "experiment_group": "test",
                "start_datetime": START.strftime("%Y-%m-%d %H:%M:%S"),
                "stop_datetime": (START + timedelta(days=3, minutes=-1)).strftime("%Y-%m-%d %H:%M:%S"),
                "periodic_pattern": True,
                "chi2_power": 0.5,
                "select_cycle": 24.0,
                "LD_days": 0,
                "segment": "",
            },
            {
                "file": "Monitor1.txt",
                "region_id": 2,
                "dead": "No",
                "genotype": "synthetic",
                "experiment_group": "test",
                "start_datetime": START.strftime("%Y-%m-%d %H:%M:%S"),
                "stop_datetime": (START + timedelta(days=3, minutes=-1)).strftime("%Y-%m-%d %H:%M:%S"),
                "periodic_pattern": True,
                "chi2_power": 0.5,
                "select_cycle": 24.0,
                "LD_days": 0,
                "segment": "1|24.0|0-1;0|23.0|3-4",
            },
        ]
    )
    labels.to_csv(project / "cycledata.csv", index=True)
    (project / "metadata.xlsx").write_bytes(b"placeholder")


class SourceSegmentTests(unittest.TestCase):
    def test_source_segment_decoder(self):
        parsed = segment_decode("1|24.0|0-2;0|23.5|4-6")
        self.assertEqual(len(parsed), 2)
        self.assertTrue(parsed[0]["p"])
        self.assertEqual(parsed[0]["r"], [0, 2])
        self.assertFalse(parsed[1]["p"])


class SourceCollectorTests(unittest.TestCase):
    def test_extract_data_cycle_preserves_historical_shape(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            write_fixture(project)
            periodic, non_periodic = extract_data_cycle(
                dir_path=str(project),
                table_name="cycledata.csv",
                exclude_dead=True,
                len_min=2880,
            )
            self.assertGreater(len(periodic), 0)
            self.assertGreater(len(non_periodic), 0)
            self.assertIsInstance(periodic[0][0], np.ndarray)
            self.assertEqual(periodic[0][0].shape, (4320,))
            self.assertTrue(any(item[0].shape == (2880,) for item in periodic))
            self.assertEqual(len(periodic[0][1]), 4)

    def test_original_collector_extract_save(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            write_fixture(project)
            collector = CollectorPeriod(dir_path=str(project))
            collector.extract_save()
            output_dir = next(project.glob("SUN_LABELED_DATA_PERIOD-*"))
            periodic = pd.read_pickle(output_dir / "Periodic.pkl")
            non_periodic = pd.read_pickle(output_dir / "Non-Periodic.pkl")
            self.assertGreater(len(periodic), 0)
            self.assertGreater(len(non_periodic), 0)
            self.assertIsInstance(periodic, list)
            self.assertEqual(len(load_pickle(output_dir / "Periodic.pkl")), len(periodic))


if __name__ == "__main__":
    unittest.main()

