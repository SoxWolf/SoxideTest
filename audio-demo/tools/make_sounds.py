#!/usr/bin/env python3
"""Makes every sound of the demo out of sines and noise.

Needs numpy, and ffmpeg for the .ogg files. Run it from this folder's parent:

    python3 tools/make_sounds.py
"""

import subprocess
import wave
from pathlib import Path

import numpy as np

RATE = 44100
OUT = Path(__file__).resolve().parent.parent / "contents"
rng = np.random.default_rng(7)

BPM = 100
BEAT = 60 / BPM
BAR = 4 * BEAT


def seconds(n):
    return np.arange(int(round(n * RATE))) / RATE


def noise(n):
    return rng.uniform(-1, 1, int(round(n * RATE)))


def band(x, low, high, soft=0.3):
    """Keep `low`..`high` Hz, with soft edges."""
    spectrum = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / RATE), 1e-3)
    up = 1 / (1 + (low / f) ** (2 / soft))
    down = 1 / (1 + (f / high) ** (2 / soft))
    return np.fft.irfft(spectrum * up * down, len(x))


def fall(n, tau, attack=0.002):
    t = seconds(n)
    return np.minimum(t / attack, 1) * np.exp(-t / tau)


def loud(x, peak):
    return x / max(np.abs(x).max(), 1e-9) * peak


def put(track, sound, at, gain=1.0):
    """Add `sound` at `at` seconds; what passes the end comes in again at the
    start, so that the loop has no seam."""
    i = (int(round(at * RATE)) + np.arange(len(sound))) % len(track)
    np.add.at(track, i, sound * gain)


def write(name, x):
    x = np.atleast_2d(x)
    data = (np.clip(x, -1, 1).T * 32767).astype("<i2").tobytes()
    path = OUT / name
    raw = path if path.suffix == ".wav" else path.with_suffix(".tmp.wav")
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(len(x))
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    if raw != path:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-map_metadata", "-1"]
            + ["-c:a", "libvorbis", "-q:a", "4", str(path)],
            check=True,
        )
        raw.unlink()


def note(semitones_from_a3):
    return 220 * 2 ** (semitones_from_a3 / 12)


# --- Effects ---------------------------------------------------------------


def steps():
    grounds = {
        # low, high, how long, heel weight
        "grass": (900, 6000, 0.07, 0.15),
        "stone": (300, 9000, 0.018, 0.9),
        "wood": (90, 2200, 0.035, 1.0),
    }
    for ground, (low, high, tau, heel) in grounds.items():
        for i in range(4):
            toe = band(noise(0.25), low, high) * fall(0.25, tau * rng.uniform(0.8, 1.2))
            thump = np.sin(2 * np.pi * rng.uniform(70, 95) * seconds(0.25)) * fall(0.25, 0.03)
            x = loud(toe, 1) + heel * thump
            if ground == "grass":
                x += 0.6 * np.roll(x, int(0.05 * RATE))
            write(f"sfx/step_{ground}_{i + 1}.wav", loud(x, 0.5))


def drips():
    for i in range(4):
        t = seconds(0.35)
        f = rng.uniform(900, 1700)
        sweep = f * (1 + 0.5 * np.exp(-t / 0.02))
        x = np.sin(2 * np.pi * np.cumsum(sweep) / RATE) * fall(0.35, 0.05)
        write(f"sfx/drip_{i + 1}.wav", loud(x, 0.5))


def shot():
    for i in range(3):
        crack = band(noise(0.5), 700, 12000) * fall(0.5, 0.03, 0.0003)
        body = band(noise(0.5), 60, 500) * fall(0.5, 0.09, 0.001)
        write(f"sfx/shot_{i + 1}.wav", loud(loud(crack, 1) + loud(body, 0.9), 0.95))


def door():
    t = seconds(0.9)
    rumble = band(noise(0.9), 80, 900) * np.minimum(t / 0.1, 1) * np.minimum((0.9 - t) / 0.1, 1)
    rumble *= 0.7 + 0.3 * np.sin(2 * np.pi * 23 * t)
    stop = np.zeros_like(t)
    at = int(0.75 * RATE)
    hit = np.sin(2 * np.pi * 85 * seconds(0.15)) * fall(0.15, 0.04)
    stop[at : at + len(hit)] = hit[: len(stop) - at]
    write("sfx/door.wav", loud(loud(rumble, 0.4) + stop, 0.7))


