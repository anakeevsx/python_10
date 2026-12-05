"""VoiceoverScene: a Manim Scene that speaks, syncs animations and writes subtitles.

    class MyVideo(VoiceoverScene):
        def construct(self):
            with self.voiceover("Black holes are not holes at all.") as vo:
                self.play(Write(title), run_time=vo.duration * 0.6)
            # leaving the block waits until the sentence has finished
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from manim import Scene

from . import style
from .subtitles import cues_for, write_srt
from .tts import synthesize

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


@dataclass
class Clip:
    text: str
    duration: float
    start: float


class VoiceoverScene(Scene):
    def setup(self):
        super().setup()
        self.camera.background_color = style.BG
        self._cues: list[tuple[float, float, str]] = []

    @property
    def now(self) -> float:
        return self.renderer.time

    @contextmanager
    def voiceover(self, text: str, pad: float = 0.25):
        """Play narration for `text`; animations inside the block run over it."""
        path, duration = synthesize(text)
        clip = Clip(text=text, duration=duration, start=self.now)
        self.add_sound(str(path))
        self._cues += cues_for(text, clip.start, duration)
        yield clip
        remaining = clip.start + duration + pad - self.now
        if remaining > 0:
            self.wait(remaining)

    def tear_down(self):
        super().tear_down()
        if self._cues:
            write_srt(self._cues, OUTPUT_DIR / f"{type(self).__name__}.srt")
