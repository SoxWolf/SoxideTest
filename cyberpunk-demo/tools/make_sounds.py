#!/usr/bin/env python3
"""Makes the music and the sounds of the district out of saws, sines and noise.
Rain and thunder come from the weather demo.

Needs numpy, and ffmpeg for the .ogg files:

    python3 tools/make_sounds.py
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

RATE = 44100
OUT = Path(__file__).resolve().parent.parent / "contents"
rng = np.random.default_rng(11)
BEAT = 60 / 92
BAR = 4 * BEAT
BARS = 16
# A minor, F, D minor, E: the root of each and the notes above it.
CHORDS = [(-12, (0, 3, 7, 10)), (-16, (0, 4, 7, 11)), (-19, (0, 3, 7, 10)), (-17, (0, 4, 7, 10))]


def seconds(n):
    return np.arange(int(round(n * RATE))) / RATE


def note(semitones):
    return 220.0 * 2 ** (semitones / 12)


def band(x, low, high, soft=0.4):
    """Keeps `low` to `high` Hz, with soft edges."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / RATE), 1e-3)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (low / f) ** (2 / soft)) / (1 + (f / high) ** (2 / soft)), len(x))


def saw(f, long, high, detune=0.0):
    """A saw out of sines, none of them above `high`."""
    t = seconds(long)
    out = np.zeros(len(t))
    for d in ((-detune, detune) if detune else (0.0,)):
        start = rng.uniform(0, 6.28)
        for k in range(1, min(40, int(high / f)) + 1):
            out += np.sin(2 * np.pi * f * (1 + d) * k * t + start * k) / k / (1 + (k * f / high * 1.6) ** 4)
    return out


def put(track, sound, at, gain=1.0):
    """What passes the end comes in again at the start: no seam."""
    i = (int(round(at * RATE)) + np.arange(len(sound))) % len(track)
    np.add.at(track, i, sound * gain)


def shape(n, attack, release):
    t = seconds(n)
    return np.minimum(t / attack, 1) * np.minimum((n - t) / release, 1).clip(0, 1)


def room(x, tail=2.2, wet=0.35):
    """The echo of a large hall, wrapped around the end of the loop."""
    n = int(tail * RATE)
    out = []
    for _ in range(2):
        echo = np.zeros(len(x))
        echo[:n] = band(rng.normal(0, 1, n), 180, 5200) * np.exp(-seconds(tail)[:n] / (tail / 5))
        echo /= np.sqrt((echo**2).sum())
        out.append(x + wet * np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(echo), len(x)))
    return np.array(out)


def pads(length):
    track = np.zeros(length)
    for bar in range(0, BARS, 2):
        root, notes = CHORDS[(bar // 2) % 4]
        for n in notes:
            put(track, saw(note(root + 12 + n), 2 * BAR + 0.6, 1500, 0.0035) * shape(2 * BAR + 0.6, 0.9, 1.2), bar * BAR, 0.16)
    return room(track, 3.0, 0.5)


def bass(length):
    track = np.zeros(length)
    for bar in range(BARS):
        root, _ = CHORDS[(bar // 2) % 4]
        for k in range(16):
            up = 12 if k % 8 in (3, 6) else 0
            opened = 420 + 900 * (0.5 - 0.5 * np.cos(2 * np.pi * (bar * 16 + k) / 128))
            long = BEAT / 4 * 0.92
            put(track, saw(note(root - 12 + up), long, opened) * np.exp(-seconds(long) / 0.13) * shape(long, 0.003, 0.02), bar * BAR + k * BEAT / 4, 0.5 if k % 4 else 0.62)
    return np.array([track, track])


def melody(length):
    track = np.zeros(length)
    lines = [[(0, 12, 3), (3, 10, 1), (4, 7, 4)], [(0, 8, 3), (3, 7, 1), (4, 3, 4)], [(0, 5, 2), (2, 8, 2), (4, 12, 3), (7, 10, 1)], [(0, 11, 5), (6, 7, 2)]]
    for k in range(BARS // 2):
        if k in (0, 1):
            continue
        for at, n, long in lines[k % 4]:
            t = seconds(long * BEAT + 0.4)
            f = note(n) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(t, 1))
            tone = np.sin(2 * np.pi * np.cumsum(f) / RATE) + 0.35 * np.sin(4 * np.pi * np.cumsum(f) / RATE) + 0.12 * np.sin(6 * np.pi * np.cumsum(f) / RATE)
            put(track, tone * shape(len(t) / RATE, 0.05, 0.4), k * 2 * BAR + at * BEAT, 0.22)
    return room(track, 3.4, 0.7)


def kick():
    t = seconds(0.42)
    return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t / 0.028)))) * np.exp(-t / 0.13)


