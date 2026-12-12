"""The 47 Ronin - a story of loyalty, revenge and honor. 3-part Shorts series (~1 min each).

Ukiyo-e inspired look: washi paper, ink, vermilion, indigo night, snow and sakura.
Render (preview / final):
  python render.py episodes/forty_seven_ronin.py Part1TheSword --shorts --burn-subs --preview
  python render.py episodes/forty_seven_ronin.py Part1TheSword --shorts --burn-subs
Parts: Part1TheSword, Part2TheLongGame, Part3TheSnowNight
"""
from __future__ import annotations

import numpy as np
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, PI, Arc, Circle, Create, Dot, Ellipse, FadeIn,
                   FadeOut, Flash, GrowFromCenter, Group, Indicate, LaggedStart, Line,
                   ParametricFunction, Polygon, Rectangle, RoundedRectangle, Text, ValueTracker,
                   VGroup, Wiggle, Write, config, linear, rate_functions, there_and_back)

from yt import VoiceoverScene
from yt.shapes import backdrop, glow, live_text, rect

# ---------------------------------------------------------------- palette
WASHI = "#EFE3CC"
WASHI_DARK = "#D9C9A8"
INK = "#1B1A1F"
INDIGO = "#1C2A4A"
NIGHT = "#0C1322"
VERMILION = "#C8372D"
GOLD = "#C9A44B"
PINE = "#2F5D3A"
SNOW = "#F5F7FA"
WOOD = "#6B4A2E"
STONE = "#8A8F98"
SKIN = "#E9C9A3"
SAKURA = "#F2B5C4"
VOICE = "en-US-GuyNeural"
SERIF = "FreeSerif"
SANS = "Inter"
KANJI = "IPAGothic"
RNG = np.random.default_rng(47)


def P(x, y):
    return np.array([x, y, 0.0])


def txt(s, size=36, color=INK, weight="BOLD", font=SERIF):
    return Text(s, font=font, weight=weight, font_size=size, color=color)


def fit(m, width=4.1):
    if m.width > width:
        m.scale_to_fit_width(width)
    return m


def kanji(ch, size=200, color=VERMILION):
    return Text(ch, font=KANJI, font_size=size, color=color)


# ---------------------------------------------------------------- artwork
def paper():
    """Washi background with faint fibres."""
    base = backdrop(WASHI)
    fibres = VGroup(*[Line(P(x, y), P(x + RNG.uniform(0.2, 0.7), y + RNG.uniform(-0.05, 0.05)),
                           stroke_color=WASHI_DARK, stroke_width=1.2, stroke_opacity=0.6)
                      for x, y in zip(RNG.uniform(-2.4, 2.2, 70), RNG.uniform(-4, 4, 70))])
    return VGroup(base, fibres)


def night():
    return VGroup(backdrop(NIGHT), glow(P(1.3, 3.0), "#AFC2E6", (0.35, 0.7, 1.2), (0.6, 0.12, 0.05)),
                  Circle(radius=0.3, fill_color="#E8EEF8", fill_opacity=1, stroke_width=0).move_to(P(1.3, 3.0)))


def sun(r=1.3, center=P(0, 1.2)):
    return Circle(radius=r, fill_color=VERMILION, fill_opacity=1, stroke_width=0).move_to(center)


def samurai(robe=INDIGO, shoulders=None, hair=INK, hat=False, old=False, crest=False, raid=False):
    """Standing samurai, front view, feet at the origin, ~2.3 units tall."""
    shoulders = shoulders or robe
    hakama = Polygon(P(-0.5, 0), P(0.5, 0), P(0.3, 1.0), P(-0.3, 1.0), fill_color=robe, fill_opacity=1,
                     stroke_width=0)
    split = Line(P(0, 0), P(0, 0.7), stroke_color=INK, stroke_width=2, stroke_opacity=0.5)
    body = rect(-0.28, 0.95, 0.28, 1.7, robe)
    collar = Polygon(P(-0.12, 1.7), P(0.12, 1.7), P(0, 1.42), fill_color=WASHI, fill_opacity=1, stroke_width=0)
    if raid:   # the ronin's raid coats: black with white mountain-stripe hems
        wings = rect(-0.45, 1.4, 0.45, 1.72, INK)
        hem = VGroup(*[Polygon(P(x, 1.4), P(x + 0.09, 1.52), P(x + 0.18, 1.4), fill_color=SNOW, fill_opacity=1,
                               stroke_width=0) for x in np.arange(-0.45, 0.4, 0.18)])
        wings = VGroup(wings, hem)
    else:      # kamishimo: stiff winged shoulders
        wings = Polygon(P(-0.62, 1.78), P(0.62, 1.78), P(0.3, 1.35), P(-0.3, 1.35), fill_color=shoulders,
                        fill_opacity=1, stroke_width=0)
    head = Circle(radius=0.22, fill_color=SKIN, fill_opacity=1, stroke_width=0).move_to(P(0, 1.98))
    side_hair = Arc(radius=0.22, start_angle=PI * 0.15, angle=PI * 0.7, stroke_color=STONE if old else hair,
                    stroke_width=9).move_to(P(0, 2.07))
    top = rect(-0.05, 2.18, 0.05, 2.36, STONE if old else hair)      # chonmage topknot
    parts = [hakama, split, body, collar, wings, head, side_hair, top]
    if hat:    # tall court cap
        parts.append(RoundedRectangle(width=0.3, height=0.5, corner_radius=0.08, fill_color=INK, fill_opacity=1,
                                      stroke_width=0).move_to(P(0, 2.38)))
    if crest:
        parts.append(VGroup(Circle(radius=0.08, fill_color=WASHI, fill_opacity=1, stroke_width=0),
                            Circle(radius=0.035, fill_color=INK, fill_opacity=1, stroke_width=0)).move_to(P(-0.17, 1.55)))
    eyes = VGroup(Line(P(-0.1, 2.0), P(-0.04, 2.0), stroke_color=INK, stroke_width=2),
                  Line(P(0.04, 2.0), P(0.1, 2.0), stroke_color=INK, stroke_width=2))
    parts.append(eyes)
    return VGroup(*parts)


def katana(length=1.8, color="#D9DDE3"):
    blade = ParametricFunction(lambda t: P(length * t, 0.08 * t * t), t_range=[0, 1, 0.02],
                               stroke_color=color, stroke_width=6)
    tsuba = Ellipse(width=0.08, height=0.28, fill_color=GOLD, fill_opacity=1, stroke_width=0).move_to(P(-0.02, 0))
    grip = rect(-0.5, -0.045, -0.05, 0.045, INK)
    wrap = VGroup(*[Line(P(x, -0.045), P(x + 0.08, 0.045), stroke_color=GOLD, stroke_width=1.5)
                    for x in np.arange(-0.48, -0.1, 0.09)])
    return VGroup(grip, wrap, tsuba, blade)


