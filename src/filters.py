"""Remove baseline, power-line, or muscle noise with an FIR or IIR filter."""

import numpy as np
from scipy.signal import (
    butter,
    filtfilt,
    firwin,
    iirnotch,
    lfilter,
    sosfilt,
    sosfiltfilt,
    tf2sos,
)

HP_CUTOFF_HZ = 0.5
LP_CUTOFF_HZ = 30.0
NOTCH_HZ = 60.0
NOTCH_LOW_HZ = 58.0
NOTCH_HIGH_HZ = 62.0

HP_TRANSITION_HZ = 1.0
NOTCH_TRANSITION_HZ = 4.0
LP_TRANSITION_HZ = 10.0

IIR_ORDER = 4
NOTCH_Q = 30.0


def apply_filter(
    x: np.ndarray,
    fs: int,
    kind: str,
    style: str,
    zero_phase: bool,
) -> np.ndarray:
    """Filter x with the FIR or IIR design for this noise kind."""
    if style == "fir":
        taps = _fir_taps(fs, kind)
        if zero_phase:
            return filtfilt(taps, [1.0], x)
        return _drop_fir_delay(taps, x)
    if style == "iir":
        sos = _iir_sos(fs, kind)
        if zero_phase:
            return sosfiltfilt(sos, x)
        return sosfilt(sos, x)
    raise ValueError(f"unknown filter style: {style}")


def _numtaps(fs: int, transition_hz: float) -> int:
    # Hamming transition width is about 3.3 * fs / numtaps.
    n = int(np.ceil(3.3 * fs / transition_hz))
    if n % 2 == 0:
        n += 1
    return n


def _fir_taps(fs: int, kind: str) -> np.ndarray:
    if kind == "baseline":
        return firwin(
            _numtaps(fs, HP_TRANSITION_HZ),
            HP_CUTOFF_HZ,
            fs=fs,
            window="hamming",
            pass_zero=False,
        )
    if kind == "powerline":
        return firwin(
            _numtaps(fs, NOTCH_TRANSITION_HZ),
            [NOTCH_LOW_HZ, NOTCH_HIGH_HZ],
            fs=fs,
            window="hamming",
            pass_zero="bandstop",
        )
    if kind == "muscle":
        return firwin(
            _numtaps(fs, LP_TRANSITION_HZ),
            LP_CUTOFF_HZ,
            fs=fs,
            window="hamming",
        )
    raise ValueError(f"unknown noise kind: {kind}")


def _iir_sos(fs: int, kind: str) -> np.ndarray:
    if kind == "baseline":
        return butter(IIR_ORDER, HP_CUTOFF_HZ, btype="highpass", fs=fs, output="sos")
    if kind == "powerline":
        b, a = iirnotch(NOTCH_HZ, NOTCH_Q, fs=fs)
        return tf2sos(b, a)
    if kind == "muscle":
        return butter(IIR_ORDER, LP_CUTOFF_HZ, btype="lowpass", fs=fs, output="sos")
    raise ValueError(f"unknown noise kind: {kind}")


def _drop_fir_delay(taps: np.ndarray, x: np.ndarray) -> np.ndarray:
    y = lfilter(taps, [1.0], x)
    delay = (len(taps) - 1) // 2
    return np.concatenate([y[delay:], np.full(delay, y[-1])])
