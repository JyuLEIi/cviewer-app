<p align="right">
  <a href="README.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# CViewer

## 1. Overview

CViewer is a Python desktop application built with PyQt6 for visual analysis,
quality review, and manual annotation of Drosophila DAM and pySolo activity
recordings. It combines metadata-aware browsing, chi-square periodograms,
interactive cycle adjustment, and Segment-level labels in one annotation
workflow. The current release is designed for DAM/pySolo data; support for other
time-series sources may be added later.

This repository contains the GUI and demonstration tools for converting
annotated segments into Python list pickles and previewing them. The final
task-specific dataset format and `tf.data.Dataset` pipeline are outside this
project.

### 1.1 Requirements

Python 3.11 or newer is required. The release was tested with Python 3.12.12.

| Package | Requirement | Tested version | Purpose |
|---|---:|---:|---|
| Python | >=3.11 | 3.12.12 | Application runtime |
| PyQt6 | >=6.7,<7 | 6.10.1 | Desktop GUI |
| NumPy | >=1.26,<3 | 2.4.0 | Numerical arrays |
| pandas | >=2.2,<4 | 2.3.3 | Tables and CSV files |
| SciPy | >=1.12,<2 | 1.16.3 | Chi-square statistics |
| matplotlib | >=3.8,<4 | 3.10.8 | Preview plotting |
| openpyxl | >=3.1,<4 | 3.1.5 | Metadata workbook reading |
| pyqtgraph | >=0.13,<1 | 0.14.0 | Interactive plots |

The authoritative dependency ranges are in
[`requirements.txt`](requirements.txt).

## 2. Workflow

![CViewer workflow](docs/images/cviewer-workflow.svg)

1. **Open a data folder.** Use **File > Open project** to load the DAM files and
   experiment metadata as one project.
2. **Annotate data.** Review automatic period estimates, inspect individual
   traces, and refine periodicity, cycle, or local Segment labels.
3. **Save results.** Write the annotation table into the project folder or a
   chosen location as `cycledata.csv`.
4. **Demonstration: merge data and labels into a dataset.** Combine annotated
   segments and raw values across project folders into Python list pickles, then
   inspect the result with the command-line preview.

## 3. Annotation Decision Tree

![Annotation decision tree](docs/images/annotation-decision-tree.svg)

1. CSP automatically estimates whole-trace periodicity and cycle.
2. In the 4 × 5 overview grid, assign `Yes`, `No`, or `Unknown` to each trace.
3. When the automatic result needs review, right-click the plot widget, open
   **Adjust cycle**, and refine the cycle using the periodogram and double plot.
4. If different regions of one trace need different decisions, add Segment
   records with Adopt/Discard and a local cycle. Click a saved record to inspect
   its highlighted double-plot rows.

Adopt/Discard describes the local periodicity decision. The downstream
collection script determines how that segment becomes a training sample.

## 4. Quick Start

### 4.1 Manual Installation

For manual installation, follow the step-by-step
[installation and first-run guide](docs/INSTALLATION.md).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/cviewer.py
```

Then open `examples/` with **File > Open project**. The included
[`cycledata.csv`](examples/cycledata.csv) contains synthetic Segment labels for
testing click-to-highlight.

### 4.2 Agent-Assisted Setup

The ready-to-copy
[environment setup prompt](docs/INSTALLATION_AGENT_PROMPT.en.txt) asks an Agent
to inspect existing Conda installations, prepare an isolated environment,
install dependencies, run tests, and avoid Git operations.

## 5. Synthetic Example Project

The example contains:

- two standard DAM5-style Monitor files;
- 32 Region IDs in each Monitor;
- 64 synthetic traces;
- 3 days of one-minute samples;
- a 09:00 experiment start and morning activity phase;
- a few synthetic Segment records for testing.

Regenerate the input files with:

```powershell
python examples/generate_example_data.py
```

The generator does not replace the included demonstration `cycledata.csv`.

## 6. Project Input and Configuration

![Configuration menu](docs/images/config.png)

### 6.1 Open a Project

![File menu and project opening](docs/images/file-open_save.png)

A project is one folder containing:

```text
my-project/
  Monitor1.txt
  Monitor2.txt
  metadata.xlsx
  cycledata.csv      # optional
