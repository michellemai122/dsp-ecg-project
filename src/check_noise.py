"""Print measured SNR for record 1 and check it against each target."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from data import load_record
from noise import add_noise
from scoring import snr_db, true_bpm

KINDS = ("baseline", "powerline", "muscle")
TARGETS = (0, 5, 10)


def main() -> None:
    clean, fs, labels = load_record(1)
    rows: list[tuple[str, float, float]] = []
    for kind in KINDS:
        for target in TARGETS:
            noisy = add_noise(clean, fs, kind, target)
            rows.append((kind, float(target), snr_db(clean, noisy)))

    print(f"{'kind':<12}{'target':>10}{'measured':>12}")
    for kind, target, measured in rows:
        print(f"{kind:<12}{target:10.1f}{measured:12.4f}")
    print(f"true_bpm {true_bpm(labels, fs, len(clean)):.4f}")

    for kind, target, measured in rows:
        assert abs(measured - target) <= 0.01, (
            f"{kind} target {target} dB measured {measured:.4f} dB"
        )


if __name__ == "__main__":
    main()
