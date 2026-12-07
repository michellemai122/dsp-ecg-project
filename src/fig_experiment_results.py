"""Plot failure rate and SNR improvement against SNR for each noise type."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KINDS = ["baseline", "powerline", "muscle"]
TITLES = {"baseline": "Baseline wander", "powerline": "Powerline", "muscle": "Muscle"}
STYLES = {
    "none": ("No filter", "gray", "-"),
    "fir_causal": ("FIR, causal", "tab:blue", "-"),
    "iir_causal": ("IIR, causal", "tab:orange", "-"),
    "fir_zero": ("FIR, zero-phase", "tab:blue", "--"),
    "iir_zero": ("IIR, zero-phase", "tab:orange", "--"),
}


def main():
    df = pd.read_csv(ROOT / "results" / "summary.csv")
    clean_fail = df.loc[df["kind"] == "clean", "fail_rate"].iloc[0] * 100
    fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharex=True)
    for col, kind in enumerate(KINDS):
        sub = df[df["kind"] == kind]
        for cond, (label, color, ls) in STYLES.items():
            rows = sub[sub["condition"] == cond].sort_values("snr")
            axes[0, col].plot(
                rows["snr"], rows["fail_rate"] * 100, color=color, ls=ls,
                marker="o", ms=3, label=label,
            )
            if cond != "none":
                axes[1, col].plot(
                    rows["snr"], rows["mean_snr_improvement"], color=color,
                    ls=ls, marker="o", ms=3, label=label,
                )
        axes[0, col].axhline(clean_fail, color="k", ls=":", lw=1, label="Clean ECG")
        axes[0, col].set_title(TITLES[kind])
        axes[0, col].set_ylim(0, 55)
        axes[0, col].set_ylabel("Windows off by more than 5 BPM (%)")
        axes[1, col].set_ylabel("SNR improvement (dB)")
        axes[1, col].set_xlabel("Input SNR (dB)")
        axes[1, col].axhline(0, color="k", lw=0.5)
        for row in range(2):
            axes[row, col].grid(True, alpha=0.3)
    axes[0, 2].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "experiment_results.png", dpi=200)


if __name__ == "__main__":
    main()