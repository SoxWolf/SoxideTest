#!/usr/bin/env python3
"""Makes the rain, the wind and the thunder of the demo out of noise.

Needs numpy, and ffmpeg for the .ogg files:

    python3 tools/make_sounds.py
"""

import subprocess
from pathlib import Path

import numpy as np

RATE = 44100
OUT = Path(__file__).resolve().parent.parent / "contents" / "sounds"
rng = np.random.default_rng(3)


def band(x, low, high):
    """Keep `low`..`high` Hz. The spectrum wraps, so loops have no seam."""
    f = np.maximum(np.fft.rfftfreq(x.shape[-1], 1 / RATE), 1e-3)
    keep = 1 / (1 + (low / f) ** 4) / (1 + (f / high) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * keep, x.shape[-1])


def noise(seconds):
    return rng.normal(0, 1, (2, int(seconds * RATE)))


def write(name, x, peak):
    x = x / np.abs(x).max() * peak
    data = (x.T * 32767).astype("<i2").tobytes()
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "2",
         "-i", "-", "-c:a", "libvorbis", "-q:a", "4", str(OUT / name)],
        input=data, check=True)


def rain(seconds=12):
    hiss = band(noise(seconds), 700, 9000)
    n = hiss.shape[1]
    drops = np.zeros((2, n))
    for _ in range(int(seconds * 260)):
        t = np.arange(int(0.006 * RATE)) / RATE
        tick = np.sin(2 * np.pi * rng.uniform(1500, 6000) * t) * np.exp(-t / 0.0012)
        at = (rng.integers(n) + np.arange(len(t))) % n
        side = rng.uniform(0.2, 1)
        drops[:, at] += tick * rng.exponential(1.0) * np.array([[side], [1.2 - side]])
    write("rain.ogg", hiss / hiss.std() + drops / drops.std() * 0.7, 0.8)


def wind(seconds=16):
    low = band(noise(seconds), 90, 420)
    t = np.arange(low.shape[1]) / low.shape[1] * 2 * np.pi
    swell = 0.6 + 0.25 * np.sin(2 * t) + 0.15 * np.sin(5 * t + 1)
    write("wind.ogg", low * swell, 0.8)


def thunder(name, crack):
    x = noise(7)
    t = np.arange(x.shape[1]) / RATE
    rumble = np.zeros_like(t)
    for _ in range(9):
        start = rng.uniform(0, 2.8)
        rumble += rng.uniform(0.3, 1) * np.exp(-np.maximum(t - start, 0) / 0.8) * (t > start)
    rumble = band(rumble[None, :], 0.01, 8)[0].clip(0)
    snap = np.exp(-t / 0.12) * crack
    x = band(x, 25, 160) * 4 * rumble + band(x, 200, 5000) * snap
    write(name, x * np.minimum(t / 0.004, 1) * np.clip((7 - t) / 1.5, 0, 1), 0.95)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    rain()
    wind()
    thunder("thunder_1.ogg", 2.0)
    thunder("thunder_2.ogg", 0.7)