```

Use **File > Open project** to select the folder. File rows are matched to the
`file` field in the metadata sheet.

### 6.2 Project Setup

![Project setup](docs/images/file-project_setup.png)

Use **File > Project setup** to configure:

- maximum number of days to load;
- metadata workbook name;
- metadata sheet name;
- interface language setting.

### 6.3 Chi-Square Periodogram

![CSP settings](docs/images/config_chi2_setup.png)

Use **Config > Chi2 periodogram** to set the tested cycle range, candidate
interval, and P-value threshold. The defaults are 18-32 h, 0.1 h, and 0.01.

### 6.4 Double Plot

![Double plot settings](docs/images/config_double_plot.png)

Use **Config > Double plot** to set how many consecutive minutes are combined in
the repeated-cycle view.

### 6.5 Local Configuration File

Persistent settings are stored at:

```text
CViewer/config.local.json
```

The file is in the repository root, not `src/`. It is excluded from Git and stores
the last project path, CSV path, CSP settings, and plotting settings. Deleting
it restores the defaults.

## 7. Preliminary Review in the Main Workspace

![Txt name and Region group paging](docs/images/txt_name-region_group.png)

The main workspace provides a fast first pass over each region page.

### 7.1 Select Groups and Pages

- **Txt name** selects a metadata/file/genotype group.
- **Region group** displays up to 20 traces per page.
- **Previous** and **Next** move between region pages.

The example has 32 regions per Monitor, producing `20 + 12` pages.

### 7.2 Apply a Status

![Apply status control](docs/images/apply_status.png)

**Apply status** assigns `Yes`, `No`, or `Unknown` to every trace on the current
page. Use it for clear batch decisions, then refine individual traces.

### 7.3 Select the Display Mode

![Apply mode control](docs/images/apply_mode.png)

- `24hr.` assumes a 24-hour period.
- `Chi2` uses the estimated or manually selected cycle.

The selected mode is saved in `config.local.json`.

## 8. Adjust Cycle: Detailed Review and Labeling

![Plot widget context menu](docs/images/context-menu.png)

Right-click the **plot widget containing the graph**. The context menu opens two
auxiliary windows.

### 8.1 Detailed Info

![Detailed information window](docs/images/detailed-info.png)

**Detailed info** shows metadata, trace status, extraction settings, the
original repeated-cycle matrix, and the binned matrix used by the double plot.

### 8.2 Whole-Trace Cycle Adjustment

![Adjust cycle window](docs/images/adjust-cycle.png)

**Adjust cycle** supports detailed review of the whole trace:

- inspect the full chi-square periodogram;
- drag the cycle slider or select a manual cycle;
- compare the double plot reconstructed at that cycle;
- submit **Periodic** or **Non-periodic** for the trace.

This section changes the whole-trace cycle decision. Segment creation and
preview are covered in 8.3.

### 8.3 Create, Preview, and Adjust Segment Labels

![Segment highlight preview](docs/images/segment-preview.png)

Segment labels are created in the same **Adjust cycle** window:

#### 8.3.1 Create a Segment

1. select the start and end rows for the local region;
2. keep the cycle that should describe that region;
3. choose **Adopt** or **Discard** to append a Segment record;
4. repeat for additional regions if needed.

#### 8.3.2 Preview and Adjust Saved Labels

Single-click a saved record to restore its cycle and highlight the corresponding
double-plot rows. Double-click a record to delete it.

#### 8.3.3 Commit Segment Labels

Submit the trace with **Periodic** or **Non-periodic**. This writes the current
Segment list into the annotation table.

### 8.4 Segment Encoding

```text
operate|cycle|start_row-end_row
```

For example:

```text
1|24.0|1-2;0|23.9|2-2
```

`operate=1` means Adopt and `operate=0` means Discard. Multiple records use
semicolons. Row endpoints are inclusive in the GUI. Rows refer to the displayed
cycle pattern, not original DAM timestamps.

## 9. Save Annotations

- **File > Save** writes `cycledata.csv` into the current project folder.
- **File > Save as** chooses another path.

The table contains metadata, periodogram statistics, selected cycles,
periodicity decisions, and Segment strings. See
[`docs/DATA_FORMAT.md`](docs/DATA_FORMAT.md) for the full schema.

## 10. Demonstration Collector and Preview

### 10.1 Collect Labeled Sequences

```powershell
python tools/collector/collect_sequences.py
```

Select a root folder containing one or more CViewer projects. The script writes:

```text
SUN_LABELED_DATA_PERIOD-YYMMDD/
  Periodic.pkl
  Non-Periodic.pkl
```

```text
Periodic.pkl      -> [[series, info, cycle], ...]
Non-Periodic.pkl  -> [[series, info], ...]
```

### 10.2 Preview Pickles

```powershell
python tools/collector/preview_sequences.py Periodic.pkl --index 0
```

If the path is omitted, a tkinter file selector opens. The Matplotlib window
shows the selected series. Use `n` for next, `p` for previous, an integer to jump,
and `q` to quit.

## 11. Validation and Tests

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python tests/smoke_gui.py --offscreen
python -m unittest discover -s tools/collector/tests -p "test_*.py" -v
```

The GUI workflow test covers all 64 traces, region pagination, periodogram
calculation, annotation export, and Segment click-to-highlight.

## 12. Recommended Pre-screening

Before manual annotation, perform an automatic first pass when possible:

- remove dead animals and invalid recordings;
- flag interrupted records or large timestamp gaps;
- flag continuously high activity without clear high/low phases;
- flag traces whose periodicity or cycle is too ambiguous;
- review motion artifacts and other acquisition anomalies.

This reduces repetitive work and improves label consistency. The thresholds and
sampling criteria should be chosen for the intended dataset.

## 13. Limitations and Roadmap

Timing for the following work is not yet determined.

- The current analysis assumes one-minute sampling.
- Configurable time scales and interval units are planned, with those settings
  recorded in `cycledata.csv`.
- Timestamp gaps are aligned to a regular axis but are not imputed.
- The metadata schema and DAM column mapping are currently strict.
- Additional periodogram methods, including Lomb-Scargle, are planned for
  evaluation.
- Segment rows depend on the current double-plot window and selected cycle.
- Packaged Windows executable release is planned.

## 14. Acknowledgement

DAM testing support was provided by the
[Brain Function and Disease Center (CBFD), Hubei University](https://cbfd.hubu.edu.cn/index.htm).
All example recordings and labels are synthetic.

## 15. License

CViewer is distributed under `GPL-3.0-only`.

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

