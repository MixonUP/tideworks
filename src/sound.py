"""Original procedural stereo score and Foley for the 13-second walk. Requires NumPy and SciPy."""

import json
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[1]
RATE = 48000
DURATION = 13
SEED = 717
rng = np.random.default_rng(SEED)
t = np.arange(RATE * DURATION) / RATE
out = np.zeros((len(t), 2))


def noise(n, low, high):
    sos = butter(3, [low, high], btype="bandpass", fs=RATE, output="sos")
    sig = sosfilt(sos, rng.normal(size=n))
    return sig / max(np.std(sig), 1e-8)


def place(sig, at, pan, level, echoes=False):
    """Equal-power placement with two short reflections off the opposite quay."""
    for delay, gain, position in [(0, 1, pan)] + (
        [(0.058, 0.16, -pan * 0.73), (0.141, 0.08, -pan * 0.4)] if echoes else []
    ):
        i = round((at + delay) * RATE)
        if i >= len(out):
            continue
        n = min(len(sig), len(out) - i)
        theta = (position + 1) * np.pi / 4
        out[i : i + n] += sig[:n, None] * np.array([np.cos(theta), np.sin(theta)]) * level * gain


def modal(seconds, freqs, decays, amps, attack=0.006):
    q = np.arange(round(seconds * RATE)) / RATE
    s = np.zeros_like(q)
    for hz, decay, gain in zip(freqs, decays, amps):
        s += gain * np.exp(-q / decay) * np.sin(2 * np.pi * hz * q)
    return s * (1 - np.exp(-q / attack))


# Wind across the left bank; quiet surf and the rushing lock gate on the right.
for pan in (-0.87, 0.78):
    gust = 0.60 + 0.25 * np.sin(t * 0.81 + pan) + 0.15 * np.sin(t * 1.83 - pan)
    place(noise(len(t), 85, 1450) * gust, 0, pan, 0.037)
surge = (0.32 + 0.68 * np.square(np.sin(t * 1.21 + 0.4))) * (0.4 + 0.56 * t / DURATION)
place(noise(len(t), 430, 5160) * surge, 0, 0.68, 0.069)
place(noise(len(t), 39, 155) * (0.65 + 0.35 * np.sin(t * 1.21)), 0, 0.52, 0.039)

# Footfalls correspond to the vertical minima of the walking camera, one per cycle.
for i, at in enumerate(np.arange(0, DURATION, 1 / 1.67)):
    q = np.arange(int(0.33 * RATE)) / RATE
    hit = np.sin(2 * np.pi * (62 * q + 2.25 * (1 - np.exp(-q / 0.028)))) * np.exp(-q / 0.059)
    grit = noise(len(q), 300, 2850) * np.exp(-q / 0.039)
    toe = noise(len(q), 500, 2550) * np.exp(-np.maximum(q - 0.088, 0) / 0.042) * (q > 0.088)
    place(
        (0.92 * hit + 0.49 * grit + 0.18 * toe) * (1 - np.exp(-q / 0.0028)),
        at,
        (-1) ** i * 0.14,
        0.12 * rng.uniform(0.83, 1.08),
        True,
    )

# Submerged gear train: a shallow pulse beneath the moving water, with a bright pawl.
hum = (
    0.57 * np.sin(2 * np.pi * 46.25 * t)
    + 0.21 * np.sin(2 * np.pi * 92.5 * t + 0.3 * np.sin(t * 3))
    + 0.13 * np.sin(2 * np.pi * 139.1 * t)
) * (0.74 + 0.26 * np.sin(2 * np.pi * t * 1.17))
place(hum * (0.53 + 0.47 * t / DURATION), 0, 0.37, 0.056)
for i, at in enumerate(np.arange(0.43, DURATION, 0.74)):
    place(
        modal(0.38, [248, 697, 1504], [0.10, 0.049, 0.027], [0.65, 0.53, 0.18]),
        at,
        0.47,
        0.031 + 0.032 * at / DURATION,
        True,
    )

# The bell and foghorn form the only pitched motif: D, A, E. The quay stays audible.
for at, hz, level, pan in [
    (1.72, 293.665, 0.086, -0.36),
    (6.34, 440, 0.078, -0.23),
    (9.05, 329.628, 0.094, -0.43),
]:
    sig = modal(
        3.8,
        [hz * 0.5, hz, hz * 2.013, hz * 2.72, hz * 4.11],
        [1.30, 1.08, 0.72, 0.44, 0.28],
        [0.28, 1, 0.43, 0.27, 0.12],
    )
    place(sig, at, pan, level, True)
q = np.arange(int(4.5 * RATE)) / RATE
env = (1 - np.exp(-q / 0.60)) * np.exp(-np.maximum(q - 1.6, 0) / 0.77)
phase = 2 * np.pi * (73.416 * q + 0.028 * np.sin(2 * np.pi * 0.8 * q))
place(
    env * (np.sin(phase) + 0.42 * np.sin(2 * phase) + 0.16 * np.sin(3 * phase + 0.3)),
    5.85,
    -0.54,
    0.056,
    True,
)
fade = np.minimum(np.clip(t / 0.12, 0, 1), np.clip((DURATION - t) / 0.55, 0, 1))
out *= fade[:, None]
out -= out.mean(axis=0)
out *= 0.81 / max(np.abs(out).max(), 1e-9)
pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
dst = ROOT / "media" / "tideworks-sound.wav"
dst.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(dst), "wb") as w:
    w.setparams((2, 2, RATE, len(t), "NONE", "not compressed"))
    w.writeframes(pcm.tobytes())
print(
    json.dumps(
        dict(
            samples=len(t),
            channels=2,
            rate=RATE,
            seconds=DURATION,
            peak_dbfs=20 * np.log10(abs(out).max()),
            rms_dbfs=20 * np.log10(np.sqrt(np.mean(out**2))),
            dc=out.mean(axis=0).tolist(),
        ),
        indent=2,
    )
)
