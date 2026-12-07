"""Plot Welch spectra of the three noise types on record 1."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import welch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from data import load_record
from noise import add_noise

_ROOT = Path(__file__).resolve().parents[1]
KINDS = (
    ("baseline", "Baseline", 5),
    ("powerline", "Powerline", 125),
    ("muscle", "Muscle", 125),
)


def main() -> None:
    clean, fs, _labels = load_record(1)
    fig, axes = plt.subplots(3, 1, figsize=(8, 9))
    for ax, (kind, title, xmax) in zip(axes, KINDS):
        noise = add_noise(clean, fs, kind, 5) - clean
        freq, power = welch(noise, fs=fs, nperseg=2048)
        ax.plot(freq, 10 * np.log10(power))
        ax.set_xlim(0, xmax)
        ax.set_title(title)
        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Power (dB)")
    fig.tight_layout()
    fig.savefig(_ROOT / "figures" / "noise_spectra.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