def castle(color=SNOW):
    base = Polygon(P(-1.4, 0), P(1.4, 0), P(1.05, 0.7), P(-1.05, 0.7), fill_color=STONE, fill_opacity=1, stroke_width=0)
    tiers = VGroup()
    y = 0.7
    for w in (1.7, 1.25, 0.85):
        wall = rect(-w / 2, y, w / 2, y + 0.42, color)
        roof = Polygon(P(-w / 2 - 0.3, y + 0.42), P(w / 2 + 0.3, y + 0.42), P(w / 2 + 0.38, y + 0.52),
                       P(w / 4, y + 0.72), P(-w / 4, y + 0.72), P(-w / 2 - 0.38, y + 0.52),
                       fill_color=INK, fill_opacity=1, stroke_width=0)
        windows = VGroup(*[rect(x - 0.04, y + 0.12, x + 0.04, y + 0.28, INK) for x in np.linspace(-w / 3, w / 3, 3)])
        tiers.add(VGroup(wall, windows, roof))
        y += 0.72
    finial = VGroup(*[Polygon(P(sx * 0.12, y), P(sx * 0.2, y + 0.2), P(sx * 0.05, y + 0.05), fill_color=GOLD,
                              fill_opacity=1, stroke_width=0) for sx in (-1, 1)])
    return VGroup(base, tiers, finial)


def corridor():
    """One-point perspective of a long palace corridor with painted pines."""
    g = VGroup(backdrop("#3A2A1E"))
    vp = P(0, 1.2)
    floor = Polygon(P(-2.4, -2.2), P(2.4, -2.2), P(0.35, 0.95), P(-0.35, 0.95), fill_color="#7A5634",
                    fill_opacity=1, stroke_width=0)
    boards = VGroup(*[Line(P(x, -2.2), vp + (P(x, -2.2) - vp) * 0.22, stroke_color="#5E4128", stroke_width=2)
                      for x in np.linspace(-2.2, 2.2, 9)])
    g.add(floor, boards)
    for side in (-1, 1):
        for k in range(5):
            near = 1 - k * 0.18
            x0 = side * 2.4 * near
            x1 = side * 2.4 * (near - 0.16)
            top, bot = 1.2 + 2.6 * near, 1.2 - 3.4 * near
            top2, bot2 = 1.2 + 2.6 * (near - 0.16), 1.2 - 3.4 * (near - 0.16)
            panel = Polygon(P(x0, top), P(x1, top2), P(x1, bot2), P(x0, bot), fill_color="#E8D9B8",
                            fill_opacity=1, stroke_color=WOOD, stroke_width=3)
            pine = Ellipse(width=abs(x1 - x0) * 0.6, height=(top - bot) * 0.12, fill_color=PINE, fill_opacity=0.85,
                           stroke_width=0).move_to(P((x0 + x1) / 2, (top + bot) / 2 + 0.3 * near))
            g.add(panel, pine)
    return g


def falling(n, color, size, speed, drift, spin=0.0, box=(-2.4, -4.2, 2.4, 4.2), seed=1, shape="dot"):
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    parts = VGroup()
    for _ in range(n):
        if shape == "petal":
            m = Ellipse(width=size * 1.6, height=size, fill_color=color, fill_opacity=0.9, stroke_width=0)
        else:
            m = Dot(radius=rng.uniform(size * 0.5, size), color=color, fill_opacity=rng.uniform(0.6, 1))
        parts.add(m.move_to(P(rng.uniform(x0, x1), rng.uniform(y0, y1))))

    def update(g, dt):
        for m in g:
            m.shift([drift * dt + 0.15 * np.sin(m.get_center()[1] * 2) * dt, -speed * dt, 0])
            if spin:
                m.rotate(spin * dt)
            if m.get_center()[1] < y0:
                m.move_to(P(rng.uniform(x0, x1), y1))
    parts.add_updater(update)
    return parts


def snowfall(n=70, seed=3):
    return falling(n, SNOW, 0.035, 0.5, 0.1, seed=seed)


def sakura(n=26, seed=5):
    return falling(n, SAKURA, 0.09, 0.6, 0.25, spin=1.5, seed=seed, shape="petal")


def lantern(color=VERMILION, label=None):
    body = Ellipse(width=0.55, height=0.75, fill_color=color, fill_opacity=1, stroke_width=0)
    ribs = VGroup(*[Line(P(-0.25 + 0.03 * abs(y) * 6, y), P(0.25 - 0.03 * abs(y) * 6, y), stroke_color=INK,
                         stroke_width=1.5, stroke_opacity=0.5) for y in (-0.2, 0, 0.2)])
    caps = VGroup(rect(-0.16, 0.34, 0.16, 0.42, INK), rect(-0.16, -0.42, 0.16, -0.34, INK))
    g = VGroup(glow(ORIGIN, "#FFB86B", (0.5, 0.9), (0.18, 0.06)), body, ribs, caps)
    if label:
        g.add(Text(label, font=KANJI, font_size=22, color=INK).move_to(ORIGIN))
    return g


def sake():
    bottle = Polygon(P(-0.08, 0.55), P(0.08, 0.55), P(0.1, 0.4), P(0.28, 0.1), P(0.25, -0.3), P(-0.25, -0.3),
                     P(-0.28, 0.1), P(-0.1, 0.4), fill_color=SNOW, fill_opacity=1, stroke_width=0)
    band = rect(-0.27, -0.05, 0.27, 0.05, INDIGO)
    cup = Polygon(P(0.45, -0.3), P(0.75, -0.3), P(0.8, -0.12), P(0.4, -0.12), fill_color=VERMILION, fill_opacity=1,
                  stroke_width=0)
    return VGroup(bottle, band, cup)


def eyes_in_dark(n=4, seed=8):
    rng = np.random.default_rng(seed)
    g = VGroup()
    for _ in range(n):
        c = P(rng.uniform(-1.8, 1.8), rng.uniform(-1.4, 2.4))
        for dx in (-0.12, 0.12):
            g.add(Ellipse(width=0.16, height=0.08, fill_color="#F2E6B8", fill_opacity=1, stroke_width=0).move_to(c + P(dx, 0)),
                  Dot(c + P(dx, 0), radius=0.025, color=INK))
    return g


