"""Plot magnitude and group delay of the six filters."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import freqz, sosfreqz

sys.path.insert(0, str(Path(__file__).resolve().parent))

from filters import _fir_taps, _iir_sos

FS = 250
KINDS = ["baseline", "powerline", "muscle"]
TITLES = {
    "baseline": "High-pass 0.5 Hz",
    "powerline": "Notch 60 Hz",
    "muscle": "Low-pass 30 Hz",
}
XLIMS = {"baseline": (0, 5), "powerline": (40, 80), "muscle": (0, 100)}
OUT_PATH = Path(__file__).resolve().parents[1] / "figures" / "filter_responses.png"


def _delay_ms(h, f):
    """Group delay in ms from the slope of the unwrapped phase."""
    phase = np.unwrap(np.angle(h))
    delay = -np.gradient(phase, 2 * np.pi * f) * 1000
    delay[np.abs(h) < 1e-2] = np.nan
    return delay


def main():
    f = np.linspace(0.01, FS / 2, 20000)
    fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharex="col")
    for col, kind in enumerate(KINDS):
        taps = _fir_taps(FS, kind)
        sos = _iir_sos(FS, kind)
        _, h_fir = freqz(taps, worN=f, fs=FS)
        _, h_iir = sosfreqz(sos, worN=f, fs=FS)
        top, bottom = axes[0, col], axes[1, col]
        top.plot(f, 20 * np.log10(np.abs(h_fir) + 1e-12), label="FIR")
        top.plot(f, 20 * np.log10(np.abs(h_iir) + 1e-12), label="IIR")
        bottom.plot(f, _delay_ms(h_fir, f), label="FIR")
        bottom.plot(f, _delay_ms(h_iir, f), label="IIR")
        top.set_title(TITLES[kind])
        top.set_ylim(-80, 5)
        top.set_xlim(*XLIMS[kind])
        top.set_ylabel("Magnitude (dB)")
        bottom.set_ylabel("Group delay (ms)")
        bottom.set_xlabel("Frequency (Hz)")
        top.grid(True, alpha=0.3)
        bottom.grid(True, alpha=0.3)
        top.legend()
    fig.tight_layout()
    fig.savefig(OUT_PATH, dpi=200)


if __name__ == "__main__":
    main()