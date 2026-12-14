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


def _write(mix: np.ndarray, out: Path) -> Path:
    mix = mix / max(1e-9, np.abs(mix).max()) * 0.85
    pcm = (np.repeat(mix[:, None], 2, axis=1) * 32767).astype(np.int16)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out


def cinematic(seconds: float, out: Path, bpm: int = 76, drums=(None, None), seed: int = 2, mute=(),
              progression=(("A", "C", "E"), ("F", "A", "C"), ("C", "E", "G"), ("G", "B", "D"))) -> Path:
    """Emotional score: soft pads and piano-like arpeggios; a pulse and drums join
    between drums[0] and drums[1] seconds (None = never / until the end).
    mute: ((start, end), ...) windows of silence, e.g. a dramatic pause before a big moment."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    mix = np.zeros(n)
    beat = 60 / bpm
    bar = 4 * beat
    d0 = drums[0] if drums[0] is not None else seconds + 1
    d1 = drums[1] if drums[1] is not None else seconds + 1
    if tense:
        d0, d1 = 0.0, seconds + 1
    env = np.ones(n)
    if tense:
        env = np.zeros(n)
        for a, b in tense:
            env = np.maximum(env, np.clip(np.minimum(t - a + 1.0, b - t + 1.0), 0, 1))
    drum = np.zeros(n)
    t_bar = np.arange(int(bar * SR)) / SR
    for b in range(int(np.ceil(seconds / bar))):
        chord = progression[b % len(progression)]
        start = int(b * bar * SR)
        m = min(n, start + len(t_bar)) - start
        pad = sum(np.sin(2 * np.pi * freq(c, 3) * t_bar * d) + 0.5 * np.sin(2 * np.pi * freq(c, 4) * t_bar * d)
                  for c in chord for d in (0.996, 1.004))
        mix[start:start + m] += (pad * _env(len(t_bar), 1.2, 1.2) * 0.05)[:m]
        # piano-like arpeggio: eighth notes up the chord
        notes = [freq(chord[i % 3], 5 if i < 3 else 6) for i in (0, 1, 2, 1, 0, 1, 2, 1)]
        for e, f in enumerate(notes):
            s = start + int(e * beat / 2 * SR)
            tt = np.arange(int(1.2 * SR)) / SR
            if s >= n:
                break
            pluck = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 3.5) * 0.06
            mix[s:s + len(tt)] += pluck[:n - s]
        bar_t = b * bar
        if d0 <= bar_t < d1:            # bass pulse + drums in the energetic part
            root = freq(chord[0], 2)
            for e in range(8):
                s = start + int(e * beat / 2 * SR)
                tt = np.arange(int(beat / 2 * SR * 0.9)) / SR
                if s >= n:
                    break
                mix[s:s + len(tt)] += (_saw(root, tt, 5) * np.exp(-tt * 4) * 0.09)[:n - s]
            for k in range(4):
                s = start + int(k * beat * SR)
                tt = np.arange(int(0.4 * SR)) / SR
                kick = np.sin(2 * np.pi * (42 + 80 * np.exp(-tt * 28)) * tt) * np.exp(-tt * 8) * 0.4
                mix[s:s + len(tt)] += kick[:max(0, n - s)]
                if k in (1, 3):
                    sn = rng.normal(0, 1, int(0.25 * SR)) * np.exp(-np.arange(int(0.25 * SR)) / SR * 16) * 0.09
                    mix[s:s + len(sn)] += sn[:max(0, n - s)]
    mix = _lowpass(mix, 0.4)
    mix *= _env(n, 2.5, 4.0)
    gain = np.ones(n)
    for a, b in mute:                     # smooth 0.25 s fades around each silence
        t = np.arange(n) / SR
        gain *= np.clip(np.maximum(a - t, t - b) / 0.25, 0, 1)
    return _write(mix * gain, out)


def engine_rev(out: Path, idle=1100, peak=9000, cylinders=10, seed=7, t_rise=0.6, t_hold=0.0) -> Path:
    """Physically-inspired high-revving V10 (Lexus LFA-like character).

    Every cylinder firing is an exhaust pulse; the pulse train goes through fixed exhaust
    resonances (formants), so the pitch climbs while the timbre stays metallic. Sequence:
    idle, 0.6 s rev to the limiter, limiter bounce, lift-off with a few overrun pops."""
    rng = np.random.default_rng(seed)
    t_idle, t_lim, t_fall = 0.3, 0.4 + t_hold, 1.5
    total = t_idle + t_rise + t_lim + t_fall
    n = int(total * SR)
    t = np.arange(n) / SR
    a, b, c = t_idle, t_idle + t_rise, t_idle + t_rise + t_lim
    rise = np.clip((t - a) / t_rise, 0, 1) ** 0.65
    rpm = np.where(t < a, idle + 60 * np.sin(2 * np.pi * 3 * t),
          np.where(t < b, idle + (peak - idle) * rise,
          np.where(t < c, peak - 350 * ((t - b) * 14 % 1),            # limiter bounce
                   1300 + (peak - 1300) * np.exp(-(t - c) / 0.42))))
    throttle = np.where(t < a, 0.25, np.where(t < b, 1.0,
               np.where(t < c, np.where(((t - b) * 14 % 1) < 0.35, 0.15, 1.0), 0.12)))

    # one exhaust pulse per firing: 5 per revolution for a 4-stroke V10
    fires = rpm / 60 * cylinders / 2
    count = np.floor(np.cumsum(fires) / SR).astype(int)
    idx = np.flatnonzero(np.diff(count)) + 1
    cyl_gain = rng.uniform(0.8, 1.2, cylinders)
    train = np.zeros(n)
    for k, i in enumerate(idx):
        bank = 1.0 if k % 2 == 0 else 0.86                      # two banks sound slightly different
        train[i] = throttle[i] * (0.45 + 0.55 * rpm[i] / peak) * cyl_gain[k % cylinders] * bank

    # exhaust system resonances (formants)
    kt = np.arange(int(0.014 * SR)) / SR
    kernel = sum(amp * np.sin(2 * np.pi * f * kt) * np.exp(-kt * d)
                 for f, amp, d in ((170, 1.0, 45), (480, 0.8, 80), (1150, 0.7, 150),
                                   (2300, 0.45, 260), (3900, 0.25, 420)))
    exhaust = np.convolve(train, kernel)[:n]

    # intake howl: band-limited noise that follows throttle and rpm
    noise = rng.normal(0, 1, n)
    howl = _lowpass(noise, 0.35) - _lowpass(noise, 0.06)
    howl *= throttle * (rpm / peak) ** 1.5 * 0.35
    # a touch of valvetrain/gear whine at 2x crank speed
    whine = np.sin(2 * np.pi * np.cumsum(rpm / 60 * 2) / SR) * 0.04 * (rpm / peak)
    # overrun pops after lifting off
    pops = np.zeros(n)
    for p0 in rng.uniform(c + 0.1, c + 1.0, 5):
        i = int(p0 * SR)
        ln = int(0.03 * SR)
        pops[i:i + ln] += rng.normal(0, 1, ln) * np.exp(-np.arange(ln) / SR * 120) * rng.uniform(0.6, 1.2)

    mix = np.tanh((exhaust * 1.4 + howl + whine + pops) * 1.6)   # mechanical saturation
    # small room: exponentially decaying noise as an impulse response
    ir = rng.normal(0, 1, int(0.22 * SR)) * np.exp(-np.arange(int(0.22 * SR)) / SR * 18)
    wet = np.convolve(mix, ir)[:n]
    mix = mix + 0.12 * wet / max(1e-9, np.abs(wet).max())
    env = np.minimum(1, t / 0.04) * np.clip((total - t) / 0.35, 0, 1)
    return _write(mix * env, out)


IN_SCALE = (("E", 4), ("F", 4), ("A", 4), ("B", 4), ("C", 5), ("E", 5), ("F", 5), ("A", 5))


def _koto_note(f, length, rng):
    """Plucked string: bright attack, upper harmonics die first, tiny pitch drop."""
    t = np.arange(int(length * SR)) / SR
    bend = 1 + 0.006 * np.exp(-t * 25)
    phase = 2 * np.pi * f * np.cumsum(bend) / SR
    tone = sum(np.sin(k * phase) * np.exp(-t * (2.2 + 1.6 * k)) / k ** 0.7 for k in range(1, 7))
    pick = rng.normal(0, 1, len(t)) * np.exp(-t * 180) * 0.15
    return (tone + pick) * 0.11


def koto(seconds: float, out: Path, bpm: int = 66, drums=(None, None), seed: int = 4, mute=(),
         tension: float = 0.0, tense=()) -> Path:
    """Japanese-flavoured score: koto melody on the 'in' scale over a soft drone; taiko drums
    join between drums[0] and drums[1] seconds. mute: silent windows, as in cinematic().
    tension 0..1 adds a heartbeat pulse, a dissonant tremolo drone that slowly swells, and
    a ticking rim shot: background unease for thrillers.
    tense: ((start, end), ...) windows. When given, the tension layers AND the taiko play only
    inside them (with 1 s fades), so calm moments stay calm and tense ones hit harder."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    mix = np.zeros(n)
    beat = 60 / bpm
    t = np.arange(n) / SR
    drone = (np.sin(2 * np.pi * freq("E", 2) * t) + 0.6 * np.sin(2 * np.pi * freq("B", 2) * t)
             + 0.3 * np.sin(2 * np.pi * freq("E", 3) * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t))
    mix += drone * 0.035
    # melody: a phrase of 8 eighth-notes per bar, walking the scale, with rests
    idx = 3
    for k in range(int(seconds / (beat / 2))):
        if rng.random() < 0.38:                      # rests make it breathe
            continue
        idx = int(np.clip(idx + rng.choice([-2, -1, -1, 1, 1, 2]), 0, len(IN_SCALE) - 1))
        f = freq(*IN_SCALE[idx])
        s = int(k * beat / 2 * SR)
        note = _koto_note(f, 2.2, rng)
        mix[s:s + len(note)] += note[:max(0, n - s)]
        if rng.random() < 0.15:                      # occasional octave doubling
            mix[s:s + len(note)] += 0.5 * _koto_note(f * 2, 2.2, rng)[:max(0, n - s)]
    d0 = drums[0] if drums[0] is not None else seconds + 1
    d1 = drums[1] if drums[1] is not None else seconds + 1
    if tense:
        d0, d1 = 0.0, seconds + 1
    env = np.ones(n)
    if tense:
        env = np.zeros(n)
        for a, b in tense:
            env = np.maximum(env, np.clip(np.minimum(t - a + 1.0, b - t + 1.0), 0, 1))
    drum = np.zeros(n)
    pattern = (1.0, 0, 0, 0.5, 0, 0.7, 0, 0)          # taiko: don ... do-don
    for k in range(int(seconds / (beat / 2))):
        tk = k * beat / 2
        hit = pattern[k % len(pattern)]
        if hit and d0 <= tk < d1:
            s = int(tk * SR)
            tt = np.arange(int(1.2 * SR)) / SR
            body = np.sin(2 * np.pi * (52 + 45 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 3.2)
            slap = rng.normal(0, 1, len(tt)) * np.exp(-tt * 45) * 0.25
            drum[s:s + len(tt)] += ((body + slap) * 0.45 * hit)[:max(0, n - s)]
    mix += drum * env
    ten = np.zeros(n)
    if tension > 0:
        # heartbeat: lub-dub on every beat
        for k in range(int(seconds / beat)):
            for off, g in ((0.0, 1.0), (0.18, 0.6)):
                s = int((k * beat + off) * SR)
                tt = np.arange(int(0.35 * SR)) / SR
                thump = np.sin(2 * np.pi * (45 + 25 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
                ten[s:s + len(tt)] += (thump * 0.22 * g * tension)[:max(0, n - s)]
        # dissonant tremolo drone (minor second E/F), swelling in 8-bar waves
        swell = 0.55 + 0.45 * np.sin(2 * np.pi * t / (beat * 32) - np.pi / 2)
        trem = 0.6 + 0.4 * np.sin(2 * np.pi * 7.5 * t)
        drone2 = (_saw(freq("E", 3), t, 5) + 0.8 * _saw(freq("F", 3), t, 5)) * trem * swell
        ten += drone2 * 0.03 * tension
        # dry ticking rim on the off-beats: a clock that will not stop
        for k in range(int(seconds / beat)):
            s = int((k * beat + beat / 2) * SR)
            tt = np.arange(int(0.03 * SR)) / SR
            tick = rng.normal(0, 1, len(tt)) * np.exp(-tt * 300)
            ten[s:s + len(tt)] += (np.diff(np.concatenate([[0], tick])) * 0.12 * tension)[:max(0, n - s)]
    mix += ten * env
    mix = _lowpass(mix, 0.5)
    mix *= _env(n, 1.0, 3.5)
    gain = np.ones(n)
    for a, b in mute:
        gain *= np.clip(np.maximum(a - t, t - b) / 0.25, 0, 1)
    return _write(mix * gain, out)


def epic(seconds: float, out: Path, bpm: int = 84, tense=(), mute=(), seed: int = 6, fade_in: float = 1.0,
         progression=(("D", "F", "A"), ("A#", "D", "F"), ("F", "A", "C"), ("C", "E", "G"))) -> Path:
    """Epic battle score in D minor: dark pads and low swells always; inside the `tense`
    windows a driving string ostinato, brass hits and war drums join (1 s fades).
    fade_in: seconds of fade at the very start; use ~0.05 to hit hard from the first frame."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    beat = 60 / bpm
    bar = 4 * beat
    calm = np.zeros(n)
    war = np.zeros(n)
    t_bar = np.arange(int(bar * SR)) / SR
    for b in range(int(np.ceil(seconds / bar))):
        chord = progression[b % len(progression)]
        s0 = int(b * bar * SR)
        m = min(n, s0 + len(t_bar)) - s0
        pad = sum(np.sin(2 * np.pi * freq(c, 3) * t_bar * d) for c in chord for d in (0.995, 1.005))
        low = _saw(freq(chord[0], 2), t_bar, 6)
        calm[s0:s0 + m] += ((pad * 0.05 + low * 0.04) * _env(len(t_bar), 1.0, 1.0))[:m]
        # ostinato: sixteenth notes on root/fifth, strings-like saws
        for k in range(16):
            s = s0 + int(k * beat / 4 * SR)
            if s >= n:
                break
            f = freq(chord[0], 3) if k % 4 != 2 else freq(chord[2], 3)
            tt = np.arange(int(beat / 4 * SR * 0.9)) / SR
            war[s:s + len(tt)] += (_saw(f, tt, 6) * np.exp(-tt * 9) * 0.06)[:n - s]
        # brass hit on the downbeat
        tt = np.arange(int(1.4 * SR)) / SR
        brass = (_saw(freq(chord[0], 2), tt, 8) + _saw(freq(chord[2], 2), tt, 8)) * np.minimum(1, tt / 0.05) * np.exp(-tt * 1.6)
        war[s0:s0 + len(tt)] += (brass * 0.06)[:max(0, n - s0)]
        # war drums: boom . . boom boom . boom .
        for k, g in ((0, 1.0), (3, 0.6), (4, 0.9), (6, 0.7), (8, 1.0), (11, 0.6), (12, 0.9), (14, 0.8)):
            s = s0 + int(k * beat / 2 * SR)
            tt = np.arange(int(0.9 * SR)) / SR
            body = np.sin(2 * np.pi * (48 + 50 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 4)
            slap = rng.normal(0, 1, len(tt)) * np.exp(-tt * 50) * 0.3
            war[s:s + len(tt)] += ((body + slap) * 0.4 * g)[:max(0, n - s)]
    env = np.zeros(n)
    for a, b in tense:
        env = np.maximum(env, np.clip(np.minimum(t - a + 1.0, b - t + 1.0), 0, 1))
    if tense and tense[0][0] <= 0.05:       # a tense opening starts at full force, no fade
        env[:int(SR)] = 1.0
    mix = calm + war * env
    mix = _lowpass(mix, 0.45)
    mix *= _env(n, fade_in, 3.5)
    gain = np.ones(n)
    for a, b in mute:
        gain *= np.clip(np.maximum(a - t, t - b) / 0.25, 0, 1)
    return _write(mix * gain, out)
