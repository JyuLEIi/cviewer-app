<p align="right">
  <a href="DATA_FORMAT.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="DATA_FORMAT.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# Data Format

## 1. Project Folder

A project is a directory containing one metadata workbook and one or more DAM
text files:

```text
my-project/
  metadata.xlsx
  Monitor1.txt
  Monitor2.txt
  cycledata.csv        # optional; created or updated by CViewer
```

File names are matched by the `file` field in the metadata sheet. The workbook
and sheet names can be changed in **Project setup**.

## 2. Metadata Workbook

The default workbook is `metadata.xlsx` and the default sheet is `metadata`.
The sheet must contain these columns in this order:

| Position | Column | Expected value |
|---:|---|---|
| 1 | `file` | DAM text file name, for example `Monitor1.txt` |
| 2 | `region_id` | Integer DAM region/channel number |
| 3 | `dead` | `Yes` or another value; `Yes` can be filtered |
| 4 | `genotype` | Display/grouping label |
| 5 | `experiment_group` | Experimental grouping label |
| 6 | `start_datetime` | `YYYY-MM-DD HH:MM:SS` |
| 7 | `stop_datetime` | `YYYY-MM-DD HH:MM:SS` or `YYYY-MM-DD` |
| 8 | `sex` | Display metadata |
| 9 | `temperature` | Display metadata |
| 10 | `rearing` | Display metadata |
| 11 | `DD_start` | Display metadata |
| 12 | `LD_days` | Number of LD days before the analyzed dark period |

Rows with the same `file`, `genotype`, and `experiment_group` are displayed as
one group. `region_id` values for that group are paged in groups of 20.

## 3. DAM Text File

The file is tab-separated, has one row per minute, and contains at least 10
fixed columns followed by activity channels. The reader uses the first three
columns as the row identifier, date, and time:

| 1-based column | Interpretation |
|---:|---|
| 1 | Row/record identifier |
| 2 | Date, `DD Mon YY`, for example `01 Jan 24` |
| 3 | Time, `HH:MM:SS` |
| 4-10 | Fixed DAM metadata columns copied through extraction |
| 11 onward | Activity channel 1, channel 2, and so on |

For metadata region ID `r`, CViewer reads 1-based DAM column `r + 10`. For
example, region 1 maps to column 11. Region IDs restart at 1 in every Monitor
file. The synthetic files declare 32 activity channels in each of two Monitor
files, and the metadata selects all 64 traces.

The expected cadence is one row per minute. When timestamp gaps exceed 110
seconds, CViewer inserts aligned placeholder rows so the day/time axis remains
regular. Placeholder readings are not imputed; use complete data for a
periodogram and annotation run.

## 4. Time Alignment

For each metadata row, extraction starts at `start_datetime`. If
`LD_days` is nonzero, that many days are skipped before the analyzed window.
The window length comes from `time_shifting` in the configuration.

The day phase is normalized to the midnight preceding the declared start
time. The analyzer then works on minute-level activity values. The default
periodogram bins six consecutive minutes before constructing test cycles.

## 5. Expected Output

`cycledata.csv` preserves the 12 metadata fields and adds:

| Column | Meaning |
|---|---|
| `periodic_pattern` | Manual `True`, `False`, or blank/unknown status |
| `chi2_power` | Fraction of total periodogram power above the configured threshold |
| `chi2_cycle` | Cycle with maximum `Qp` |
| `max_Qp` | Maximum chi-square periodogram statistic |
| `P_value` | Maximum-cycle significance as `-log10(P)` |
| `select_cycle` | Manually selected cycle |
| `select_Qp` | `Qp` at the selected cycle |
| `select_P` | Significance at the selected cycle as `-log10(P)` |
| `segment` | Optional semicolon-separated segment annotations |

An example output is available at
`examples/expected/cycledata.csv`.

`examples/cycledata.csv` is the ready-to-open demonstration project table. It
contains a few synthetic Segment strings so the highlight feature can be tried
without first creating annotations.

## 6. Segment Format

One Segment record is:

```text
operate|cycle|start_row-end_row
```

`operate=1` means Adopt and `operate=0` means Discard. Multiple records are
joined with semicolons. Row endpoints are inclusive in the GUI. The rows refer
to the current repeated-cycle display, whose row width is based on `cycle` in
hours. They are not original DAM timestamps.

The separate demonstration collector under `tools/collector/` converts these
display rows into source-series ranges. The exact context window used after
that conversion is task-specific.

## 7. Algorithm Assumptions

The periodogram follows the Sokolove-Bushell construction. Candidate periods
are tested over the configured range, and `Qp` measures between-bin variance
relative to total variance. `P (-log10)` is computed from the chi-square
distribution with `number_of_bins - 1` degrees of freedom.

The bundled synthetic traces include 23.5 h, 24 h, and 24.5 h-period components.
They use a 09:00 experiment start and morning phase for interface and regression
testing, not for biological inference.

