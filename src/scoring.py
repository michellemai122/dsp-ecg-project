"""SNR and heart-rate scores for a clean ECG and its labels."""

import numpy as np
import pandas as pd


def snr_db(clean: np.ndarray, x: np.ndarray) -> float:
    """SNR of x against clean, in decibels, after removing both means."""
    clean_c = clean - np.mean(clean)
    p_s = np.mean(clean_c ** 2)
    p_e = np.mean(((x - np.mean(x)) - clean_c) ** 2)
    return float(10.0 * np.log10(p_s / p_e))


def snr_improvement(
    clean: np.ndarray, noisy: np.ndarray, denoised: np.ndarray
) -> float:
    """Decibels gained by denoised relative to noisy."""
    return snr_db(clean, denoised) - snr_db(clean, noisy)


def true_bpm(labels: pd.DataFrame, fs: int, n_samples: int) -> float:
    """Heart rate from the median gap between QRS centers, in beats per minute."""
    qrs = labels.loc[labels["Value"].eq("QRS")]
    start = qrs["ROILimits_1"].to_numpy(dtype=float)
    stop = qrs["ROILimits_2"].to_numpy(dtype=float)
    inside = (start >= 0) & (stop <= n_samples)
    times = np.sort((start[inside] + stop[inside]) / 2.0 / fs)
    return float(60.0 / np.median(np.diff(times)))


def bpm_error(est_bpm: float, true_bpm: float) -> float:
    """Absolute difference between an estimated rate and the true rate."""
    return abs(est_bpm - true_bpm)
