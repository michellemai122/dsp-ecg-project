"""Detect heart beats and estimate rate from an ECG."""

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

BAND_LOW_HZ = 5.0
BAND_HIGH_HZ = 15.0
SMOOTH_S = 0.15
MIN_DISTANCE_S = 0.3
HEIGHT_FACTOR = 0.3


def detect_beats(x: np.ndarray, fs: int) -> np.ndarray:
    """Return sample indices of detected beats."""
    sos = butter(
        2,
        [BAND_LOW_HZ, BAND_HIGH_HZ],
        btype="bandpass",
        fs=fs,
        output="sos",
    )
    filtered = sosfiltfilt(sos, x)
    deriv = np.diff(filtered, prepend=0.0)
    win = max(1, int(round(SMOOTH_S * fs)))
    smoothed = np.convolve(deriv ** 2, np.ones(win) / win, mode="same")
    height = HEIGHT_FACTOR * np.percentile(smoothed, 99)
    peaks, _props = find_peaks(
        smoothed, distance=MIN_DISTANCE_S * fs, height=height
    )
    return peaks


def estimate_bpm(x: np.ndarray, fs: int) -> float:
    """Return beats per minute from the median gap, or NaN if too few beats."""
    beats = detect_beats(x, fs)
    if len(beats) < 2:
        return float(np.nan)
    gaps_s = np.diff(beats) / fs
    return float(60.0 / np.median(gaps_s))
