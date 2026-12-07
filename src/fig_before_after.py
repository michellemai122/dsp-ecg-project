"""Plot a short ECG with muscle noise before and after each causal filter."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from data import load_record
from filters import apply_filter
from noise import add_noise
from scoring import snr_db

ROOT = Path(__file__).resolve().parents[1]
RECORD = 1
SNR_DB = 0.0
START_S = 10.0
LENGTH_S = 5.0


def main():
    x, fs, _ = load_record(RECORD)
    noisy = add_noise(x, fs, "muscle", SNR_DB, seed=RECORD)
    fir = apply_filter(noisy, fs, "muscle", "fir", False)
    iir = apply_filter(noisy, fs, "muscle", "iir", False)
    panels = [
        ("Noisy (muscle noise, 0 dB)", noisy),
        ("After causal FIR low-pass", fir),
        ("After causal IIR low-pass", iir),
    ]
    sl = slice(int(START_S * fs), int((START_S + LENGTH_S) * fs))
    t = np.arange(len(x))[sl] / fs
    fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True, sharey=True)
    for ax, (title, sig) in zip(axes, panels):
        ax.plot(t, x[sl], color="lightgray", lw=2.5, label="Clean ECG")
        ax.plot(t, sig[sl], color="tab:blue", lw=0.9, label=title)
        ax.set_title(f"{title}: SNR {snr_db(x, sig):.1f} dB", fontsize=10)
        ax.set_ylabel("Amplitude")
        ax.grid(True, alpha=0.3)
    axes[0].legend(loc="upper right", fontsize=8)
    axes[-1].set_xlabel("Time (s)")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "before_after_example.png", dpi=200)


if __name__ == "__main__":
    main()