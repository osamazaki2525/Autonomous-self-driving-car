"""Load and balance the driving log used to train the steering model."""

import ntpath
from pathlib import Path

import numpy as np
import pandas as pd


def load_log(data_dir) -> pd.DataFrame:
    """Read ``driving_log.csv`` (image path, steering) with images under ``IMG/``."""
    data_dir = Path(data_dir)
    frame = pd.read_csv(
        data_dir / "driving_log.csv", header=None, usecols=[0, 1], names=["image", "steering"]
    )
    frame["steering"] = pd.to_numeric(frame["steering"], errors="coerce")
    frame = frame.dropna().reset_index(drop=True)  # also drops a header row
    frame["image"] = [
        str(data_dir / "IMG" / ntpath.basename(str(path).strip())) for path in frame["image"]
    ]
    return frame


def balance(frame, bins=5, max_per_bin=6000, seed=0) -> pd.DataFrame:
    """Cap the number of samples in each steering-angle histogram bin."""
    edges = np.histogram_bin_edges(frame["steering"], bins)
    labels = np.digitize(frame["steering"], edges[1:-1])
    rng = np.random.default_rng(seed)
    keep = []
    for label in np.unique(labels):
        rows = np.flatnonzero(labels == label)
        if len(rows) > max_per_bin:
            rows = rng.choice(rows, max_per_bin, replace=False)
        keep.extend(rows)
    return frame.iloc[np.sort(keep)].reset_index(drop=True)
