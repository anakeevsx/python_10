"""Re-voice an existing vertical video in English: new narration, music and subtitles.

    python dub.py dubs/lfa_en.json /path/to/original.mp4

The project JSON describes:
  cuts       [[start, end], ...] pieces of the original to remove (ads, end cards...)
  trim_end   drop everything after this time (seconds, original timeline)
  cover      [x0, y0, x1, y1] fraction of the frame where old burned-in subtitles are; blurred
  voice      edge voice name; rate e.g. "+0%"
  music      "synthwave" (generated) or a path to an audio file
  lines      [{"t": start_in_original, "say": "...", "sub": optional subtitle text}, ...]
Each line is placed at its original start time (shifted for the cuts) and sped up a little if it
would run into the next line. Output: output/<name>.mp4 and output/<name>.srt
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from yt.subtitles import cues_for, write_srt  # noqa: E402
from yt.tts import audio_duration, synthesize  # noqa: E402

OUTPUT = ROOT / "output"
WORK = ROOT / ".cache" / "dub"


def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def keep_ranges(cuts, end):
    ranges, t = [], 0.0
    for a, b in sorted(cuts):
        if a > t:
            ranges.append((t, a))
        t = max(t, b)
    if t < end:
        ranges.append((t, end))
    return ranges


def shift(t, cuts):
    """Original time -> time after removing the cuts."""
    out = t
    for a, b in cuts:
        if t >= b:
            out -= b - a
        elif t > a:
            out -= t - a
    return out


def main():
    spec_path, src = Path(sys.argv[1]), Path(sys.argv[2])
    spec = json.loads(spec_path.read_text())
    name = spec["name"]
    work = WORK / name
    work.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("YT_TTS", "edge")
    os.environ["YT_EDGE_RATE"] = spec.get("rate", "+0%")

    end = spec.get("trim_end") or audio_duration(src)
    cuts = spec.get("cuts", [])
    ranges = keep_ranges(cuts, end)
    total = sum(b - a for a, b in ranges)

    # 1) narration: one clip per line, at its (shifted) original time
    lines = spec["lines"]
    starts = [shift(l["t"], cuts) for l in lines]
    clips, cues = [], []
    for i, line in enumerate(lines):
        path, dur = synthesize(line["say"], voice=spec["voice"])
        room = (starts[i + 1] if i + 1 < len(lines) else total) - starts[i] - 0.12
        speed = min(1.35, dur / room) if dur > room else 1.0
        if speed > 1.0:
            fast = work / f"line{i:02d}.mp3"
            run("ffmpeg", "-y", "-loglevel", "error", "-i", path, "-filter:a", f"atempo={speed:.3f}", fast)
            path, dur = fast, dur / speed
        clips.append((starts[i], path))
        cues += cues_for(line.get("sub", line["say"]), starts[i], dur, spec.get("sub_chars", 60))
        flag = f"  (x{speed:.2f})" if speed > 1 else ""
        print(f"{starts[i]:7.2f}s {dur:5.2f}/{room:5.2f}s{flag}  {line['say']}")

    voice = work / "voice.wav"
    inputs, filt = [], []
    for k, (t, p) in enumerate(clips):
        inputs += ["-i", p]
        ms = int(t * 1000)
        filt.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms}[a{k}]")
    filt.append("".join(f"[a{k}]" for k in range(len(clips))) +
                f"amix=inputs={len(clips)}:normalize=0,apad=whole_dur={total:.2f}[v]")
    run("ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt),
        "-map", "[v]", "-ac", "2", "-t", f"{total:.2f}", voice)

    # 2) music
    music = spec.get("music", "synthwave")
    if music == "synthwave":
        from yt.music import synthwave
        music_path = work / "music.wav"
        synthwave(total + 1, music_path, bpm=spec.get("bpm", 100))
    else:
        music_path = Path(music)

    # 3) subtitles
    srt = OUTPUT / f"{name}.srt"
    write_srt(cues, srt)

    # 4) picture: keep ranges, blur old subtitles, upscale, burn new subtitles, mix audio
    x0, y0, x1, y1 = spec["cover"]
    vparts = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[p{i}];" for i, (a, b) in enumerate(ranges))
    concat = "".join(f"[p{i}]" for i in range(len(ranges))) + f"concat=n={len(ranges)}:v=1:a=0[cat];"
    blur = (f"[cat]split[base][band];[band]crop=iw*{x1 - x0}:ih*{y1 - y0}:iw*{x0}:ih*{y0},"
            f"boxblur=18:3[bl];[base][bl]overlay=W*{x0}:H*{y0}[clean];")
    # SRT styles are measured on a 288-line canvas, whatever the video size
    size = spec.get("sub_size", 9.5)
    margin = spec.get("sub_margin_v", 64)
    style = (f"Fontname=Inter,Fontsize={size},PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
             f"BackColour=&H80000000,BorderStyle=1,Outline=0.9,Shadow=0.5,Alignment=2,"
             f"MarginV={margin},MarginL=16,MarginR=16")
    subs = (f"[clean]scale=1080:1920:flags=lanczos,"
            f"subtitles={srt}:force_style='{style}'[vid];")
    mvol = spec.get("music_db", -19)
    audio = (f"[2:a]volume={mvol}dB,atrim=0:{total:.2f}[m];"
             f"[1:a][m]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aud]")
    final = OUTPUT / f"{name}.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", voice, "-i", music_path,
        "-filter_complex", vparts + concat + blur + subs + audio,
        "-map", "[vid]", "-map", "[aud]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", final)
    print(f"\nVideo:     {final}  ({total:.1f}s)\nSubtitles: {srt}")


if __name__ == "__main__":
    main()
