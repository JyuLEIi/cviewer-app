"""Generate deterministic, fully synthetic DAM data for CViewer."""

from __future__ import annotations

import argparse
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
START = datetime(2024, 1, 1, 9, 0, 0)
DAYS = 3
MONITORS = ("Monitor1.txt", "Monitor2.txt")
REGIONS = {
    "Monitor1.txt": [(region_id, "synthetic-A", "synthetic-group-1") for region_id in range(1, 33)],
    "Monitor2.txt": [(region_id, "synthetic-B", "synthetic-group-2") for region_id in range(1, 33)],
}
CHANNELS = 32


def activity_series(region_id: int, minutes: int) -> list[int]:
    rng = random.Random(20240101 + region_id)
    peak_offset = (region_id % 5) * 4
    period = 1410 if region_id == 7 else (1470 if region_id == 22 else 1440)
    values = []
    for minute in range(minutes):
        circadian = 3.0 + 6.0 * math.cos(2 * math.pi * (minute - peak_offset) / period)
        noise = rng.uniform(0.0, 2.5)
        burst = rng.uniform(3.0, 9.0) if rng.random() < 0.025 else 0.0
        values.append(max(0, round(circadian + noise + burst)))
    return values


def write_monitor(path: Path, file_name: str) -> None:
    minute_count = DAYS * 1440
    region_rows = {region_id: activity_series(region_id, minute_count)
                   for region_id, _, _ in REGIONS[file_name]}
    lines = []
    for minute in range(minute_count):
        timestamp = START + timedelta(minutes=minute)
        date_text = f"{timestamp.day:02d} {MONTHS[timestamp.month - 1]} {timestamp.year % 100:02d}"
        time_text = timestamp.strftime("%H:%M:%S")
        channels = [region_rows.get(region_id, [0] * minute_count)[minute]
                    for region_id in range(1, CHANNELS + 1)]
        row = [str(minute + 1), date_text, time_text, "1", "0", "0", "0", "0", "0", "1"]
        row.extend(str(value) for value in channels)
        lines.append("\t".join(row))
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def write_metadata(path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "metadata"
    headers = [
        "file", "region_id", "dead", "genotype", "experiment_group",
        "start_datetime", "stop_datetime", "sex", "temperature",
        "rearing", "DD_start", "LD_days",
    ]
    sheet.append(headers)
    stop = START + timedelta(days=DAYS) - timedelta(minutes=1)
    for file_name, regions in REGIONS.items():
        for region_id, genotype, group in regions:
            sheet.append([
                file_name,
                region_id,
                "No",
                genotype,
                group,
                START.strftime("%Y-%m-%d %H:%M:%S"),
                stop.strftime("%Y-%m-%d %H:%M:%S"),
                "mixed",
                25,
                "synthetic",
                "No",
                0,
            ])

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
    for column, width in enumerate((16, 12, 10, 18, 20, 22, 22, 10, 14, 16, 12, 10), start=1):
        sheet.column_dimensions[chr(64 + column)].width = width
    sheet.freeze_panes = "A2"
    workbook.save(path)


def generate(output_dir: str | Path) -> Path:
    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    for file_name in MONITORS:
        write_monitor(output / file_name, file_name)
    write_metadata(output / "metadata.xlsx")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory in which to write the example files.",
    )
    args = parser.parse_args()
    print(generate(args.output))


if __name__ == "__main__":
    main()