def mansion(snow=True):
    wall = rect(-2.4, -1.4, 2.4, -0.2, "#D8D2C4")
    base = rect(-2.4, -1.6, 2.4, -1.4, STONE)
    cap = Polygon(P(-2.5, -0.2), P(2.5, -0.2), P(2.4, 0.05), P(-2.4, 0.05), fill_color=INK, fill_opacity=1, stroke_width=0)
    gate = VGroup(rect(-0.8, -1.4, 0.8, 0.5, WOOD), Line(P(0, -1.4), P(0, 0.5), stroke_color=INK, stroke_width=3),
                  Polygon(P(-1.1, 0.5), P(1.1, 0.5), P(0.8, 0.95), P(-0.8, 0.95), fill_color=INK, fill_opacity=1,
                          stroke_width=0))
    studs = VGroup(*[Dot(P(x, y), radius=0.03, color=GOLD) for x in (-0.55, -0.25, 0.25, 0.55) for y in (-0.9, -0.2)])
    roof = Polygon(P(-2.0, 0.6), P(2.0, 0.6), P(1.6, 1.4), P(-1.6, 1.4), fill_color="#2A2A30", fill_opacity=1, stroke_width=0)
    g = VGroup(roof, wall, base, cap, gate, studs)
    if snow:
        g.add(Polygon(P(-2.5, 0.05), P(2.5, 0.05), P(2.4, 0.13), P(-2.4, 0.13), fill_color=SNOW, fill_opacity=1, stroke_width=0),
              Polygon(P(-1.1, 0.95), P(1.1, 0.95), P(0.8, 1.05), P(-0.8, 1.05), fill_color=SNOW, fill_opacity=1, stroke_width=0),
              Polygon(P(-1.6, 1.4), P(1.6, 1.4), P(1.5, 1.5), P(-1.5, 1.5), fill_color=SNOW, fill_opacity=1, stroke_width=0))
    return g


def gravestones(n=7, color="#9AA0A8"):
    g = VGroup()
    for i in range(n):
        x = -2.0 + i * 4.0 / (n - 1)
        h = 0.9 + 0.15 * (i % 2)
        stone = VGroup(rect(x - 0.18, -1.3, x + 0.18, -1.3 + h, color),
                       Polygon(P(x - 0.2, -1.3 + h), P(x + 0.2, -1.3 + h), P(x, -1.3 + h + 0.15), fill_color=color,
                               fill_opacity=1, stroke_width=0),
                       rect(x - 0.28, -1.45, x + 0.28, -1.3, "#6E737C"))
        g.add(stone)
    return g


def incense(x, y, seed=0):
    phase = [seed * 1.3]

    def curve():
        return ParametricFunction(lambda t: P(x + 0.08 * np.sin(6 * t + phase[0]) * t, y + 1.1 * t), t_range=[0, 1, 0.03],
                                  stroke_color=SNOW, stroke_width=2).set_stroke(opacity=[0.6, 0])
    smoke = curve()

    def upd(m, dt):
        phase[0] += dt * 1.5
        m.become(curve())
    smoke.add_updater(upd)
    stick = Line(P(x, y - 0.25), P(x, y), stroke_color=VERMILION, stroke_width=3)
    ember = Dot(P(x, y), radius=0.025, color="#FF8A3D")
    return VGroup(stick, ember, smoke)


def bundle():
    cloth = Circle(radius=0.32, fill_color=SNOW, fill_opacity=1, stroke_width=0)
    knot = VGroup(Ellipse(width=0.3, height=0.14, fill_color=SNOW, fill_opacity=1, stroke_width=0).move_to(P(-0.12, 0.33)).rotate(0.5),
                  Ellipse(width=0.3, height=0.14, fill_color=SNOW, fill_opacity=1, stroke_width=0).move_to(P(0.12, 0.33)).rotate(-0.5))
    folds = VGroup(*[Arc(radius=0.2, start_angle=a, angle=0.8, stroke_color=WASHI_DARK, stroke_width=2) for a in (3.5, 5.0)])
    return VGroup(cloth, knot, folds)


def scales(left="LAW", right="LOYALTY"):
    gold = GOLD
    beam = Line(P(-1.2, 0.6), P(1.2, 0.6), stroke_color=gold, stroke_width=6)
    post = Line(P(0, -0.8), P(0, 0.75), stroke_color=gold, stroke_width=8)
    foot = Polygon(P(-0.45, -0.8), P(0.45, -0.8), P(0, -0.55), fill_color=gold, fill_opacity=1, stroke_width=0)
    pans = VGroup()
    for sx, word in ((-1, left), (1, right)):
        pan = VGroup(Line(P(sx * 1.2, 0.6), P(sx * 1.2 - 0.32, -0.1), stroke_color=gold, stroke_width=3),
                     Line(P(sx * 1.2, 0.6), P(sx * 1.2 + 0.32, -0.1), stroke_color=gold, stroke_width=3),
                     Arc(radius=0.36, start_angle=PI, angle=PI, stroke_color=gold, stroke_width=6).move_to(P(sx * 1.2, -0.2)),
                     txt(word, 26, SNOW, font=SANS).move_to(P(sx * 1.2, -0.6)))
        pans.add(pan)
    return VGroup(post, foot, beam, pans)


def bubble(text, tail=1, color=SNOW):
    t = txt(text, 28, INK, font=SANS)
    box = RoundedRectangle(width=t.width + 0.45, height=t.height + 0.4, corner_radius=0.2, fill_color=color,
                           fill_opacity=1, stroke_width=0)
    tip = Polygon(P(tail * 0.2, -box.height / 2 + 0.02), P(tail * 0.5, -box.height / 2 + 0.02),
                  P(tail * 0.3, -box.height / 2 - 0.25), fill_color=color, fill_opacity=1, stroke_width=0)
    return fit(VGroup(box, tip, t.move_to(box)), 4.0)


def ronin_crowd(n=47, cols=8, color=INK, size=0.22):
    g = VGroup()
    for i in range(n):
        r, c = divmod(i, cols)
        x = (c - (cols - 1) / 2) * size * 2.1
        y = -r * size * 2.6
        g.add(VGroup(Circle(radius=size * 0.38, fill_color=color, fill_opacity=1, stroke_width=0).move_to(P(x, y + size * 1.05)),
                     Polygon(P(x - size * 0.55, y - size * 0.6), P(x + size * 0.55, y - size * 0.6),
                             P(x + size * 0.35, y + size * 0.65), P(x - size * 0.35, y + size * 0.65),
                             fill_color=color, fill_opacity=1, stroke_width=0)))
    return g


