"""Command-line browser for trusted CViewer pickle files.

The interaction follows the existing `RhythmicViewer.py` / `pkl_plot_show.py`
workflow: optionally choose a file with tkinter, print a summary, show one
series in matplotlib, then accept n/p/index/q commands from the terminal.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import matplotlib
import numpy as np
import pandas as pd


matplotlib.use("TkAgg")
import matplotlib.pyplot as plt  # noqa: E402


def select_pickle() -> Path:
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(
        title="Select a CViewer pickle file",
        initialdir=str(Path.cwd()),
        filetypes=(("Pickle files", "*.pkl"), ("All files", "*.*")),
    )
    root.destroy()
    if not path:
        raise SystemExit("No pickle file selected.")
    return Path(path)


def load_pickle(path: Path) -> list:
    # Pickle can execute code while loading. Only open trusted local output.
    value = pd.read_pickle(path)
    if not isinstance(value, list):
        raise ValueError(f"{path} does not contain a Python list")
    return value


def plot_item(data: list, index: int) -> None:
    series, info = data[index][:2]
    cycle = data[index][2] if len(data[index]) > 2 else None
    values = np.asarray(series)
    fig, ax = plt.subplots(figsize=(14, 4), constrained_layout=True)
    ax.plot(np.arange(values.shape[0]), values, color="black", linewidth=1)
    ax.set_xlim(0, max(1, values.shape[0] - 1))
    ax.set_xlabel("Time (min)")
    ax.set_ylabel("Activity")
    cycle_text = f" | Cycle={cycle} h" if cycle is not None else ""
    ax.set_title(f"Index={index} | len={values.shape[0]}{cycle_text}\n{info}")
    ax.grid(alpha=0.2)
    plt.show()


def browser(data: list, current_id: int) -> None:
    print(f"There are {len(data)} series in this file.")
    plot_item(data, current_id)
    while True:
        print(
            f"Current series id: {current_id}. "
            "Input n for next, p for previous, an integer for a specific index, or q to quit."
        )
        command = input("Input and press Enter: ").strip().lower()
        if command == "q":
            break
        if command == "n":
            current_id += 1
        elif command == "p":
            current_id -= 1
        else:
            try:
                current_id = int(command)
            except ValueError:
                print(f"Invalid input: {command}")
                continue
        current_id = min(max(current_id, 0), len(data) - 1)
        plot_item(data, current_id)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pickle_file", nargs="?", type=Path, help="Periodic.pkl or Non-Periodic.pkl")
    parser.add_argument("--index", type=int, default=0, help="Initial series index.")
    args = parser.parse_args()

    path = args.pickle_file or select_pickle()
    data = load_pickle(path)
    if not data:
        raise SystemExit(f"{path} contains an empty list.")
    index = min(max(args.index, 0), len(data) - 1)
    print(f"Read: {path}")
    browser(data, index)


if __name__ == "__main__":
    main()

