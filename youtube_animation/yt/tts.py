"""Text-to-speech backends with an on-disk cache.

Backend is chosen by the YT_TTS environment variable:
  auto        (default) ElevenLabs if ELEVENLABS_API_KEY is set, else edge, else espeak
  elevenlabs  high quality, paid, needs ELEVENLABS_API_KEY
  edge        free Microsoft neural voices (needs internet)
  espeak      offline robotic voice, good for drafts only
  silent      no voice, just timing (about 15 characters per second)
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import subprocess
import urllib.request
from pathlib import Path

CACHE_DIR = Path(__file__).resolve().parent.parent / ".cache" / "tts"

EDGE_VOICE = os.environ.get("YT_EDGE_VOICE", "en-US-AndrewNeural")
ELEVEN_VOICE = os.environ.get("YT_ELEVEN_VOICE", "pNInz6obpgDQGcFmaJgB")  # "Adam"
ELEVEN_MODEL = os.environ.get("YT_ELEVEN_MODEL", "eleven_multilingual_v2")
ESPEAK_VOICE = os.environ.get("YT_ESPEAK_VOICE", "en-us")


def audio_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def _edge(text: str, out: Path, voice: str | None = None) -> None:
    import edge_tts

    async def run():
        proxy = os.environ.get("HTTPS_PROXY") or None
        rate = os.environ.get("YT_EDGE_RATE", "+0%")
        await edge_tts.Communicate(text, voice or EDGE_VOICE, rate=rate, proxy=proxy).save(str(out))

    asyncio.run(run())


def _elevenlabs(text: str, out: Path, voice: str | None = None) -> None:
    key = os.environ["ELEVENLABS_API_KEY"]
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice or ELEVEN_VOICE}",
        data=json.dumps({"text": text, "model_id": ELEVEN_MODEL}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json",
                 "Accept": "audio/mpeg"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        out.write_bytes(resp.read())


def _espeak(text: str, out: Path, voice: str | None = None) -> None:
    wav = out.with_suffix(".wav")
    subprocess.run(["espeak-ng", "-v", ESPEAK_VOICE, "-s", "165", "-w", str(wav), text],
                   check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), str(out)], check=True)
    wav.unlink()


def _silent(text: str, out: Path, voice: str | None = None) -> None:
    seconds = max(1.0, len(text) / 15)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "anullsrc=r=44100:cl=mono", "-t", f"{seconds:.2f}", str(out)], check=True)


def _with_retries(fn, text: str, out: Path, tries: int, voice: str | None = None) -> None:
    """The free edge voice drops connections now and then: retry before giving up,
    so one video does not end up with two different voices."""
    import time
    for attempt in range(tries):
        try:
            return fn(text, out, voice)
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


BACKENDS = {"elevenlabs": _elevenlabs, "edge": _edge, "espeak": _espeak, "silent": _silent}


def _order() -> list[str]:
    choice = os.environ.get("YT_TTS", "auto").lower()
    if choice != "auto":
        return [choice]
    order = ["elevenlabs"] if os.environ.get("ELEVENLABS_API_KEY") else []
    return order + ["edge", "espeak", "silent"]


def radioize(src: Path) -> Path:
    """Make a voice sound like it comes over a crackly radio link."""
    out = src.with_name(src.stem + "-radio.mp3")
    if not out.exists():
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-f", "lavfi", "-i",
             "anoisesrc=color=white:amplitude=0.05:seed=5", "-filter_complex",
             "[0:a]highpass=f=450,lowpass=f=2800,acompressor=threshold=-22dB:ratio=6,"
             "volume=2.2[v];[1:a]highpass=f=1500,volume=0.6[n];"
             "[v][n]amix=inputs=2:duration=first:normalize=0", str(out)],
            check=True)
    return out


def synthesize(text: str, voice: str | None = None, radio: bool = False,
               rate: str | None = None) -> tuple[Path, float]:
    """Return (mp3 path, duration in seconds) for the text, using the cache.

    voice: a voice name for the chosen backend (e.g. an edge voice), or None for default.
    radio: band-limit the voice and add static, like a radio transmission.
    rate: speaking rate for this line only, e.g. "+12%" (edge voices)."""
    if rate is not None:
        saved = os.environ.get("YT_EDGE_RATE")
        os.environ["YT_EDGE_RATE"] = rate
        try:
            return synthesize(text, voice=voice, radio=radio)
        finally:
            if saved is None:
                os.environ.pop("YT_EDGE_RATE", None)
            else:
                os.environ["YT_EDGE_RATE"] = saved
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    errors = []
    for name in _order():
        use_voice = voice if name in ("edge", "elevenlabs") else None
        key = use_voice or {"edge": EDGE_VOICE, "elevenlabs": ELEVEN_VOICE,
                            "espeak": ESPEAK_VOICE}.get(name, "")
        if name == "edge" and os.environ.get("YT_EDGE_RATE", "+0%") != "+0%":
            key += "|" + os.environ["YT_EDGE_RATE"]
        digest = hashlib.sha1(f"{name}|{key}|{text}".encode()).hexdigest()[:16]
        out = CACHE_DIR / f"{name}-{digest}.mp3"
        if not out.exists() or out.stat().st_size == 0:
            try:
                _with_retries(BACKENDS[name], text, out, tries=4 if name == "edge" else 1,
                              voice=use_voice)
            except Exception as exc:  # fall through to the next backend
                out.unlink(missing_ok=True)
                errors.append(f"{name}: {exc.__class__.__name__}: {exc}")
                print(f"[tts] {name} failed ({exc.__class__.__name__}), trying next backend")
                continue
        if radio:
            out = radioize(out)
        return out, audio_duration(out)
    raise RuntimeError("All TTS backends failed:\n" + "\n".join(errors))