# ---------------------------------------------------------------- series base
class RoninPart(VoiceoverScene):
    subtitle_chars = 24
    part = 0
    title = ""
    next_title: str | None = None
    drums = (0.0, None)          # taiko from the very first second: tension all the way
    hook_say = ""                # cold open: the most gripping line, before the story starts
    hook_sub: str | None = None
    hook_big = "47"              # big symbol of the hook (number or kanji)
    hook_label = ""

    def voiceover(self, text, **kw):
        kw.setdefault("voice", VOICE)
        kw.setdefault("rate", "+16%")
        kw.setdefault("pad", 0.3)
        return super().voiceover(text, **kw)

    def construct(self):
        if config.frame_width > config.frame_height:
            raise SystemExit("Render with --shorts: this series is vertical (9:16).")
        self.mutes = []
        self.tense_windows, self._tense_from = [], None
        self.chrome()
        self.tense_on()
        self.hook()
        self.story()
        self.ending()
        d0, d1 = self.drums
        self.tense_off()
        self.add_music("koto", gain=-15, mute=tuple(self.mutes), tension=1.0, tense=tuple(self.tense_windows))
        self.add_ambience("wind", gain=-30)

    def chrome(self):
        badge_t = txt(f"PART {self.part}/3", 20, WASHI, font=SANS)
        badge = VGroup(RoundedRectangle(width=badge_t.width + 0.3, height=0.36, corner_radius=0.05,
                                        fill_color=VERMILION, fill_opacity=1, stroke_width=0), badge_t)
        badge_t.move_to(badge[0])
        badge.move_to(P(-2.1, 3.62), aligned_edge=LEFT)
        series = txt("THE 47 RONIN", 20, GOLD, font=SANS).move_to(P(2.1, 3.62), aligned_edge=RIGHT)
        title = fit(txt(self.title, 44, SNOW), 4.2).move_to(P(-2.1, 3.08), aligned_edge=LEFT)
        scrim = rect(-2.4, 2.7, 2.4, 4.1, INK, opacity=0.6).set_z_index(9)
        self.header = VGroup(badge, series, title).set_z_index(10)
        self.add(scrim, self.header)

    def tense_on(self):
        """Tense music (heartbeat, drone, ticking, taiko) from now on."""
        if self._tense_from is None:
            self._tense_from = self.now

    def tense_off(self):
        """Back to the calm koto from now on."""
        if self._tense_from is not None:
            self.tense_windows.append((round(self._tense_from, 1), round(self.now, 1)))
            self._tense_from = None

    def hook(self):
        """3-5 s cold open: 47 red silhouettes, a big symbol, a sword slash."""
        dark = backdrop(INK)
        crowd = ronin_crowd(47, 8, VERMILION).scale(0.7).move_to(P(0, -0.9)).set_opacity(0.3)
        if self.hook_big.isdigit():
            big = txt(self.hook_big, 170, VERMILION, font=SERIF)
        else:
            big = kanji(self.hook_big, 230, VERMILION)
        big.move_to(P(0, 1.2))
        label = txt(self.hook_label, 30, SNOW, font=SANS).next_to(big, DOWN, buff=0.15) if self.hook_label else VGroup()
        slash = Line(P(-2.4, 2.6), P(2.4, -0.6), stroke_color=SNOW, stroke_width=8)
        with self.voiceover(self.hook_say, rate="+14%", sub=self.hook_sub) as vo:
            self.add(dark)
            self.sfx("taiko", gain=-3)
            self.play(FadeIn(big, scale=1.6), LaggedStart(*[FadeIn(r) for r in crowd], lag_ratio=0.01),
                      run_time=0.8)
            if self.hook_label:
                self.play(FadeIn(label, shift=UP * 0.15), run_time=0.3)
            self.wait(max(0.1, vo.duration * 0.6 - 1.1))
            self.sfx("sword", gain=-6)
            self.play(Create(slash), big.animate.set_color(SNOW), run_time=0.15)
            self.play(FadeOut(slash), big.animate.set_color(VERMILION), crowd.animate.set_opacity(0.6),
                      run_time=max(0.3, vo.duration * 0.4 - 0.15))
        self.clear(0.3)

    def clear(self, run_time=0.4, keep=()):
        keep_ids = {id(m) for m in keep}
        gone = [m for m in self.mobjects if m.z_index < 9 and id(m) not in keep_ids]
        for m in gone:
            m.clear_updaters()
        if gone:
            self.play(FadeOut(Group(*gone)), run_time=run_time)

    def ending(self):
        if not self.next_title:
            return
        black = backdrop(INK).set_z_index(30)
        self.add(black)
        self.sfx("taiko", gain=-4)
        self.wait(0.4)
        nxt = VGroup(txt("NEXT", 26, STONE, font=SANS), txt(f"PART {self.part + 1}", 56, VERMILION),
                     fit(txt(self.next_title, 40, SNOW), 4.0)).arrange(DOWN, buff=0.15).set_z_index(31)
        self.play(FadeIn(nxt, shift=UP * 0.2), run_time=0.4)
        self.wait(1.2)


