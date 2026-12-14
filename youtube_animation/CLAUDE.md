# Instructions for Claude: YouTube animation studio

The user speaks Russian: talk to them in Russian. Videos are for an international
YouTube audience: all on-screen text, narration and subtitles are in **English**.

## What we make
Explainer videos (education / infographic style) built with Manim Community,
narrated by TTS, with an .srt subtitle file.

## How to make a new video
1. Write the script first: short spoken sentences (max ~20 words), hook in the first
   5 seconds, one idea per `voiceover` block, call to action at the end.
2. Create `episodes/<slug>.py` with one `VoiceoverScene` subclass. Use `yt.style`
   colors and fonts only, never hardcoded colors.
3. Time animations to narration with `run_time=vo.duration * k`.
4. Render a preview: `python render.py episodes/<slug>.py <Scene> --preview`, extract a
   few frames with ffmpeg and look at them before reporting (check overlaps, text
   leaving the frame, empty screens).
5. Final: run without `--preview` (1080p60). `--shorts` for 9:16.

## Rules
- Run commands from `youtube_animation/` with `.venv/bin/python`, never from the repo
  root: the root `types.py` shadows the stdlib module.
- LaTeX is not installed: use `Text`, not `Tex`/`MathTex`, unless LaTeX is added.
- Keep text inside the safe area (about 90% of the frame); max ~8 words on screen.
- Do not commit `output/`, `media/`, `.cache/` or music files.
- Use only fonts, music and images the user has rights to.