def bells():
    for i, n in enumerate([0, 3, 7, 10, 12, 15]):
        t = seconds(2.5)
        x = sum(
            a * np.sin(2 * np.pi * note(n + 12) * r * t) * np.exp(-t / d)
            for r, a, d in [(1, 1, 0.9), (2.76, 0.5, 0.4), (5.4, 0.25, 0.2)]
        )
        write(f"sfx/bell_{i + 1}.wav", loud(x * np.minimum(t / 0.002, 1), 0.5))


def voice():
    """A made-up language: a buzz through the resonances of vowels."""
    vowels = [(700, 1200, 2500), (400, 2000, 2600), (300, 2300, 3000), (500, 900, 2400), (350, 700, 2400)]
    out = []
    for word in range(7):
        for syllable in range(rng.integers(2, 4)):
            n = rng.uniform(0.11, 0.2)
            t = seconds(n)
            pitch = 118 * (1 + 0.12 * np.sin(word)) * (1 - 0.15 * t / n)
            phase = np.cumsum(np.broadcast_to(pitch, t.shape)) / RATE
            buzz = 2 * (phase % 1) - 1
            shape = np.sin(np.pi * np.minimum(t / n, 1)) ** 0.5
            f = vowels[rng.integers(len(vowels))]
            x = sum(band(buzz, c * 0.88, c * 1.12, 0.12) * g for c, g in zip(f, (1, 0.7, 0.4)))
            if syllable == 0:
                hiss = band(noise(0.05), 3000, 9000) * fall(0.05, 0.02)
                out.append(loud(hiss, 0.25))
            out.append(loud(x * shape, 0.7))
        out.append(np.zeros(int(rng.uniform(0.06, 0.2) * RATE)))
    write("sfx/announcer.wav", band(np.concatenate(out), 180, 6000))


# --- Ambience --------------------------------------------------------------


def wind():
    n = 12.0
    t = seconds(n)
    sides = []
    for side in range(2):
        x = np.zeros_like(t)
        for low, high, turns, phase in [(80, 300, 2, 0), (250, 700, 3, 1.3), (500, 1400, 5, 2.1)]:
            gust = 0.55 + 0.45 * np.sin(2 * np.pi * turns * t / n + phase + side * 0.5)
            x += loud(band(noise(n), low, high), 1) * gust**2
        sides.append(x)
    write("ambience/wind.ogg", loud(np.array(sides), 0.5))


def generator():
    n = 4.0
    t = seconds(n)
    x = sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate([50, 100, 150, 200, 300, 450]))
    x = x * (0.8 + 0.2 * np.sin(2 * np.pi * 12.5 * t)) + 0.25 * loud(band(noise(n), 400, 3000), 1)
    write("ambience/generator.ogg", loud(x, 0.5))


# --- Music, all of it at 100 beats a minute --------------------------------


def pluck(n, length, tau, bright):
    t = seconds(length)
    f = note(n)
    x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * k / tau) / k**bright for k in range(1, 9))
    return x * np.minimum(t / 0.004, 1)


def pad(chords, length):
    """One bar per chord, spread over left and right, without a seam."""
    sides = [np.zeros(int(round(length * RATE))) for _ in range(2)]
    for bar, chord in enumerate(chords):
        n = BAR + 0.6
        t = seconds(n)
        shape = np.minimum(t / 0.5, 1) * np.minimum((n - t) / 0.6, 1)
        for n_ in chord:
            for side in range(2):
                detune = 1 + (0.0015 if side else -0.0015)
                f = note(n_) * detune
                x = sum(np.sin(2 * np.pi * f * k * t + k + side) / k**1.7 for k in range(1, 7))
                put(sides[side], x * shape, bar * BAR)
    return np.array(sides)


