# YouTube Animation Studio

Конвейер для объясняющих анимационных роликов на английском: **Manim** (анимация кодом на Python) + **TTS-озвучка** + **субтитры .srt**. На выходе готовый MP4 для загрузки на YouTube.

## Установка (один раз)

Ubuntu/Debian:
```bash
sudo apt install ffmpeg libcairo2-dev libpango1.0-dev pkg-config espeak-ng
```
macOS: `brew install ffmpeg cairo pango pkg-config espeak-ng`
Windows: поставь [ffmpeg](https://ffmpeg.org/download.html) и добавь его в PATH, остальное подтянет pip.

```bash
cd youtube_animation
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> Команды запускай из папки `youtube_animation`, а не из корня `python_10`: там лежит `types.py`, который перекрывает стандартный модуль Python и ломает pip.

## Рендер

```bash
python render.py episodes/example_how_internet_works.py HowInternetWorks --preview  # быстрый черновик 480p
python render.py episodes/example_how_internet_works.py HowInternetWorks            # финал 1080p 60fps
python render.py episodes/example_how_internet_works.py HowInternetWorks --shorts   # вертикально 9:16
python render.py ... --music music/track.mp3   # фоновая музыка, тише голоса на 20 дБ
python render.py ... --burn-subs                # субтитры прямо в кадре (для Shorts)
```

Громкость автоматически выравнивается до −14 LUFS (норма YouTube). Результат появляется в `output/`: `<Scene>.mp4` и `<Scene>.srt`. Субтитры загружай в YouTube Studio → Субтитры → Загрузить файл.

## Озвучка

Голос выбирается переменной `YT_TTS`:

| Значение | Качество | Что нужно |
|---|---|---|
| `auto` (по умолчанию) | лучшее доступное | ElevenLabs, если есть ключ, иначе edge, иначе espeak |
| `elevenlabs` | отличное, платно | `ELEVENLABS_API_KEY` |
| `edge` | хорошее, бесплатно | интернет |
| `espeak` | роботизированное, для черновиков | офлайн |
| `silent` | без голоса, только тайминг | — |

Голоса: `YT_EDGE_VOICE=en-US-AndrewNeural` (список: `edge-tts --list-voices | grep en-`), `YT_ELEVEN_VOICE=<voice_id>`.
Озвучка кэшируется в `.cache/tts`, поэтому повторный рендер не тратит лимиты.

## Как писать ролик

Создай файл в `episodes/` и наследуйся от `VoiceoverScene`:

```python
from manim import Write, Text
from yt import VoiceoverScene, style

class MyVideo(VoiceoverScene):
    def construct(self):
        with self.voiceover("Here is a fact that will surprise you.") as vo:
            title = Text("Surprise!", font=style.FONT, color=style.ACCENT)
            self.play(Write(title), run_time=vo.duration * 0.5)
```

Каждый блок `voiceover` озвучивает текст, анимации внутри идут под голос, и сцена ждёт конца фразы. Субтитры собираются автоматически.

Цвета и шрифты канала задаются в `yt/style.py`. Фон без авторских прав: `self.add_ambience("rain")` в конце `construct()` добавляет шум дождя.

Звуковые эффекты: `self.sfx("bang")` (также `alarm`, `beep`, `static`, `engine`, `whoosh`, `click`). Голос по рации: `self.voiceover("Okay, Joe.", voice="en-US-GuyNeural", radio=True)`. Темп голоса edge: переменная `YT_EDGE_RATE`, например `-10%`.

Серия из нескольких частей: `episodes/apollo13.py` (классы `Part1TheBang` … `Part5Blackout`, общий таймер миссии и шапка «PART n/5»).

Вертикальные ролики (`--shorts`): кадр 4.5 × 8 единиц Manim. Пример истории: `episodes/the_empty_seat.py`.

## Структура

```
yt/            движок: озвучка, субтитры, базовая сцена, стиль канала
episodes/      ролики, один файл на видео
music/         твои треки (в git не попадают)
render.py      рендер, музыка, Shorts
output/        готовые mp4 и srt (в git не попадают)
```