# ======================================================================== PART 1
class Part1TheSword(RoninPart):
    part, title, next_title = 1, "THE SWORD", "THE LONG GAME"
    hook_say = "Forty-seven samurai. One target. And a revenge... that took two years."
    hook_sub = "47 samurai. One target. And a revenge... that took two years."
    hook_big, hook_label = "47", "SAMURAI"

    def story(self):
        bg = paper()
        red_sun = sun(1.25, P(0, 1.6))
        edo = castle().scale(0.95).move_to(P(0, 0.4))
        year = txt("EDO, JAPAN · 1701", 30, INK, font=SANS).move_to(P(0, -1.2))
        self.tense_off()
        with self.voiceover("Japan, 1701. Inside the Shogun's castle, drawing a sword was a crime punishable "
                            "by death.", rate="+8%") as vo:
            self.add(bg)
            self.play(FadeIn(bg), GrowFromCenter(red_sun), run_time=0.8)
            self.play(FadeIn(edo, shift=UP * 0.3), FadeIn(year), run_time=0.8)
            self.wait(max(0.1, vo.duration - 1.6))

        hall = corridor()
        asano = samurai(INDIGO, VERMILION).scale(0.95).move_to(P(-1.1, -1.05), aligned_edge=DOWN)
        kira = samurai("#5B3F6B", "#5B3F6B", hat=True, old=True).scale(0.85).move_to(P(1.15, -0.95), aligned_edge=DOWN)
        names = VGroup(txt("LORD ASANO", 22, SNOW, font=SANS).next_to(asano, DOWN, buff=0.12),
                       txt("KIRA", 22, SNOW, font=SANS).next_to(kira, DOWN, buff=0.12))
        blade = katana(1.0).scale(0.9).rotate(0.6).move_to(P(-0.45, 0.25))
        self.tense_on()
        with self.voiceover("Lord Asano knew that. He drew it anyway.", rate="+4%") as vo:
            self.clear(0.4)
            self.add(hall)
            self.play(FadeIn(hall), FadeIn(asano), FadeIn(kira), FadeIn(names), run_time=0.8)
            self.wait(max(0.1, vo.duration * 0.6 - 0.8))
            self.sfx("sword", gain=-6)
            self.play(FadeIn(blade, shift=RIGHT * 0.3), run_time=0.35)

        bubble_k = bubble("...", tail=1).next_to(kira, UP, buff=0.15)
        with self.voiceover("His target: Kira, a powerful court official who, by many accounts, had humiliated "
                            "him for weeks.") as vo:
            self.play(Indicate(kira, color="#8B6FA0", scale_factor=1.05), run_time=0.8)
            self.play(FadeIn(bubble_k, scale=0.6), run_time=0.4)
            self.wait(max(0.1, vo.duration - 1.2))

        slash = Line(P(-0.4, 1.4), P(1.6, -0.2), stroke_color=VERMILION, stroke_width=10)
        with self.voiceover("The blade only grazed him. But it didn't matter.") as vo:
            self.play(FadeOut(bubble_k), blade.animate.rotate(-1.3).shift(RIGHT * 0.9), run_time=0.25)
            self.sfx("taiko", gain=-6)
            self.play(Create(slash), run_time=0.15)
            self.play(FadeOut(slash), Wiggle(kira, scale_value=1.02, rotation_angle=0.05), run_time=0.6)
            self.wait(max(0.1, vo.duration - 1.0))

        mat = VGroup(rect(-1.6, -1.6, 1.6, -0.9, "#E3D6A8"), rect(-1.6, -1.6, 1.6, -1.52, "#3E5A3A"),
                     rect(-1.6, -0.98, 1.6, -0.9, "#3E5A3A"))
        kneel = VGroup(Ellipse(width=1.0, height=0.55, fill_color=SNOW, fill_opacity=1, stroke_width=0).move_to(P(0, -0.65)),
                       rect(-0.25, -0.5, 0.25, 0.25, SNOW),
                       Circle(radius=0.2, fill_color=SKIN, fill_opacity=1, stroke_width=0).move_to(P(0, 0.48)),
                       rect(-0.04, 0.66, 0.04, 0.8, INK))
        petals = sakura()
        same_day = txt("THE SAME DAY", 30, VERMILION, font=SANS).move_to(P(0, 2.3))
        self.tense_off()
        with self.voiceover("That same day, Asano was ordered to take his own life.", rate="+2%") as vo:
            self.clear(0.4)
            self.add(bg.copy())
            self.play(FadeIn(mat), FadeIn(kneel), FadeIn(same_day), run_time=0.7)
            self.add(petals)
            self.play(FadeIn(petals), run_time=max(0.4, vo.duration - 0.7))
        self.wait(0.4)
        self.play(kneel.animate.set_opacity(0), run_time=1.0)

        seal = VGroup(rect(-0.5, -0.5, 0.5, 0.5, VERMILION), Text("没収", font=KANJI, font_size=40, color=WASHI))
        seal[1].move_to(seal[0])
        lost = VGroup(txt("LANDS: TAKEN", 34, INK, font=SANS), txt("NAME: RUINED", 34, INK, font=SANS)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(P(0, 1.6))
        free = VGroup(txt("KIRA:", 34, INK, font=SANS), txt("UNPUNISHED", 40, VERMILION, font=SANS)
                      ).arrange(DOWN, buff=0.1).move_to(P(0, -0.4))
        with self.voiceover("His lands were taken. His family name, ruined. And Kira?") as vo:
            self.clear(0.3)
            bg2 = paper()
            self.add(bg2)
            self.play(FadeIn(bg2), run_time=0.2)
            self.play(FadeIn(lost[0], shift=RIGHT * 0.2), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.4 - 0.5))
            self.play(FadeIn(lost[1], shift=RIGHT * 0.2), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.3 - 0.5))
            self.play(FadeIn(free[0]), run_time=0.3)
        with self.voiceover("Walked away. Unpunished.", rate="+0%") as vo:
            self.play(FadeIn(free[1], scale=1.3), run_time=0.5)

        crowd = ronin_crowd(48, 8).scale(0.85).move_to(P(0, -0.1))
        word = VGroup(Text("浪人", font=KANJI, font_size=76, color=VERMILION),
                      txt("RONIN — SAMURAI WITHOUT A MASTER", 24, SNOW, font=SANS)).arrange(DOWN, buff=0.15)
        fit(word[1], 4.1)
        word.move_to(P(0, 2.05))
        with self.voiceover("His samurai lost everything. They became ronin: warriors with no master.") as vo:
            self.clear(0.3)
            dark = backdrop(INDIGO)
            self.add(dark)
            self.play(FadeIn(dark), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in crowd], lag_ratio=0.02), run_time=1.2)
            self.play(FadeIn(word), run_time=max(0.4, vo.duration - 1.5))

        with self.voiceover("Most of them simply moved on.") as vo:
            leaving = [r for i, r in enumerate(crowd) if i % 6 != 0]
            self.play(*[r.animate.set_opacity(0.12) for r in leaving], run_time=vo.duration * 0.8)
        stay = VGroup(*[r for i, r in enumerate(crowd) if i % 6 == 0])
        self.tense_on()
        with self.voiceover("But forty-seven did not.", rate="-4%", sub="But 47 did not.") as vo:
            self.play(stay.animate.set_color(VERMILION), run_time=0.6)
            self.sfx("taiko", gain=-6)
            big = txt("47", 120, VERMILION, font=SERIF).move_to(P(0, -1.2))
            self.play(FadeIn(big, scale=1.5), run_time=max(0.3, vo.duration - 0.6))

        oishi = samurai(INK, "#2B2B33", old=True, crest=True).scale(1.2).move_to(P(0, -1.2), aligned_edge=DOWN)
        loyal = kanji("忠", 260, VERMILION).set_opacity(0.85).move_to(P(0, 1.2))
        name = txt("OISHI KURANOSUKE", 24, SNOW, font=SANS).move_to(P(0, -1.5))
        with self.voiceover("Their leader, Oishi, made a silent promise. Kira would pay.", rate="+6%") as vo:
            self.clear(0.4)
            dark = backdrop(NIGHT)
            self.add(dark, loyal)
            self.play(FadeIn(dark), FadeIn(loyal, scale=0.9), run_time=0.7)
            self.play(FadeIn(oishi, shift=UP * 0.2), FadeIn(name), run_time=max(0.5, vo.duration - 0.7))
        with self.voiceover("But to keep that promise, he would first have to become a man nobody respected.",
                            rate="+2%") as vo:
            self.play(oishi.animate.set_opacity(0.35), loyal.animate.set_opacity(0.25), run_time=vo.duration * 0.9)


