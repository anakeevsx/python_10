"""Split narration into readable subtitle cues and write .srt files."""
from __future__ import annotations

import re
from pathlib import Path

MAX_CHARS = 42  # YouTube-friendly line length


def _chunks(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    out: list[str] = []
    for sentence in sentences:
        line = ""
        for word in sentence.split():
            if line and len(line) + 1 + len(word) > max_chars:
                out.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        if line:
            out.append(line)
    return out


def cues_for(text: str, start: float, duration: float,
             max_chars: int = MAX_CHARS) -> list[tuple[float, float, str]]:
    """Spread the chunks over the clip, proportionally to their length."""
    chunks = _chunks(text, max_chars)
    total = sum(len(c) for c in chunks) or 1
    cues, t = [], start
    for chunk in chunks:
        length = duration * len(chunk) / total
        cues.append((t, t + length, chunk))
        t += length
    return cues


def _ts(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def write_srt(cues: list[tuple[float, float, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, (start, end, text) in enumerate(cues, 1):
        lines += [str(i), f"{_ts(start)} --> {_ts(end)}", text, ""]
    path.write_text("\n".join(lines), encoding="utf-8")
