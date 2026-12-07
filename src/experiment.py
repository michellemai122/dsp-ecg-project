"""Run the noise-resilience experiment and save a summary table."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from data import load_record
from detect import detect_beats
from filters import apply_filter
from noise import add_noise
from scoring import snr_improvement

RECORDS = list(range(1, 211, 10))
SNRS = [-20, -10, -5, 0, 5, 10]
KINDS = ["baseline", "powerline", "muscle"]
WINDOW_S = 10
FAIL_BPM = 5.0
CONDITIONS = {
    "none": None,
    "fir_causal": ("fir", False),
    "iir_causal": ("iir", False),
    "fir_zero": ("fir", True),
    "iir_zero": ("iir", True),
}
OUT_PATH = Path(__file__).resolve().parents[1] / "results" / "summary.csv"


def _qrs_centers(labels: pd.DataFrame) -> np.ndarray:
    qrs = labels.loc[labels["Value"].eq("QRS")]
    centers = (qrs["ROILimits_1"] + qrs["ROILimits_2"]) / 2.0
    return np.sort(centers.to_numpy(dtype=float))


def _window_bpm(points: np.ndarray, start: int, stop: int, fs: int) -> float:
    inside = points[(points >= start) & (points < stop)]
    if len(inside) < 2:
        return float("nan")
    return float(60.0 / (np.median(np.diff(inside)) / fs))


def _window_errors(
    n: int, fs: int, beats: np.ndarray, centers: np.ndarray
) -> list[float]:
    size = WINDOW_S * fs
    errors = []
    for start in range(0, n - size + 1, size):
        true = _window_bpm(centers, start, start + size, fs)
        if np.isnan(true):
            continue
        est = _window_bpm(beats, start, start + size, fs)
        errors.append(abs(est - true))
    return errors


def _test_signals(x: np.ndarray, fs: int, i: int):
    """Yield (kind, snr, noisy) for the clean signal and every noise setting."""
    yield "clean", np.nan, x
    for kind in KINDS:
        for snr in SNRS:
            yield kind, float(snr), add_noise(x, fs, kind, snr, seed=i)


def _run_record(i: int) -> list[tuple]:
    x, fs, labels = load_record(i)
    centers = _qrs_centers(labels)
    rows = []
    for kind, snr, noisy in _test_signals(x, fs, i):
        for name, spec in CONDITIONS.items():
            if spec is None:
                tested, gain = noisy, 0.0
            elif kind == "clean":
                continue
            else:
                tested = apply_filter(noisy, fs, kind, spec[0], spec[1])
                gain = snr_improvement(x, noisy, tested)
            beats = detect_beats(tested, fs).astype(float)
            for err in _window_errors(len(x), fs, beats, centers):
                rows.append((kind, snr, name, err, gain))
    return rows


def _summarize(df: pd.DataFrame) -> pd.DataFrame:
    df = df.assign(fail=df["abs_err"].isna() | (df["abs_err"] > FAIL_BPM))
    grouped = df.groupby(["kind", "snr", "condition"], dropna=False, sort=False)
    return grouped.agg(
        windows=("abs_err", "size"),
        mean_abs_err=("abs_err", "mean"),
        median_abs_err=("abs_err", "median"),
        fail_rate=("fail", "mean"),
        mean_snr_improvement=("snr_gain", "mean"),
    ).reset_index()


def main() -> None:
    rows = []
    for i in RECORDS:
        rows.extend(_run_record(i))
        print(f"record {i} done", flush=True)
    df = pd.DataFrame(
        rows, columns=["kind", "snr", "condition", "abs_err", "snr_gain"]
    )
    summary = _summarize(df)
    OUT_PATH.parent.mkdir(exist_ok=True)
    summary.to_csv(OUT_PATH, index=False, float_format="%.3f")
    print(summary.to_string(index=False, float_format=lambda v: f"{v:.3f}"))


if __name__ == "__main__":
    main()
