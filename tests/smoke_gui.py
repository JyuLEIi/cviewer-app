"""Run a synthetic end-to-end CViewer annotation workflow."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pandas as pd
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--offscreen", action="store_true", help="Use Qt's offscreen platform.")
parser.add_argument("--screenshot", type=Path, help="Write a screenshot of the main window.")
parser.add_argument("--expected", type=Path, help="Copy the generated CSV to this path.")
args, qt_args = parser.parse_known_args()

if args.offscreen:
    os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtGui import QIcon  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from cviewer import ASSETS_DIR, MainWindowENMul  # noqa: E402
from examples.generate_example_data import generate  # noqa: E402


def run() -> None:
    temporary = tempfile.TemporaryDirectory(prefix="cviewer-smoke-")
    sample_dir = generate(Path(temporary.name) / "project")
    generated_csv = sample_dir / "cycledata.csv"

    for monitor_path in sorted(sample_dir.glob("Monitor*.txt")):
        raw = pd.read_csv(monitor_path, sep="\t", header=None, dtype=str)
        assert raw.shape[1] == 42
        timestamps = pd.to_datetime(
            raw.iloc[:, 1] + " " + raw.iloc[:, 2],
            format="%d %b %y %H:%M:%S",
        )
        assert timestamps.iloc[0].strftime("%H:%M:%S") == "09:00:00"
        activity = raw.iloc[:, 10:42].apply(pd.to_numeric, errors="coerce")
        profile = activity.mean(axis=1).groupby(
            timestamps.dt.hour * 60 + timestamps.dt.minute
        ).mean()
        assert 540 <= int(np.argmax(profile.to_numpy())) < 600

    config = {
        "time_shifting": 3,
        "info_cols_num": 9,
        "xlsx_name": "metadata.xlsx",
        "sheet_name": "metadata",
        "language": "English",
        "project_path": str(sample_dir),
        "csv_path": "",
        "csp": {"test_range": [18, 32], "interval": 0.1, "threshold": 0.01},
        "double_plot": {"bin_length": 6},
        "multi_mode": {"show_cycle": 1, "default_status": 0},
    }
    config_path = sample_dir / "smoke-config.json"
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")

    app = QApplication([sys.argv[0], *qt_args])
    app.setWindowIcon(QIcon(str(ASSETS_DIR / "cvx_icon.png")))
    app.setStyleSheet((ASSETS_DIR / "cviewer-light.qss").read_text(encoding="utf-8"))

    window = MainWindowENMul(config_name=config_path)
    window.resize(1280, 720)
    app.processEvents()

    assert window.project is not None and not window.project.bad
    print(f"Loaded series: {len(window.project.rid_series)}")
    assert len(window.project.rid_series) > 0
    assert len(window.project.csp_df) > 0
    assert window.project.csp_df["cycle"].between(18, 32).all()

    page_sizes = []
    for txt_id in window.project.controller.txt_range:
        window.project.controller.txt_jump(txt_id)
        assert len(window.project.controller.rid_range) == 2
        for rid_id in window.project.controller.rid_range:
            window.project.controller.rid_jump(rid_id)
            window.project.extract_series()
            page_sizes.append(len(window.project.rid_series))
            window.project.csp(
                test_range=window.config_dict["csp"]["test_range"],
                interval=window.config_dict["csp"]["interval"],
                threshold=window.config_dict["csp"]["threshold"],
            )
            window.blocks(True)
            window.ui_update()
            window.blocks(False)
            window.project.write_info(write_select=True, empty_select=False)
    assert page_sizes == [20, 12, 20, 12]

    window.project.controller.txt_jump(0)
    window.project.controller.rid_jump(0)
    window.project.extract_series()
    window.project.csp(
        test_range=window.config_dict["csp"]["test_range"],
        interval=window.config_dict["csp"]["interval"],
        threshold=window.config_dict["csp"]["threshold"],
    )
    window.blocks(True)
    window.ui_update()
    window.blocks(False)
    window.project.write_info(write_select=True, empty_select=False)
    window.project.save_info(str(generated_csv))
    window.project.need_save = False
    app.processEvents()

    assert generated_csv.exists()
    assert generated_csv.stat().st_size > 0
    assert window.project.info_table["chi2_cycle"].notna().all()
    assert window.project.info_table["select_cycle"].notna().all()
    exported = pd.read_csv(generated_csv, index_col=0)
    assert len(exported) == 64
    assert exported["region_id"].nunique() == 32
    assert exported.groupby("file")["region_id"].nunique().eq(32).all()

    if args.screenshot:
        args.screenshot.parent.mkdir(parents=True, exist_ok=True)
        assert window.grab().save(str(args.screenshot))

    if args.expected:
        args.expected.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(generated_csv, args.expected)

    print(f"GUI workflow passed: {len(exported)} series, columns={len(exported.columns)}, output={generated_csv}")
    window.close()
    app.processEvents()

    demo_config = dict(config)
    demo_config["project_path"] = str(ROOT / "examples")
    demo_config_path = Path(temporary.name) / "demo-config.json"
    demo_config_path.write_text(json.dumps(demo_config, indent=2), encoding="utf-8")
    demo_window = MainWindowENMul(config_name=demo_config_path)
    demo_window.resize(1280, 720)
    app.processEvents()
    demo_window.adjust_win.refresh(0)
    demo_window.adjust_win.seg_recorder.lw_record.setCurrentRow(0)
    demo_window.adjust_win.seg_recorder.show_record()
    assert demo_window.adjust_win.highlight == (0, 1)
    print("Segment highlight preview passed")
    demo_window.project.need_save = False
    demo_window.close()
    app.processEvents()
    temporary.cleanup()


if __name__ == "__main__":
    run()
