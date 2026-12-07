"""Compare detected beats on record 1 with the labeled QRS."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from data import load_record
from detect import detect_beats, estimate_bpm
from scoring import bpm_error, true_bpm

MATCH_S = 0.05


def main() -> None:
    """Print rate error and how many labeled QRS the detector matches."""
    x, fs, labels = load_record(1)
    beats = detect_beats(x, fs)
    est = estimate_bpm(x, fs)
    truth = true_bpm(labels, fs, len(x))
    qrs = labels.loc[labels["Value"].eq("QRS")]
    centers = (
        qrs["ROILimits_1"].to_numpy(dtype=float)
        + qrs["ROILimits_2"].to_numpy(dtype=float)
    ) / 2.0
    tol = MATCH_S * fs
    if len(beats) and len(centers):
        near = np.abs(beats.astype(float)[:, None] - centers[None, :]) <= tol
        matched_beats = int(near.any(axis=1).sum())
        matched_qrs = int(near.any(axis=0).sum())
    else:
        matched_beats = 0
        matched_qrs = 0
    fraction = matched_qrs / len(centers)
    print(f"estimated_bpm {est:.4f}")
    print(f"true_bpm {truth:.4f}")
    print(f"bpm_error {bpm_error(est, truth):.4f}")
    print(f"detected_beats {len(beats)}")
    print(f"labeled_qrs {len(centers)}")
    print(f"matched_beats {matched_beats}")
    print(f"matched_qrs_fraction {fraction:.4f}")


if __name__ == "__main__":
    main()
