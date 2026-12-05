"""Render an episode into a YouTube-ready MP4 (+ .srt) in output/.

    python render.py episodes/<file>.py <SceneName>            # final 1080p60
    python render.py episodes/<file>.py <SceneName> --preview  # fast 480p draft
    python render.py episodes/<file>.py <SceneName> --shorts   # 1080x1920 vertical
    python render.py ... --music music/track.mp3               # mix background music
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("scene")
    p.add_argument("--preview", action="store_true", help="480p15, fast")
    p.add_argument("--shorts", action="store_true", help="vertical 1080x1920")
    p.add_argument("--music", help="background music file (looped, ducked to -20 dB)")
    args = p.parse_args()

    cmd = [sys.executable, "-m", "manim", "render", args.file, args.scene,
           "--media_dir", str(ROOT / "media"), "--disable_caching"]
    if args.preview:
        cmd += ["-ql"]
    else:
        cmd += ["--fps", "60", "-r", "1080,1920" if args.shorts else "1920,1080"]
    if args.shorts and args.preview:
        cmd += ["-r", "480,854"]
    subprocess.run(cmd, cwd=ROOT, check=True)

    videos = sorted((ROOT / "media" / "videos").rglob(f"{args.scene}.mp4"),
                    key=lambda f: f.stat().st_mtime)
    if not videos:
        sys.exit("Rendered video not found")
    OUTPUT.mkdir(exist_ok=True)
    suffix = ("_shorts" if args.shorts else "") + ("_preview" if args.preview else "")
    final = OUTPUT / f"{args.scene}{suffix}.mp4"

    if args.music:
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(videos[-1]),
            "-stream_loop", "-1", "-i", args.music,
            "-filter_complex",
            "[1:a]volume=-20dB[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            str(final)], check=True)
    else:
        shutil.copy(videos[-1], final)

    print(f"\nVideo:     {final}")
    srt = OUTPUT / f"{args.scene}.srt"
    if srt.exists():
        print(f"Subtitles: {srt}")


if __name__ == "__main__":
    main()
