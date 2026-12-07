"""Add baseline, power-line, or muscle noise at a chosen SNR."""

import numpy as np
from scipy.signal import butter, sosfilt


def add_noise(
    x: np.ndarray,
    fs: int,
    kind: str,
    snr_db: float,
    seed: int = 0,
) -> np.ndarray:
    """Return x plus noise scaled so its power matches snr_db."""
    rng = np.random.default_rng(seed)
    noise = _raw_noise(len(x), fs, kind, rng)
    return x + _scaled_noise(x, noise, snr_db)


def _raw_noise(
    n: int, fs: int, kind: str, rng: np.random.Generator
) -> np.ndarray:
    t = np.arange(n, dtype=float) / fs
    if kind == "baseline":
        noise = np.zeros(n, dtype=float)
        for _ in range(3):
            freq = rng.uniform(0.05, 0.5)
            phase = rng.uniform(0.0, 2.0 * np.pi)
            amp = rng.uniform(0.5, 1.5)
            noise += amp * np.sin(2.0 * np.pi * freq * t + phase)
        return noise
    if kind == "powerline":
        phase = rng.uniform(0.0, 2.0 * np.pi)
        return np.sin(2.0 * np.pi * 60.0 * t + phase)
    if kind == "muscle":
        white = rng.standard_normal(n)
        sos = butter(4, 20.0, btype="highpass", fs=fs, output="sos")
        return sosfilt(sos, white)
    raise ValueError(f"unknown noise kind: {kind}")


def _scaled_noise(x: np.ndarray, noise: np.ndarray, snr_db: float) -> np.ndarray:
    p_s = np.mean((x - np.mean(x)) ** 2)
    centered = noise - np.mean(noise)
    p_n = np.mean(centered ** 2)
    scale = np.sqrt(p_s / (p_n * 10.0 ** (snr_db / 10.0)))
    return scale * centered
