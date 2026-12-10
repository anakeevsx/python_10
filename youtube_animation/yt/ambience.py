"""Procedural background ambience made with ffmpeg (no copyright issues)."""
from __future__ import annotations

import subprocess
from pathlib import Path

CACHE_DIR = Path(__file__).resolve().parent.parent / ".cache" / "ambience"

RECIPES = {
    # soft rain on a window: filtered pink noise with slow volume drift
    "rain": "anoisesrc=color=pink:amplitude=0.6:seed=7,highpass=f=500,lowpass=f=7000,"
            "tremolo=f=0.15:d=0.25",
    # low room tone for indoor scenes
    "room": "anoisesrc=color=brown:amplitude=0.4:seed=3,lowpass=f=300",
}


def ambience(kind: str, seconds: float) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    seconds = round(seconds + 0.5, 1)
    out = CACHE_DIR / f"{kind}-{seconds}.mp3"
    if not out.exists():
        fade = min(2.0, seconds / 4)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", RECIPES[kind],
             "-t", str(seconds), "-af",
             f"afade=t=in:d={fade},afade=t=out:st={seconds - fade}:d={fade}",
             "-ac", "2", str(out)],
            check=True,
        )
    return out