CALM = [(-12, 0, 3, 7), (-16, -4, 0, 3), (-9, 3, 7, 10), (-14, -2, 2, 5)]
DARK = [(-12, 0, 3, 7), (-12, 0, 3, 8), (-14, -2, 3, 7), (-13, -1, 2, 8)]


def calm():
    length = 4 * BAR
    write("music/calm_pad.ogg", loud(pad(CALM, length), 0.32))
    melody = np.zeros(int(round(length * RATE)))
    for beat, n in [(0, 19), (1.5, 15), (3, 14), (4, 12), (6, 15), (8, 22), (9.5, 19), (11, 17), (12, 14), (14, 17)]:
        put(melody, pluck(n, 2.0, 0.7, 1.6), beat * BEAT)
    write("music/calm_melody.ogg", loud(melody, 0.3))


def drums(hits, length):
    x = np.zeros(int(round(length * RATE)))
    kick_t = seconds(0.35)
    kick = np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-kick_t / 0.03)) / RATE) * fall(0.35, 0.1)
    snare = 0.8 * loud(band(noise(0.25), 900, 8000), 1) * fall(0.25, 0.05)
    snare += 0.5 * np.sin(2 * np.pi * 190 * seconds(0.25)) * fall(0.25, 0.05)
    hat = loud(band(noise(0.08), 6000, 15000), 1) * fall(0.08, 0.018)
    for kind, beats, gain in hits:
        for b in beats:
            put(x, {"kick": kick, "snare": snare, "hat": hat}[kind], b * BEAT, gain)
    return x


def fight():
    length = 4 * BAR
    write("music/fight_pad.ogg", loud(pad(DARK, length), 0.26))
    bass = np.zeros(int(round(length * RATE)))
    for bar, chord in enumerate(DARK):
        for eighth in range(8):
            n = chord[0] - 12 + (12 if eighth in (3, 6) else 0)
            put(bass, pluck(n, 0.28, 0.35, 1.1), (bar * 4 + eighth / 2) * BEAT)
    write("music/fight_bass.ogg", loud(bass, 0.45))
    every = lambda step, start=0: np.arange(start, 16, step)
    kicks = sorted(set(every(2)) | {b + 0.75 for b in every(4, 1)})
    x = drums([("kick", kicks, 1), ("snare", every(2, 1), 0.8), ("hat", every(0.5), 0.3)], length)
    write("music/fight_drums.ogg", loud(x, 0.6))
    lead = np.zeros(int(round(length * RATE)))
    for bar, line in enumerate([(24, 27, 24, 31), (24, 27, 24, 32), (22, 27, 22, 31), (23, 26, 23, 32)]):
        for i, n in enumerate(line):
            for half in range(2):
                put(lead, pluck(n, 0.22, 0.2, 0.9), (bar * 4 + i + half / 2) * BEAT)
    write("music/fight_lead.ogg", loud(lead, 0.3))


def fill():
    rolls = [i / 4 for i in range(8, 16)]
    x = drums([("kick", (0, 1.5), 1), ("snare", [1, *rolls], 0.8), ("hat", np.arange(0, 2, 0.5), 0.3)], BAR)
    write("music/fill.ogg", loud(x, 0.6))


def stinger():
    x = np.zeros(int(3 * RATE))
    for i, n in enumerate([12, 16, 19, 24, 28]):
        put(x, pluck(n, 2.0, 0.8, 1.4), i * BEAT / 4)
    write("music/treasure.wav", loud(x, 0.45))


def radio():
    """A tune of its own, thin like a small loudspeaker."""
    length = 8 * BEAT * 4 / 5
    x = np.zeros(int(round(length * RATE)))
    beat = length / 16
    tune = [12, 16, 19, 16, 14, 17, 21, 17, 12, 16, 19, 24, 23, 19, 14, 11]
    for i, n in enumerate(tune):
        put(x, pluck(n, 0.5, 0.3, 1.0), i * beat)
        put(x, pluck(tune[i // 4 * 4] - 12, 0.3, 0.2, 1.2), i * beat, 0.7)
    write("ambience/radio.ogg", loud(band(x, 350, 5000), 0.5))


for make in [steps, drips, shot, door, bells, voice, wind, generator, calm, fight, fill, stinger, radio]:
    make()
