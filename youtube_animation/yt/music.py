"""Procedural background music (no copyright issues), rendered with numpy.

    from yt.music import synthwave
    synthwave(seconds=140, out=Path("music.wav"))
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100
NOTE = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1,
        "A": 0, "A#": 1, "B": 2}


def freq(name: str, octave: int) -> float:
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave - 4)) / 12)


def _saw(f, t, harmonics=8):
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, harmonics + 1)) * 0.6


def _env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def _lowpass(x, alpha):
    """One-pole low-pass (alpha 0..1, smaller = darker)."""
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += alpha * (v - acc)
        y[i] = acc
    return y


def synthwave(seconds: float, out: Path, bpm: int = 100, seed: int = 1,
              progression=(("A", "C", "E"), ("F", "A", "C"), ("C", "E", "G"), ("G", "B", "D"))) -> Path:
    """Retro synth pad + bass + soft drums, looping a 4-chord progression."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    mix = np.zeros(n)
    beat = 60 / bpm
    bar = 4 * beat
    t_bar = np.arange(int(bar * SR)) / SR

    # pad and bass, one chord per bar
    for b in range(int(np.ceil(seconds / bar))):
        chord = progression[b % len(progression)]
        start = int(b * bar * SR)
        seg = slice(start, min(n, start + len(t_bar)))
        m = seg.stop - seg.start
        pad = sum(np.sin(2 * np.pi * freq(c, 4) * t_bar * d) for c in chord for d in (0.997, 1.003))
        pad = pad * _env(len(t_bar), 0.6, 0.6) * 0.07
        mix[seg] += pad[:m]
        root = freq(chord[0], 2)
        for e in range(8):                       # driving eighth-note bass
            s = start + int(e * beat / 2 * SR)
            ln = int(beat / 2 * SR * 0.9)
            if s >= n:
                break
            tt = np.arange(min(ln, n - s)) / SR
            mix[s:s + len(tt)] += _saw(root, tt, 6) * np.exp(-tt * 5) * 0.12

    # drums: kick every beat, snare on 2 and 4, hats on the off-beats
    for k in range(int(seconds / beat)):
        s = int(k * beat * SR)
        tt = np.arange(int(0.35 * SR)) / SR
        kick = np.sin(2 * np.pi * (45 + 70 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * 0.35
        mix[s:s + len(kick)] += kick[:max(0, n - s)]
        if k % 2 == 1:
            sn = rng.normal(0, 1, int(0.18 * SR)) * np.exp(-np.arange(int(0.18 * SR)) / SR * 22) * 0.08
            mix[s:s + len(sn)] += sn[:max(0, n - s)]
        h = s + int(beat / 2 * SR)
        hat = np.diff(rng.normal(0, 1, int(0.05 * SR) + 1)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80) * 0.03
        mix[h:h + len(hat)] += hat[:max(0, n - h)]

    mix = _lowpass(mix, 0.35)
    mix *= _env(n, 2.0, 3.0)
    mix /= max(1e-9, np.abs(mix).max()) / 0.8
    pcm = (np.repeat(mix[:, None], 2, axis=1) * 32767).astype(np.int16)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out