# ======================================================================== PART 2
class Part2TheLongGame(RoninPart):
    part, title, next_title = 2, "THE LONG GAME", "THE SNOW NIGHT"
    hook_say = "They waited two years to kill one man. And to fool him, their leader had to destroy his own name."
    hook_big, hook_label = "忍", "PATIENCE"

    def story(self):
        house = mansion(snow=False).scale(0.95).move_to(P(0, 0.35))
        guards = VGroup(*[samurai("#3B3B44", "#3B3B44").scale(0.45).move_to(P(x, -1.62), aligned_edge=DOWN)
                          for x in (-1.7, -1.1, 1.1, 1.7)])
        with self.voiceover("Kira was no fool. He knew revenge might come. So he hired guards, and sent spies "
                            "to watch Asano's men.") as vo:
            dark = backdrop(INDIGO)
            self.add(dark)
            self.play(FadeIn(dark), FadeIn(house), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.2) for g in guards], lag_ratio=0.25), run_time=1.2)
            spies = eyes_in_dark()
            self.wait(max(0.1, vo.duration * 0.6 - 1.9))
            self.play(FadeOut(house), FadeOut(guards), FadeIn(spies), run_time=max(0.5, vo.duration * 0.4))
        with self.voiceover("What they saw... surprised them.", rate="+2%") as vo:
            self.play(*[e.animate.stretch(1.4, 1) for e in spies], run_time=0.4)
            self.wait(max(0.1, vo.duration - 0.4))

        street = VGroup(backdrop("#2A1A22"), *[lantern(VERMILION).move_to(P(x, 2.3 - 0.1 * (i % 2)))
                                               for i, x in enumerate((-1.7, -0.6, 0.6, 1.7))])
        oishi = samurai(INK, "#2B2B33", old=True, crest=True).scale(1.1).rotate(0.12).move_to(P(-0.6, -1.6), aligned_edge=DOWN)
        drink = sake().scale(1.1).move_to(P(1.1, -0.9))
        kyoto = txt("KYOTO · PLEASURE QUARTER", 24, GOLD, font=SANS).move_to(P(0, 1.35))
        fit(kyoto)
        self.tense_off()
        with self.voiceover("Oishi, the proud chief of Asano's samurai, was drinking. Every night. In the "
                            "pleasure houses of Kyoto.") as vo:
            self.clear(0.4)
            self.add(street)
            self.play(FadeIn(street), FadeIn(kyoto), run_time=0.6)
            self.play(FadeIn(oishi), FadeIn(drink, shift=UP * 0.2), run_time=0.6)
            self.play(Wiggle(oishi, scale_value=1.0, rotation_angle=0.07, n_wiggles=3),
                      run_time=max(0.5, vo.duration - 1.2))

        laughs = VGroup(bubble("HA! SOME SAMURAI.", tail=1).move_to(P(-0.2, 1.3)),
                        bubble("NO HONOR LEFT.", tail=-1).move_to(P(0.6, 0.45)))
        for b in laughs:
            b.shift(RIGHT * (min(0, 2.15 - b.get_right()[0]) + max(0, -2.15 - b.get_left()[0])))
        family = VGroup(*[Circle(radius=r, fill_color=SNOW, fill_opacity=1, stroke_width=0) for r in (0.18, 0.14, 0.12)]
                        ).arrange(RIGHT, buff=0.25).move_to(P(1.3, 0.1))
        with self.voiceover("He even sent his wife and children away. People laughed at him. A samurai, "
                            "with no honor.") as vo:
            self.play(FadeOut(kyoto), FadeIn(family), run_time=0.4)
            self.play(family.animate.shift(RIGHT * 1.6).set_opacity(0), run_time=max(0.6, vo.duration * 0.35))
            for b in laughs:
                self.play(FadeIn(b, scale=0.7), run_time=0.35)
                self.wait(max(0.1, vo.duration * 0.25 - 0.35))

        legend = txt("LEGEND SAYS...", 26, GOLD, font=SANS).move_to(P(0, 2.4))
        spit = VGroup(*[Dot(P(0.1 + 0.08 * i, 0.7 - 0.05 * i), radius=0.035, color="#C9D6E3") for i in range(4)])
        stranger = samurai("#4A3A2A", "#4A3A2A").scale(1.0).move_to(P(1.4, -1.6), aligned_edge=DOWN)
        with self.voiceover("Legend says a stranger once spat on him in the street. And Oishi... did nothing.",
                            rate="+4%") as vo:
            self.play(FadeOut(laughs), FadeOut(drink), FadeIn(legend), FadeIn(stranger, shift=LEFT * 0.4), run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.35 - 0.6))
            self.play(LaggedStart(*[FadeIn(d, shift=LEFT * 0.2) for d in spit], lag_ratio=0.2), run_time=0.4)
            self.wait(max(0.1, vo.duration * 0.65 - 0.4))

        plan = VGroup(rect(-1.7, -1.4, 1.7, 1.6, "#E8D9B8"),
                      Rectangle(width=3.4, height=3.0, stroke_color=INK, stroke_width=4).move_to(P(0, 0.1)),
                      *[Rectangle(width=w, height=h, stroke_color=INK, stroke_width=2).move_to(P(x, y))
                        for x, y, w, h in ((-0.9, 0.9, 1.2, 0.9), (0.7, 0.9, 1.4, 0.9), (-0.6, -0.5, 1.8, 1.2),
                                           (1.0, -0.6, 0.9, 1.0))],
                      txt("KIRA'S HOUSE", 20, INK, font=SANS).move_to(P(0, 1.42)))
        swords = VGroup(*[katana(1.1).scale(0.7).rotate(a).move_to(P(x, -1.75)) for x, a in ((-0.9, 0.2), (0.9, -0.2))])
        self.tense_on()
        with self.voiceover("Meanwhile, the others quietly bought weapons, and studied the layout of Kira's house.") as vo:
            self.clear(0.4)
            bg = paper()
            self.add(bg)
            self.play(FadeIn(bg), FadeIn(plan[0]), Create(plan[1]), run_time=0.7)
            self.play(LaggedStart(*[Create(r) for r in plan[2:6]], lag_ratio=0.3), FadeIn(plan[6]),
                      run_time=max(0.6, vo.duration * 0.6 - 0.7))
            self.sfx("sword", gain=-12)
            self.play(FadeIn(swords, shift=UP * 0.2), run_time=0.5)

        report = VGroup(rect(-1.4, -0.8, 1.4, 0.8, SNOW),
                        Text("異常なし", font=KANJI, font_size=46, color=INK).move_to(P(0, 0.15)),
                        txt("“NO THREAT.”", 28, VERMILION, font=SANS).move_to(P(0, -0.45))).move_to(P(0, 1.0))
        guards = VGroup(*[samurai("#3B3B44", "#3B3B44").scale(0.45).move_to(P(x, -1.62), aligned_edge=DOWN)
                          for x in (-1.7, -1.1, 1.1, 1.7)])
        self.tense_off()
        with self.voiceover("The spies reported back: no threat. Slowly, Kira's guard relaxed.") as vo:
            self.clear(0.3)
            dark = backdrop(INDIGO)
            self.add(dark)
            self.play(FadeIn(dark), FadeIn(report, scale=0.9), FadeIn(guards), run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.5 - 0.6))
            self.play(*[g.animate.shift(DOWN * 0.15).set_opacity(0.3) for g in guards], run_time=max(0.5, vo.duration * 0.5))

        year = ValueTracker(1701)
        count = live_text(lambda: str(int(year.get_value())), size=110, color=SNOW, font=SERIF).move_to(P(0, 1.0))
        passed = txt("ALMOST TWO YEARS PASSED", 26, STONE, font=SANS).move_to(P(0, -0.1))
        fit(passed)
        with self.voiceover("Almost two years passed.", sub="Almost two years passed.") as vo:
            self.clear(0.3)
            self.play(FadeIn(count), run_time=0.3)
            self.play(year.animate.set_value(1702.99), FadeIn(passed), run_time=max(0.6, vo.duration), rate_func=linear)

        snow = snowfall()
        when = txt("12TH MONTH · 1702", 28, SNOW, font=SANS).move_to(P(0, 2.3))
        armor = VGroup(*[samurai(INK, raid=True).scale(0.55).move_to(P(x, -1.6), aligned_edge=DOWN)
                         for x in np.linspace(-1.8, 1.8, 7)])
        self.tense_on()
        with self.voiceover("Then, on a freezing winter night, with snow covering Edo...", rate="+0%") as vo:
            self.clear(0.4)
            sky = night()
            self.add(sky, snow)
            self.play(FadeIn(sky), FadeIn(when), run_time=0.8)
            self.wait(max(0.1, vo.duration - 0.8))
        self.mutes.append((round(self.now - 0.2, 1), round(self.now + 6, 1)))
        with self.voiceover("forty-seven men put on their armor.", rate="-4%", sub="47 men put on their armor.") as vo:
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.3) for a in armor], lag_ratio=0.12),
                      run_time=vo.duration * 0.9)
            self.sfx("taiko", gain=-3)


