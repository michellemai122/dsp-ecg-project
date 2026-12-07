"""Print SNR before and after each filter on record 1."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from data import load_record
from filters import apply_filter
from noise import add_noise
from scoring import snr_db, snr_improvement

KINDS = ("baseline", "powerline", "muscle")
STYLES = ("fir", "iir")
SNR_DB = 5.0


def main() -> None:
    """Filter 5 dB noise on record 1 and print one row per design."""
    x, fs, _labels = load_record(1)
    print(
        f"{'kind':<12}{'style':<6}{'zero_phase':>12}"
        f"{'snr_before':>12}{'snr_after':>12}{'improvement':>14}"
    )
    for kind in KINDS:
        noisy = add_noise(x, fs, kind, SNR_DB)
        before = snr_db(x, noisy)
        for style in STYLES:
            for zero_phase in (False, True):
                filtered = apply_filter(noisy, fs, kind, style, zero_phase)
                after = snr_db(x, filtered)
                gain = snr_improvement(x, noisy, filtered)
                print(
                    f"{kind:<12}{style:<6}{str(zero_phase):>12}"
                    f"{before:12.2f}{after:12.2f}{gain:14.2f}"
                )


if __name__ == "__main__":
    main()