def snare():
    t = seconds(0.5)
    return band(rng.normal(0, 1, len(t)), 900, 7000) * np.exp(-t / 0.11) * 0.9 + np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.06) * 0.5


def hat(open_=False):
    t = seconds(0.3 if open_ else 0.08)
    return band(rng.normal(0, 1, len(t)), 7000, 15000) * np.exp(-t / (0.09 if open_ else 0.018))


def drums(length, hard):
    track = np.zeros(length)
    for bar in range(BARS):
        for beat in range(4):
            at = bar * BAR + beat * BEAT
            if hard or beat % 2 == 0:
                put(track, kick(), at, 0.9)
            if beat % 2:
                put(track, snare(), at, 0.42)
            for k in range(4 if hard else 2):
                put(track, hat(k == 2), at + k * BEAT / (4 if hard else 2), 0.10 + 0.05 * (k == 2))
        if hard:
            put(track, kick(), bar * BAR + 3.5 * BEAT, 0.8)
    return room(track, 0.9, 0.16)


def hum(long=12.0):
    """Transformers, fans, far traffic."""
    n = int(long * RATE)
    t = np.arange(n) / RATE
    body = sum(np.sin(2 * np.pi * f * t + p) * g for f, p, g in ((50, 0, 0.5), (100, 1, 0.8), (150, 2, 0.25), (200, 0.4, 0.3), (400, 1.3, 0.07)))
    far = band(rng.normal(0, 1, n), 60, 420)
    out = [0.16 * body + 0.8 * np.roll(far, k * RATE) / far.std() * 0.14 for k in (0, 3)]
    return np.array(out)


def engine(long=2.0):
    """An electric motor and its tyres on a wet road; the script bends it."""
    n = int(long * RATE)
    t = np.arange(n) / RATE
    tone = sum(np.sin(2 * np.pi * f * t) * g for f, g in ((90, 0.6), (180, 0.35), (540, 0.22), (1080, 0.10), (1620, 0.05)))
    wet = band(rng.normal(0, 1, n), 900, 6500)
    return tone * 0.35 + wet / wet.std() * 0.16


def shot():
    t = seconds(0.8)
    f = 1500 * np.exp(-t / 0.05) + 110
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t / 0.10) + band(rng.normal(0, 1, len(t)), 300, 6000) * np.exp(-t / 0.05) * 0.7


def blast():
    t = seconds(3.2)
    low = band(rng.normal(0, 1, len(t)), 25, 260)
    return low / low.std() * 0.4 * np.exp(-t / 0.7) + band(rng.normal(0, 1, len(t)), 300, 5000) * np.exp(-t / 0.16) * 0.8


def write(name, x, peak=0.8):
    x = np.atleast_2d(x)
    x = x / np.abs(x).max() * peak
    path = OUT / name
    path.parent.mkdir(exist_ok=True)
    raw = path.with_suffix(".tmp.wav")
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(len(x))
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((x.T * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "4", str(path)], check=True)
    raw.unlink()


if __name__ == "__main__":
    length = int(round(BARS * BAR * RATE))
    write("music/pads.ogg", pads(length), 0.55)
    write("music/bass.ogg", bass(length), 0.6)
    write("music/melody.ogg", melody(length), 0.45)
    write("music/drums.ogg", drums(length, False), 0.7)
    write("music/drums_hard.ogg", drums(length, True), 0.8)
    write("sounds/hum.ogg", hum(), 0.4)
    write("sounds/motor.ogg", engine(), 0.6)
    write("sounds/shot.ogg", shot(), 0.8)
    write("sounds/blast.ogg", blast(), 0.95)