# ======================================================================== PART 3
class Part3TheSnowNight(RoninPart):
    part, title, next_title = 3, "THE SNOW NIGHT", None
    hook_say = "Two years of waiting. Forty-seven samurai. And tonight... they finally take their revenge."
    hook_sub = "Two years of waiting. 47 samurai. And tonight... they finally take their revenge."
    hook_big, hook_label = "仇", "REVENGE"

    def voiceover(self, text, **kw):
        kw.setdefault("rate", "+19%")
        return super().voiceover(text, **kw)

    def story(self):
        snow = snowfall(80)
        house = mansion().scale(0.95).move_to(P(0, 0.35))
        sky = night()

        compound = VGroup(rect(-1.6, -1.3, 1.6, 1.9, "#2A3550"),
                          Rectangle(width=3.2, height=3.2, stroke_color=SNOW, stroke_width=4).move_to(P(0, 0.3)))
        front = txt("FRONT GATE", 22, SNOW, font=SANS).move_to(P(0, 2.25))
        back = txt("BACK GATE", 22, SNOW, font=SANS).move_to(P(0, -1.65))
        group_a = VGroup(*[Dot(P(-0.6 + 0.12 * (i % 10), 2.7 - 0.12 * (i // 10)), radius=0.045, color=VERMILION) for i in range(23)])
        group_b = VGroup(*[Dot(P(-0.6 + 0.12 * (i % 10), -2.1 - 0.12 * (i // 10)), radius=0.045, color=VERMILION) for i in range(24)])
        with self.voiceover("Just before dawn, they struck Kira's mansion. Front gate, and back.", rate="+16%") as vo:
            self.add(sky, snow)
            self.play(FadeIn(sky), FadeIn(house), run_time=0.5)
            self.sfx("taiko", gain=-4)
            self.play(Wiggle(house, scale_value=1.02, rotation_angle=0.01), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.45 - 1.0))
            self.play(FadeOut(house), FadeIn(compound), FadeIn(front), FadeIn(back), FadeIn(group_a), FadeIn(group_b),
                      run_time=0.4)
            self.play(group_a.animate.shift(DOWN * 0.9), group_b.animate.shift(UP * 0.9),
                      run_time=max(0.5, vo.duration * 0.55 - 0.4))

        rule = VGroup(txt("ONE RULE:", 30, GOLD, font=SANS),
                      fit(txt("SPARE THE WOMEN, THE CHILDREN,", 26, SNOW, font=SANS)),
                      fit(txt("AND ANYONE WHO DOES NOT FIGHT.", 26, SNOW, font=SANS))).arrange(DOWN, buff=0.15)
        rule.move_to(P(0, 0.4))
        with self.voiceover("Their orders: spare the women, the children, and anyone who doesn't fight.") as vo:
            self.clear(0.3, keep=[sky, snow])
            card = RoundedRectangle(width=4.2, height=2.0, corner_radius=0.1, fill_color=INK, fill_opacity=0.85,
                                    stroke_color=GOLD, stroke_width=2).move_to(rule)
            self.play(FadeIn(card), LaggedStart(*[FadeIn(l, shift=UP * 0.1) for l in rule], lag_ratio=0.4),
                      run_time=max(0.6, vo.duration * 0.8))

        bedding = VGroup(rect(-1.4, -0.9, 1.4, -0.4, SNOW), rect(-1.4, -0.4, -0.8, -0.2, "#E8D9B8"),
                         Ellipse(width=2.2, height=0.3, fill_color=WASHI_DARK, fill_opacity=1, stroke_width=0).move_to(P(0.2, -0.55)))
        warm = VGroup(*[ParametricFunction(lambda t, x=x: P(x + 0.06 * np.sin(8 * t), -0.3 + 0.8 * t), t_range=[0, 1, 0.05],
                                           stroke_color="#FF9A5A", stroke_width=3).set_stroke(opacity=[0.8, 0])
                        for x in (-0.4, 0.1, 0.6)])
        with self.voiceover("They searched every room. Kira was gone. But his bed... was still warm.", rate="+10%") as vo:
            self.clear(0.3)
            room = backdrop("#2B2118")
            self.add(room)
            self.play(FadeIn(room), FadeIn(bedding), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.6 - 0.5))
            self.play(LaggedStart(*[Create(w) for w in warm], lag_ratio=0.3), run_time=max(0.5, vo.duration * 0.4))

        shed = VGroup(rect(-1.2, -1.5, 1.2, 0.6, "#3B2A1E"),
                      Polygon(P(-1.45, 0.6), P(1.45, 0.6), P(0, 1.4), fill_color="#241A12", fill_opacity=1, stroke_width=0),
                      rect(-0.45, -1.5, 0.45, 0.1, "#0A0705"))
        sliver = Polygon(P(-0.45, -1.5), P(-0.25, -1.5), P(-0.25, 0.1), P(-0.45, 0.1), fill_color="#FFB86B",
                         fill_opacity=0.5, stroke_width=0)
        eyes = VGroup(*[Ellipse(width=0.1, height=0.05, fill_color=SNOW, fill_opacity=1, stroke_width=0).move_to(P(dx, -0.5))
                        for dx in (-0.08, 0.08)])
        lamp = lantern(VERMILION).scale(0.8).move_to(P(-1.6, 0.0))
        with self.voiceover("Finally, hiding in a charcoal shed, they found him.", rate="+6%") as vo:
            self.clear(0.3)
            sky2 = night()
            self.add(sky2, snowfall(40, seed=9))
            self.play(FadeIn(sky2), FadeIn(shed), FadeIn(lamp), run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.6 - 0.6))
            self.play(FadeIn(sliver), FadeIn(eyes), run_time=0.5)

        offer = VGroup(txt("“DIE WITH HONOR.”", 36, SNOW, font=SANS), txt("KIRA SAID NOTHING.", 26, STONE, font=SANS)
                       ).arrange(DOWN, buff=0.25).move_to(P(0, 1.9))
        fit(offer)
        with self.voiceover("Oishi offered him an honorable death. Kira said nothing.") as vo:
            self.play(FadeIn(offer[0]), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.55 - 0.5))
            self.play(FadeIn(offer[1]), run_time=0.4)

        self.mutes.append((round(self.now, 1), round(self.now + 4.2, 1)))
        with self.voiceover("Legend says it ended with the same blade their lord had used.", rate="+0%") as vo:
            self.clear(0.3)
            white = backdrop(WASHI)
            blade = katana(2.4).move_to(P(0.3, 0.8))
            self.add(white)
            self.play(FadeIn(white), run_time=0.3)
            self.sfx("sword", gain=-4)
            self.play(FadeIn(blade, shift=RIGHT * 0.5), run_time=0.6)
            slash = Line(P(-2.4, 2.0), P(2.4, -0.4), stroke_color=VERMILION, stroke_width=14)
            self.wait(max(0.1, vo.duration * 0.3 - 0.9))
            self.sfx("taiko", gain=-2)
            self.play(Create(slash), run_time=0.15)
            self.play(FadeOut(slash), run_time=max(0.4, vo.duration * 0.7 - 0.15))

        temple_gate = VGroup(rect(-1.5, -1.5, -1.2, 0.8, VERMILION), rect(1.2, -1.5, 1.5, 0.8, VERMILION),
                             Polygon(P(-2.1, 0.8), P(2.1, 0.8), P(1.7, 1.3), P(-1.7, 1.3), fill_color=INK, fill_opacity=1,
                                     stroke_width=0),
                             rect(-1.6, 0.45, 1.6, 0.6, VERMILION))
        walkers = VGroup(*[samurai(INK, raid=True).scale(0.42).move_to(P(-3.4 + 0.45 * i, -1.6), aligned_edge=DOWN)
                           for i in range(6)])
        load = bundle().scale(0.6).next_to(walkers[-1], UP, buff=0.05)
        dawn = VGroup(backdrop("#E9B07A"), rect(-2.5, -4.2, 2.5, 0.2, "#F1D3A8", opacity=0.7))
        temple = txt("SENGAKU-JI TEMPLE", 24, INK, font=SANS).move_to(P(0, 2.2))
        self.tense_off()
        with self.voiceover("At sunrise, they carried his head to their master's grave.") as vo:
            self.clear(0.3)
            self.add(dawn)
            self.play(FadeIn(dawn), FadeIn(temple_gate), FadeIn(temple), run_time=0.6)
            self.play(FadeIn(walkers), FadeIn(load), run_time=0.4)
            self.play(VGroup(walkers, load).animate.shift(RIGHT * 2.0), run_time=max(0.6, vo.duration - 1.0), rate_func=linear)

        with self.voiceover("Then, they surrendered.", rate="+0%") as vo:
            self.play(*[w.animate.shift(DOWN * 0.08).set_opacity(0.6) for w in walkers], run_time=vo.duration * 0.8)

        sc = scales().move_to(P(0, 0.6))
        with self.voiceover("The Shogun was torn. They broke the law, but showed perfect loyalty.") as vo:
            self.clear(0.3)
            dark = backdrop(INDIGO)
            self.add(dark)
            self.play(FadeIn(dark), FadeIn(sc), run_time=0.6)
            self.play(sc[2].animate.rotate(0.15), sc[3][0].animate.shift(DOWN * 0.2), sc[3][1].animate.shift(UP * 0.2),
                      run_time=vo.duration * 0.4)
            self.play(sc[2].animate.rotate(-0.3), sc[3][0].animate.shift(UP * 0.4), sc[3][1].animate.shift(DOWN * 0.4),
                      run_time=max(0.5, vo.duration * 0.5 - 0.6))

        sticks = VGroup(*[Line(P(-1.9 + 0.17 * (i % 23), 0.2 - 0.9 * (i // 23)), P(-1.9 + 0.17 * (i % 23), 0.75 - 0.9 * (i // 23)),
                               stroke_color=VERMILION, stroke_width=3) for i in range(46)])
        embers = VGroup(*[Dot(s.get_end(), radius=0.03, color="#FF8A3D") for s in sticks])
        honor = VGroup(txt("ALLOWED TO DIE", 32, SNOW, font=SANS), txt("AS SAMURAI.", 44, GOLD)).arrange(DOWN, buff=0.1).move_to(P(0, 2.2))
        with self.voiceover("In the end, they were allowed to die as samurai. Forty-six of them, together.", rate="+8%",
                            sub="In the end, they were allowed to die as samurai. 46 of them, together.") as vo:
            self.clear(0.4)
            self.play(FadeIn(honor), run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.4 - 0.6))
            self.play(LaggedStart(*[FadeIn(VGroup(s, e)) for s, e in zip(sticks, embers)], lag_ratio=0.03),
                      run_time=max(0.6, vo.duration * 0.6))

        footnote = fit(txt("(The 47th had been sent away with a message, and was spared.)", 18, STONE, "MEDIUM", SANS), 4.1)
        footnote.move_to(P(0, -1.2))
        with self.voiceover("They were buried beside their lord.", rate="+2%") as vo:
            self.play(FadeOut(honor), FadeIn(footnote), run_time=0.5)
            stones = gravestones(7).move_to(P(0, -0.3))
            self.play(FadeOut(VGroup(sticks, embers)), FadeIn(stones, shift=UP * 0.2), run_time=max(0.5, vo.duration - 0.5))

        smoke = VGroup(*[incense(x, 0.55, i) for i, x in enumerate(np.linspace(-1.7, 1.7, 5))])
        today = txt("TODAY", 26, GOLD, font=SANS).move_to(P(0, 2.4))
        petals = sakura(18, seed=11)
        with self.voiceover("Three hundred years later, people still bring incense to their graves.", rate="+8%") as vo:
            self.play(FadeOut(footnote), FadeIn(today), run_time=0.4)
            self.add(smoke)
            self.sfx("bell", gain=-10)
            self.play(FadeIn(smoke), run_time=max(0.5, vo.duration - 0.4))

        self.mutes.append((round(self.now + 0.6, 1), round(self.now + 3.0, 1)))
        quote = VGroup(txt("Loyalty, it turns out...", 34, SNOW, "MEDIUM"), txt("is the one thing", 40, SNOW),
                       txt("that never dies.", 46, VERMILION)).arrange(DOWN, buff=0.18)
        for q in quote:
            fit(q, 4.0)
        quote.move_to(P(0, 0.9))
        with self.voiceover("Loyalty, it turns out... is the one thing that never dies.", rate="-6%") as vo:
            self.clear(0.6)
            dark = backdrop(NIGHT)
            big = kanji("忠", 300, VERMILION).set_opacity(0.18).move_to(P(0, 0.9))
            self.add(dark, big, petals)
            self.play(FadeIn(dark), FadeIn(big), run_time=0.6)
            for q in quote:
                self.play(FadeIn(q, shift=UP * 0.15), run_time=0.45)
                self.wait(max(0.1, vo.duration / 3 - 0.65))
        self.wait(1.0)
        end = VGroup(fit(txt("THE 47 RONIN", 50, SNOW), 4.0), txt("AKO INCIDENT · 1701–1703", 24, STONE, "MEDIUM", SANS)
                     ).arrange(DOWN, buff=0.15).move_to(P(0, 0.9))
        self.play(FadeOut(quote), FadeOut(big), run_time=0.6)
        self.sfx("bell", gain=-8)
        self.play(FadeIn(end, scale=1.05), run_time=0.8)
        self.wait(1.8)
        self.play(FadeOut(end), run_time=0.8)
