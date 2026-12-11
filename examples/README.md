<p align="right">
  <a href="README.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# Synthetic CViewer Project

This directory is ready to open with **File > Open project**.

## 1. Contents

- `Monitor1.txt` and `Monitor2.txt`: standard DAM5-style files with 32
  activity channels each;
- `metadata.xlsx`: 64 synthetic region records, with Region IDs restarting at 1
  for each Monitor;
- `cycledata.csv`: demonstration annotations for all traces, including a few
  Segment strings that exercise click-to-highlight in the Adjust window;
- `expected/cycledata.csv`: reference output produced by CViewer;
- `generate_example_data.py`: deterministic synthetic input generator.

## 2. Data Notes

All data and labels are synthetic. The activity profiles start at 09:00 and
peak near 09:00. No laboratory observations are included.

`generate_example_data.py` regenerates only the input files; it does not replace
the included demonstration annotation CSV.

