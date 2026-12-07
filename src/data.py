"""Load one QT ECG record and its region labels."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

_ROOT = Path(__file__).resolve().parents[1]


def load_record(i: int) -> tuple[np.ndarray, int, pd.DataFrame]:
    """Return the 1D signal, sampling rate, and P/QRS/T labels for record i."""
    mat = loadmat(_ROOT / "data" / "QTDataset" / f"ecg{i}.mat")
    x = np.asarray(mat["ecgSignal"], dtype=float).reshape(-1)
    fs = int(np.asarray(mat["Fs"]).reshape(-1)[0])
    labels = pd.read_csv(
        _ROOT / "data" / "labels" / f"ecg{i}_labels.csv",
        usecols=["ROILimits_1", "ROILimits_2", "Value"],
    )
    return x, fs, labels
