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

from manim import Scene, config

from . import style
from .subtitles import cues_for, write_srt
from .tts import synthesize

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"

# Manim keeps a 16:9 frame even for vertical resolutions; match it to the pixels
# so Shorts (1080x1920) are not stretched. The frame is then 4.5 x 8 units.
config.frame_width = config.frame_height * config.pixel_width / config.pixel_height


@dataclass
class Clip:
    text: str
    duration: float
    start: float


class VoiceoverScene(Scene):
    subtitle_chars = 42  # use ~24 for Shorts with burned-in captions

    def setup(self):
        super().setup()
        self.camera.background_color = style.BG
        self._cues: list[tuple[float, float, str]] = []

    @property
    def now(self) -> float:
        return self.renderer.time

    @contextmanager
    def voiceover(self, text: str, pad: float = 0.25, voice: str | None = None,
                  radio: bool = False, sub: str | None = None, rate: str | None = None):
        """Play narration for `text`; animations inside the block run over it.
        voice: another TTS voice (e.g. a character); radio: sound like a radio link.
        sub: subtitle text when it should differ from what is spoken (e.g. "LFA" vs "L F A")."""
        path, duration = synthesize(text, voice=voice, radio=radio, rate=rate)
        clip = Clip(text=text, duration=duration, start=self.now)
        self.add_sound(str(path))
        self._cues += cues_for(sub or text, clip.start, duration, self.subtitle_chars)
        yield clip
        remaining = clip.start + duration + pad - self.now
        if remaining > 0:
            self.wait(remaining)

    def add_ambience(self, kind: str = "rain", gain: float = -22):
        """Call at the very end of construct(): lays ambience under the whole video."""
        from .ambience import ambience
        length = self.now
        self.add_sound(str(ambience(kind, length)), time_offset=-length, gain=gain)

    def sfx(self, kind: str, gain: float = -6, delay: float = 0.0):
        """Play a sound effect now (or `delay` seconds from now). kind="rev" is a V10 rev."""
        from .ambience import CACHE_DIR, sfx
        own = [Path(__file__).resolve().parent.parent / "sounds" / f"{kind}.{ext}" for ext in ("wav", "mp3")]
        own = [p for p in own if p.exists()]
        if own:                        # a user-provided sound overrides the generated one
            path = own[0]
        elif kind in ("rev", "rev_long"):
            from .music import engine_rev
            path = CACHE_DIR / f"sfx-{kind}.wav"
            if not path.exists():
                engine_rev(path, **({"t_rise": 1.6, "t_hold": 2.5} if kind == "rev_long" else {}))
        else:
            path = sfx(kind)
        self.add_sound(str(path), time_offset=delay, gain=gain)

    def add_music(self, kind: str = "cinematic", gain: float = -18, **kw):
        """Call at the very end of construct(): generated score under the whole video.
        For "cinematic", drums=(start, end) in seconds sets the energetic part."""
        from . import music
        from .ambience import CACHE_DIR
        length = self.now
        key = "-".join(f"{k}{v}" for k, v in sorted(kw.items())).replace(" ", "")
        path = CACHE_DIR / f"music-{kind}-{length:.1f}-{key}.wav"
        if not path.exists():
            getattr(music, kind)(length + 0.1, path, **kw)
        self.add_sound(str(path), time_offset=-length, gain=gain)

    def tear_down(self):
        super().tear_down()
        if self._cues:
            write_srt(self._cues, OUTPUT_DIR / f"{type(self).__name__}.srt")
