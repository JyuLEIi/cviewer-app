<p align="right">
  <a href="INSTALLATION.md"><kbd>English</kbd></a>
  &nbsp;|&nbsp;
  <a href="INSTALLATION.zh-CN.md"><kbd>简体中文</kbd></a>
</p>

# Manual Installation and First Run

This guide is for users who are new to Python, Anaconda, PyCharm, or the command
line. The examples use Windows.

## 1. Prerequisites

CViewer is Python source code rather than a standalone executable. It requires:

1. a Python interpreter;
2. PyQt6, NumPy, pandas, SciPy, and the other declared dependencies;
3. the CViewer source, QSS, and icon files;
4. a project directory containing DAM data and metadata.

Anaconda manages Python versions and isolated software environments so different
projects do not overwrite each other's dependencies.

## 2. Install Anaconda

1. Download the Windows 64-bit Anaconda installer from the official site.
2. Install with the default options.
3. Open **Anaconda Prompt** from the Start menu.
4. Check Conda:

   ```powershell
   conda --version
   ```

If a version is printed, Conda is ready. If PowerShell cannot find `conda`, use
**Anaconda Prompt** instead of changing system PATH variables.

## 3. Locate CViewer

Assume the project is at:

```text
D:\path\to\CViewer
```

Change directory in Anaconda Prompt:

```powershell
cd /d D:\path\to\CViewer
dir
```

- `cd` changes the current directory;
- `/d` allows a drive change on Windows;
- `dir` lists files so you can verify the location.

The directory should contain:

```text
README.md
requirements.txt
src\
assets\
examples\
```

## 4. Create an Isolated Environment

```powershell
conda create -n cviewer python=3.12 -c conda-forge
```

- `create` creates an environment;
- `-n cviewer` names it `cviewer`;
- `python=3.12` selects Python 3.12;
- `-c conda-forge` uses the conda-forge channel.

Confirm with `y`, then activate it:

```powershell
conda activate cviewer
```

Verify the active Python:

```powershell
python --version
where python
```

The first `where python` result should belong to the `cviewer` environment.

## 5. Install Dependencies

Upgrade pip inside the active environment:

```powershell
python -m pip install --upgrade pip
```

Install the declared dependencies:

```powershell
python -m pip install -r requirements.txt
```

- `-m pip` uses the active environment's pip;
- `install` installs packages;
- `-r requirements.txt` reads the project dependency list.

Check package consistency:

```powershell
python -m pip check
```

The normal result is:

```text
No broken requirements found.
```

## 6. Run the Example

From the CViewer root:

```powershell
python src\cviewer.py
```

`python` runs the active interpreter and `src\cviewer.py` is the GUI entry point.
Do not double-click the file in Explorer, because that may use a different Python
environment.

In the GUI:

1. choose **File > Open project**;
2. select the repository's `examples` folder;
3. the example contains two Monitors with 32 Regions each, so the first page has
   20 traces and the second has 12;
4. use **Txt name** to change Monitor group;
5. use **Region group** to change page;
6. right-click a plot widget and choose **Detailed info** or **Adjust cycle**;
7. the example `cycledata.csv` contains synthetic Segment records for testing
   highlight;
8. use **File > Save** to write annotations.

## 7. Use a Custom Project

Create:

```text
my-experiment\
  Monitor1.txt
  Monitor2.txt
  metadata.xlsx
```

Then open `my-experiment` with **File > Open project**.

The default workbook is `metadata.xlsx` and the default sheet is `metadata`. If
the experiment template differs, use **File > Project setup** to configure:

- **Time shifting (day)**: maximum number of days to load and display;
- **Xlsx name**: metadata workbook file name;
- **Sheet name**: metadata sheet name;
- **Language**: interface language setting.

Choose **Submit** to save the settings.

See [DATA_FORMAT.md](DATA_FORMAT.md) for metadata and DAM field requirements.

## 8. Configuration File Location

CViewer stores persistent settings at:

```text
CViewer\config.local.json
```

It is in the repository root, not `src\`. The application computes the root from
the source file location, so command-line and PyCharm launches use the same
configuration regardless of the terminal working directory.

The file is ignored by Git. It stores the most recently opened project, CSV path,
CSP settings, and double-plot settings. Deleting it resets the application to
default settings.

If PyCharm does not restore the settings, verify that the run target is:

```text
D:\path\to\CViewer\src\cviewer.py
```

## 9. Common Problems

### 9.1 `conda` is not recognized

Use **Anaconda Prompt** from the Start menu rather than editing system PATH.

### 9.2 PyQt6 imports, but no window appears

Use a desktop session. Headless terminals can run offscreen tests but cannot
provide the normal interactive GUI.

### 9.3 Metadata workbook or sheet is missing

Check the workbook and sheet names in **File > Project setup**, and confirm that
both files are in the selected project directory.

### 9.4 Dependencies were changed and the application fails

Activate the environment again and run:

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

## 10. Agent Setup Prompt

Use [INSTALLATION_AGENT_PROMPT.en.txt](INSTALLATION_AGENT_PROMPT.en.txt). The
prompt asks an Agent to inspect existing environments, avoid destructive changes,
install and verify dependencies, launch the GUI, run tests, and avoid Git
operations.

If the Agent has no desktop access, it should complete installation, unit tests,
and offscreen tests and clearly report that the interactive window was not
manually inspected.

