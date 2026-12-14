"""The 300 Spartans - Thermopylae, 480 BC. One vertical Short, ~2 minutes.

Greek black-figure vase look: black silhouettes on terracotta, incised lines, meander borders.
Render (preview / final):
  python render.py episodes/spartans_300.py Spartans300 --shorts --burn-subs --preview
  python render.py episodes/spartans_300.py Spartans300 --shorts --burn-subs
"""
from __future__ import annotations

import numpy as np
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, PI, Arc, Circle, Create, Dot, Ellipse, FadeIn,
                   FadeOut, Flash, GrowFromCenter, Group, Indicate, LaggedStart, Line,
                   ParametricFunction, Polygon, Rectangle, RoundedRectangle, Text, ValueTracker,
                   VGroup, Wiggle, Write, config, linear, rate_functions, there_and_back)

from yt import VoiceoverScene
from yt.shapes import backdrop, glow, live_text, rect

# ---------------------------------------------------------------- palette (black-figure pottery)
CLAY = "#C9672E"        # terracotta
CLAY_DARK = "#8E3F1A"
CLAY_LIGHT = "#E08A4E"
BLACK = "#16110E"
CREAM = "#F0DDB8"
RED = "#A3241C"         # "added red" on the vases, Spartan cloaks
BRONZE = "#B8862E"
PERSIAN = "#3A2416"
SEA = "#7A3A18"
STONE = "#9A948A"
VOICE = "en-US-GuyNeural"
SERIF = "FreeSerif"
SANS = "Inter"
RNG = np.random.default_rng(300)


def P(x, y):
    return np.array([x, y, 0.0])


def txt(s, size=36, color=CREAM, weight="BOLD", font=SERIF):
    return Text(s, font=font, weight=weight, font_size=size, color=color)


def fit(m, width=4.1):
    if m.width > width:
        m.scale_to_fit_width(width)
    return m


# ---------------------------------------------------------------- artwork
def meander(y, width=4.8, size=0.22, color=BLACK):
    """Greek key border: a repeating hooked line."""
    pts = []
    x = -width / 2
    s = size
    while x < width / 2:
        pts += [P(x, y - s / 2), P(x, y + s / 2), P(x + s * 0.75, y + s / 2), P(x + s * 0.75, y - s / 6),
                P(x + s * 0.35, y - s / 6), P(x + s * 0.35, y + s / 6), P(x + s * 0.55, y + s / 6)]
        x += s
    border = VGroup(*[Line(pts[i], pts[i + 1], stroke_color=color, stroke_width=3) for i in range(len(pts) - 1)])
    rails = VGroup(Line(P(-width / 2, y + s * 0.75), P(width / 2, y + s * 0.75), stroke_color=color, stroke_width=3),
                   Line(P(-width / 2, y - s * 0.75), P(width / 2, y - s * 0.75), stroke_color=color, stroke_width=3))
    return VGroup(border, rails)


def vase_bg(color=CLAY):
    return VGroup(backdrop(color), meander(3.82), meander(-3.75))


def hoplite(face=1, spear_angle=0.0):
    """Spartan hoplite in black-figure style, feet at the origin, ~2.4 tall. face=1 looks right."""
    s = face
    cloak = Polygon(P(-0.05 * s, 1.75), P(-0.45 * s, 1.6), P(-0.7 * s, 0.55), P(-0.25 * s, 0.7),
                    fill_color=RED, fill_opacity=1, stroke_width=0)
    legs = VGroup(Polygon(P(-0.18, 0), P(-0.04, 0), P(0.0, 0.9), P(-0.2, 0.9), fill_color=BLACK, fill_opacity=1, stroke_width=0),
                  Polygon(P(0.1, 0), P(0.24, 0), P(0.2, 0.9), P(0.02, 0.9), fill_color=BLACK, fill_opacity=1, stroke_width=0))
    greaves = VGroup(*[Line(P(x, 0.15), P(x + 0.02, 0.55), stroke_color=CLAY, stroke_width=2) for x in (-0.11, 0.15)])
    body = Polygon(P(-0.28, 0.85), P(0.3, 0.85), P(0.25, 1.75), P(-0.22, 1.75), fill_color=BLACK, fill_opacity=1, stroke_width=0)
    skirt = VGroup(*[Line(P(x, 0.85), P(x, 1.05), stroke_color=CLAY, stroke_width=2) for x in np.arange(-0.2, 0.3, 0.1)])
    head = Circle(radius=0.2, fill_color=BLACK, fill_opacity=1, stroke_width=0).move_to(P(0.03 * s, 1.97))
    crest = Polygon(P(-0.25 * s, 2.0), P(-0.2 * s, 2.3), P(0.05 * s, 2.42), P(0.28 * s, 2.32), P(0.22 * s, 2.15),
                    P(0.0, 2.15), fill_color=BLACK, fill_opacity=1, stroke_width=0)
    crest_lines = VGroup(*[Line(P(x * s, 2.18), P((x + 0.04) * s, 2.33), stroke_color=CLAY, stroke_width=1.5)
                           for x in np.arange(-0.15, 0.2, 0.06)])
    eye = Line(P(0.08 * s, 1.98), P(0.2 * s, 1.98), stroke_color=CLAY, stroke_width=3)
    spear = Line(P(0.55 * s, 0.05), P(0.55 * s, 2.95), stroke_color=BLACK, stroke_width=5)
    tip = Polygon(P(0.5 * s, 2.9), P(0.6 * s, 2.9), P(0.55 * s, 3.15), fill_color=BLACK, fill_opacity=1, stroke_width=0)
    spear = VGroup(spear, tip).rotate(-spear_angle * s, about_point=P(0.55 * s, 1.4))
    shield = VGroup(Circle(radius=0.5, fill_color=BLACK, fill_opacity=1, stroke_color=CLAY, stroke_width=3),
                    Circle(radius=0.4, stroke_color=CLAY, stroke_width=1.5),
                    Text("Λ", font=SERIF, font_size=54, color=CLAY)).move_to(P(0.28 * s, 1.25))
    fig = VGroup(cloak, legs, greaves, body, skirt, spear, head, crest, crest_lines, eye, shield)
    fig.shield, fig.spear = shield, spear
    return fig


def persian(face=-1, immortal=False):
    """Persian soldier, darker brown silhouette, tall soft cap, wicker shield."""
    s = face
    robe = Polygon(P(-0.3, 0), P(0.3, 0), P(0.22, 1.7), P(-0.22, 1.7), fill_color=PERSIAN, fill_opacity=1, stroke_width=0)
    pattern = VGroup(*[Dot(P(x, y), radius=0.025, color=CREAM if immortal else CLAY_LIGHT)
                       for x in (-0.12, 0.0, 0.12) for y in (0.4, 0.8, 1.2)])
    head = Circle(radius=0.19, fill_color=PERSIAN, fill_opacity=1, stroke_width=0).move_to(P(0, 1.9))
    cap = RoundedRectangle(width=0.32, height=0.34, corner_radius=0.12, fill_color=PERSIAN, fill_opacity=1,
                           stroke_width=0).move_to(P(-0.02 * s, 2.15))
    beard = Polygon(P(0.05 * s, 1.85), P(0.2 * s, 1.82), P(0.1 * s, 1.65), fill_color=PERSIAN, fill_opacity=1, stroke_width=0)
    shield = VGroup(rect(-0.22, 0.6, 0.22, 1.5, "#5A3A22"),
                    *[Line(P(-0.22, y), P(0.22, y), stroke_color=CLAY_DARK, stroke_width=2) for y in np.arange(0.7, 1.5, 0.12)]
                    ).move_to(P(0.28 * s, 1.05))
    spear = VGroup(Line(P(0.45 * s, 0.1), P(0.45 * s, 2.7), stroke_color=PERSIAN, stroke_width=4),
                   Circle(radius=0.07 if immortal else 0.0001, fill_color=BRONZE, fill_opacity=1, stroke_width=0).move_to(P(0.45 * s, 0.1)))
    return VGroup(robe, pattern, spear, head, cap, beard, shield)


def xerxes():
    throne = VGroup(rect(-0.7, 0, 0.7, 0.9, BLACK), rect(-0.75, 0.9, -0.55, 2.4, BLACK), rect(0.55, 0.9, 0.75, 2.4, BLACK))
    king = persian(1).scale(1.0).move_to(P(0, 0.75), aligned_edge=DOWN)
    crown = VGroup(*[Polygon(P(x - 0.06, 2.45), P(x + 0.06, 2.45), P(x, 2.65), fill_color=BRONZE, fill_opacity=1, stroke_width=0)
                     for x in (-0.12, 0.0, 0.12)])
    parasol = VGroup(Line(P(-0.9, 0.9), P(-0.9, 3.0), stroke_color=BLACK, stroke_width=4),
                     Arc(radius=0.9, start_angle=0, angle=PI, stroke_color=BLACK, stroke_width=0, fill_color=RED,
                         fill_opacity=1).move_to(P(-0.9, 3.2)))
    return VGroup(parasol, throne, king, crown)


def greece_map():
    """Very stylised Greece: mainland + Peloponnese, with Thermopylae marked."""
    mainland = Polygon(P(-1.9, 2.6), P(0.4, 2.8), P(1.3, 2.2), P(1.0, 1.5), P(1.6, 0.9), P(0.9, 0.6), P(0.6, 0.15),
                       P(-0.2, 0.3), P(-0.9, 0.0), P(-1.4, 0.8), P(-2.0, 1.4), fill_color=CREAM, fill_opacity=1, stroke_width=0)
    pelop = Polygon(P(-1.4, -0.1), P(-0.4, 0.1), P(0.2, -0.3), P(-0.1, -1.2), P(-0.6, -1.0), P(-0.9, -1.4),
                    P(-1.3, -0.9), P(-1.7, -0.6), fill_color=CREAM, fill_opacity=1, stroke_width=0)
    asia = Polygon(P(2.0, 3.0), P(2.5, 3.0), P(2.5, -1.5), P(2.1, -1.0), P(1.9, 0.5), fill_color=CREAM, fill_opacity=0.8,
                   stroke_width=0)
    thermo = VGroup(Dot(P(0.05, 1.55), radius=0.09, color=RED), txt("THERMOPYLAE", 20, BLACK, font=SANS).move_to(P(0.05, 1.25)))
    sparta = VGroup(Dot(P(-0.85, -0.8), radius=0.07, color=BLACK), txt("SPARTA", 18, BLACK, font=SANS).move_to(P(-0.85, -1.05)))
    return VGroup(mainland, pelop, asia, thermo, sparta)


def mountains_and_sea():
    sky = backdrop(CLAY)
    peaks = VGroup(*[Polygon(P(x - w, 0.3), P(x + w, 0.3), P(x, 0.3 + h), fill_color=BLACK, fill_opacity=1, stroke_width=0)
                     for x, w, h in ((-1.8, 1.1, 2.6), (-0.6, 1.0, 2.1), (0.6, 1.2, 2.5), (1.9, 1.0, 1.9))])
    road = rect(-2.5, -0.4, 2.5, 0.3, CLAY_LIGHT)
    sea = rect(-2.5, -1.9, 2.5, -0.4, SEA)
    waves = VGroup(*[Arc(radius=0.15, start_angle=0, angle=PI, stroke_color=CREAM, stroke_width=2, stroke_opacity=0.6)
                     .move_to(P(x, y)) for x in np.arange(-2.2, 2.3, 0.6) for y in (-0.8, -1.4)])
    return VGroup(sky, peaks, road, sea, waves)


def shield_wall(n=6, x0=-2.0, y=0.0, gap=0.55):
    shields = VGroup()
    for i in range(n):
        shields.add(VGroup(Circle(radius=0.36, fill_color=BLACK, fill_opacity=1, stroke_color=CLAY, stroke_width=3),
                           Text("Λ", font=SERIF, font_size=40, color=CLAY)).move_to(P(x0 + i * gap, y)))
        shields[-1].add(Line(P(x0 + i * gap + 0.1, y - 0.3), P(x0 + i * gap + 0.35, y + 1.4), stroke_color=BLACK, stroke_width=4))
    return shields


def persian_horde(rows=5, cols=9, x0=0.1, y0=-0.2, dx=0.26, dy=0.34, scale=0.28, immortal=False):
    g = VGroup()
    for r in range(rows):
        for c in range(cols):
            g.add(persian(-1, immortal).scale(scale).move_to(P(x0 + c * dx + 0.08 * (r % 2), y0 + r * dy), aligned_edge=DOWN))
    return g


def arrow_rain(n=60, seed=4):
    rng = np.random.default_rng(seed)
    arrows = VGroup()
    for _ in range(n):
        a = VGroup(Line(ORIGIN, P(-0.32, -0.32), stroke_color=BLACK, stroke_width=2),
                   Polygon(P(-0.32, -0.32), P(-0.24, -0.34), P(-0.34, -0.24), fill_color=BLACK, fill_opacity=1, stroke_width=0))
        arrows.add(a.move_to(P(rng.uniform(-2.0, 3.5), rng.uniform(0.5, 5.5))))

    def fall(g, dt):
        for m in g:
            m.shift(P(-3.2 * dt, -3.2 * dt))
            if m.get_center()[1] < -2.0:
                m.shift(P(rng.uniform(3, 5), rng.uniform(5.5, 7.0)))
    arrows.add_updater(fall)
    return arrows


def mountain_path():
    cliffs = VGroup(backdrop(BLACK), *[Polygon(P(x - 1.4, -2.0), P(x + 1.4, -2.0), P(x, 2.8 - abs(x) * 0.3), fill_color=CLAY_DARK,
                                                fill_opacity=1, stroke_width=0) for x in (-1.2, 1.1)])
    path = ParametricFunction(lambda t: P(-2.0 + 4.0 * t, -1.2 + 2.6 * np.sin(PI * t) * 0.9 + 0.3 * np.sin(6 * t)),
                              t_range=[0, 1, 0.01], stroke_color=CREAM, stroke_width=4)
    path.set_stroke(opacity=0.0)
    dashes = VGroup(*[Dot(path.point_from_proportion(a), radius=0.035, color=CREAM) for a in np.linspace(0, 1, 40)])
    moon = VGroup(glow(P(1.5, 3.0), CREAM, (0.3, 0.6), (0.4, 0.1)), Circle(radius=0.22, fill_color=CREAM, fill_opacity=1,
                                                                           stroke_width=0).move_to(P(1.5, 3.0)))
    return cliffs, path, dashes, moon


def stele():
    stone = VGroup(rect(-1.5, -1.6, 1.5, 2.2, STONE),
                   Polygon(P(-1.65, 2.2), P(1.65, 2.2), P(0, 2.75), fill_color=STONE, fill_opacity=1, stroke_width=0),
                   rect(-1.8, -1.8, 1.8, -1.6, "#7C766C"))
    lines = ["Ω ΞΕΙΝ ΑΓΓΕΛΛΕΙΝ", "ΛΑΚΕΔΑΙΜΟΝΙΟΙΣ", "ΟΤΙ ΤΗΙΔΕ ΚΕΙΜΕΘΑ", "ΤΟΙΣ ΚΕΙΝΩΝ", "ΡΗΜΑΣΙ ΠΕΙΘΟΜΕΝΟΙ"]
    carved = VGroup(*[Text(l, font=SERIF, font_size=24, color="#4A463F") for l in lines]).arrange(DOWN, buff=0.18)
    fit(carved, 2.6).move_to(P(0, 0.35))
    return VGroup(stone, carved)


def trireme():
    hull = Polygon(P(-0.9, 0), P(0.9, 0), P(1.1, 0.25), P(-1.05, 0.2), fill_color=BLACK, fill_opacity=1, stroke_width=0)
    ram = Polygon(P(0.9, 0.02), P(1.25, 0.05), P(0.9, 0.12), fill_color=BRONZE, fill_opacity=1, stroke_width=0)
    oars = VGroup(*[Line(P(x, 0.05), P(x - 0.15, -0.3), stroke_color=BLACK, stroke_width=2) for x in np.arange(-0.7, 0.8, 0.15)])
    sail = VGroup(Line(P(0, 0.2), P(0, 1.0), stroke_color=BLACK, stroke_width=3),
                  Polygon(P(-0.35, 0.95), P(0.35, 0.95), P(0.3, 0.4), P(-0.3, 0.4), fill_color=CREAM, fill_opacity=1, stroke_width=0))
    eye = Dot(P(0.75, 0.12), radius=0.03, color=CREAM)
    return VGroup(oars, hull, ram, sail, eye)


# ---------------------------------------------------------------- the video
class Spartans300(VoiceoverScene):
    subtitle_chars = 24

    def voiceover(self, text, **kw):
        kw.setdefault("voice", VOICE)
        kw.setdefault("rate", "+24%")
        kw.setdefault("pad", 0.3)
        return super().voiceover(text, **kw)

    def construct(self):
        if config.frame_width > config.frame_height:
            raise SystemExit("Render with --shorts: this video is vertical (9:16).")
        self.mutes, self.tense_windows, self._t = [], [], None
        self.tense_on()
        self.hook()
        self.invasion()
        self.leonidas()
        self.the_pass()
        self.battle()
        self.betrayal()
        self.last_stand()
        self.legacy()
        self.tense_off()
        self.add_music("epic", gain=-14, tense=tuple(self.tense_windows), mute=tuple(self.mutes), fade_in=0.05)

    # helpers -----------------------------------------------------------------
    def tense_on(self):
        if self._t is None:
            self._t = self.now

    def tense_off(self):
        if self._t is not None:
            self.tense_windows.append((round(self._t, 1), round(self.now, 1)))
            self._t = None

    def clear(self, run_time=0.4):
        for m in self.mobjects:
            m.clear_updaters()
        if self.mobjects:
            self.play(FadeOut(Group(*self.mobjects)), run_time=run_time)

    # 0 hook ------------------------------------------------------------------
    def hook(self):
        """In medias res: the last dawn. A full picture on frame 1 and drums from second 0."""
        sky = backdrop("#2A0F0A")
        sun_ = VGroup(glow(P(0.6, -0.7), RED, (1.2, 2.0, 3.0), (0.35, 0.15, 0.06)),
                      Circle(radius=0.9, fill_color=RED, fill_opacity=1, stroke_width=0).move_to(P(0.6, -0.7)))
        hill = Ellipse(width=6.5, height=2.2, fill_color=BLACK, fill_opacity=1, stroke_width=0).move_to(P(0, -2.1))
        men = VGroup(*[hoplite(1, spear_angle=0.35).scale(0.55).move_to(P(x, -1.25), aligned_edge=DOWN)
                       for x in (-1.95, -1.45, -0.95, -0.45)])
        when = txt("AUGUST, 480 BC", 28, CREAM, font=SANS).move_to(P(0, 3.25))
        day = txt("DAY 3. DAWN.", 48, RED).move_to(P(0, 2.55))
        self.add(sky, sun_, hill, men, when)          # frame 1 is already a picture
        self.sfx("taiko", gain=-1)
        self.sfx("clash", gain=-8, delay=0.15)
        with self.voiceover("August, four eighty B C. The third morning.", rate="+6%",
                            sub="August, 480 BC. The third morning.") as vo:
            self.play(FadeIn(day, scale=1.4), sun_.animate.shift(UP * 0.45), run_time=max(0.6, vo.duration))
        path = ParametricFunction(lambda t: P(-2.2 + 1.9 * t, 2.0 - 1.6 * t + 0.2 * np.sin(9 * t)), t_range=[0, 1, 0.02])
        dots = VGroup(*[Dot(path.point_from_proportion(a), radius=0.035, color=CREAM) for a in np.linspace(0, 1, 18)])
        behind = fit(txt("BEHIND: A TRAITOR'S PATH", 22, CREAM, font=SANS), 4.0).move_to(P(0, 2.55))
        front = fit(txt("IN FRONT: AN EMPIRE", 24, CREAM, font=SANS), 2.9)
        front.move_to(P(2.1, 0.9), aligned_edge=RIGHT)
        horde = persian_horde(3, 7, 0.35, -1.75, 0.27, 0.27, 0.24)
        for h in horde:
            h.set_opacity(0)
        with self.voiceover("Behind them, a traitor's path. In front, the largest army the world had ever seen.",
                            rate="+10%") as vo:
            self.play(FadeOut(day), FadeIn(behind), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05),
                      run_time=vo.duration * 0.4)
            self.add(horde)
            self.play(LaggedStart(*[h.animate.set_opacity(1) for h in horde], lag_ratio=0.02), FadeIn(front),
                      run_time=max(0.5, vo.duration * 0.6))
        big = txt("300", 180, RED).move_to(P(0, 1.5))
        with self.voiceover("Three hundred Spartans had one last choice... and they made it.", rate="+6%",
                            sub="300 Spartans had one last choice... and they made it.") as vo:
            self.play(FadeOut(VGroup(dots, behind, front, when)), FadeIn(big, scale=1.6), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.6 - 0.5))
            self.sfx("clash", gain=-4)
            self.play(big.animate.set_color(CREAM), men.animate.shift(RIGHT * 0.25), run_time=0.12)
            self.play(big.animate.set_color(RED), run_time=max(0.3, vo.duration * 0.4 - 0.12))
        back = fit(txt("HOW DID IT COME TO THIS?", 34, CREAM, font=SANS)).move_to(P(0, 1.0))
        with self.voiceover("How did it come to this? Let's go back.", rate="+8%") as vo:
            self.clear(0.3)
            self.play(FadeIn(back, shift=UP * 0.2), run_time=max(0.4, vo.duration * 0.8))
        self.clear(0.3)

    # 1 invasion --------------------------------------------------------------
    def invasion(self):
        bg = vase_bg()
        mp = greece_map().move_to(P(0.1, 0.7))
        year = txt("480 BC", 54, BLACK).move_to(P(0, 3.25))
        arrows = VGroup(*[Line(P(2.4, y), P(1.0, y + 0.2), stroke_color=RED, stroke_width=8) for y in (2.2, 1.3, 0.4)])
        heads = VGroup(*[Polygon(a.get_end() + P(0.05, 0.18), a.get_end() + P(0.0, -0.18), a.get_end() + P(-0.25, 0.04),
                                 fill_color=RED, fill_opacity=1, stroke_width=0) for a in arrows])
        with self.voiceover("Four eighty B C. The Persian king Xerxes marches on Greece with one of the largest "
                            "armies the ancient world had ever seen.",
                            sub="480 BC. The Persian king Xerxes marches on Greece with one of the largest armies "
                                "the ancient world had ever seen.") as vo:
            self.add(bg)
            self.play(FadeIn(bg), FadeIn(mp), FadeIn(year), run_time=0.7)
            self.play(LaggedStart(*[Create(a) for a in arrows], lag_ratio=0.2), FadeIn(heads), run_time=1.0)
            king = xerxes().scale(0.55).move_to(P(1.45, -1.0), aligned_edge=DOWN)
            name = txt("XERXES", 26, BLACK, font=SANS).next_to(king, DOWN, buff=0.08)
            self.play(FadeIn(king, shift=UP * 0.2), FadeIn(name), run_time=max(0.5, vo.duration - 1.7))

        count = ValueTracker(0)
        number = live_text(lambda: f"{int(count.get_value()):,}", size=78, color=BLACK, font=SERIF).move_to(P(0, 1.6))
        claim = txt("ANCIENT WRITERS CLAIMED", 22, BLACK, font=SANS).move_to(P(0, 2.55))
        today = txt("HISTORIANS TODAY: A FEW HUNDRED THOUSAND", 22, RED, font=SANS)
        fit(today).move_to(P(0, 0.6))
        horde = persian_horde(5, 14, -2.2, -1.75, 0.33, 0.33, 0.26)
        with self.voiceover("Ancient writers claimed millions. Historians today think a few hundred thousand.",
                            rate="+16%") as vo:
            self.clear(0.3)
            bg2 = vase_bg()
            self.add(bg2)
            self.play(FadeIn(bg2), FadeIn(claim), FadeIn(number), run_time=0.4)
            self.play(count.animate.set_value(2_600_000), run_time=vo.duration * 0.3, rate_func=rate_functions.ease_out_cubic)
            self.play(FadeIn(today), LaggedStart(*[FadeIn(h, shift=LEFT * 0.2) for h in horde], lag_ratio=0.01),
                      run_time=max(0.6, vo.duration * 0.6 - 0.4))
        self.tense_off()

    # 2 Leonidas --------------------------------------------------------------
    def leonidas(self):
        bg = vase_bg()
        king = hoplite(1).scale(1.25).move_to(P(-0.3, -1.6), aligned_edge=DOWN)
        crown_glow = glow(king[6].get_center(), CREAM, (0.5, 0.9), (0.15, 0.06))
        name = VGroup(txt("LEONIDAS", 46, BLACK), txt("KING OF SPARTA", 22, BLACK, font=SANS)).arrange(DOWN, buff=0.08).move_to(P(0, 3.15))
        with self.voiceover("Standing in his way: Leonidas, king of Sparta. And three hundred of his finest warriors.",
                            sub="Standing in his way: Leonidas, king of Sparta. And 300 of his finest warriors.") as vo:
            self.clear(0.3)
            self.add(bg, crown_glow)
            self.play(FadeIn(bg), FadeIn(king, shift=UP * 0.3), FadeIn(crown_glow), run_time=0.8)
            self.play(FadeIn(name), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.5 - 1.3))
            wall = shield_wall(7, -1.9, -1.35, 0.63).set_opacity(0)
            self.add(wall)
            self.play(king.animate.scale(0.75).shift(UP * 0.35), *[s.animate.set_opacity(1) for s in wall],
                      run_time=max(0.5, vo.duration * 0.5))

        boy = hoplite(1).scale(0.6).move_to(P(-1.2, -1.6), aligned_edge=DOWN)
        age = txt("AGE 7", 40, BLACK).move_to(P(-1.2, 0.55))
        motto = VGroup(txt("“COME BACK WITH YOUR SHIELD,", 26, BLACK), txt("OR ON IT.”", 34, RED)).arrange(DOWN, buff=0.12)
        fit(motto).move_to(P(0, 2.55))
        mother = VGroup(Polygon(P(0.9, -1.6), P(1.7, -1.6), P(1.5, 0.4), P(1.1, 0.4), fill_color=BLACK, fill_opacity=1, stroke_width=0),
                        Circle(radius=0.2, fill_color=BLACK, fill_opacity=1, stroke_width=0).move_to(P(1.3, 0.62)),
                        Arc(radius=0.35, start_angle=PI * 0.3, angle=PI * 0.9, stroke_color=CREAM, stroke_width=4).move_to(P(1.3, 0.75)))
        with self.voiceover("Spartans trained for war from the age of seven. And their mothers had one rule: "
                            "come back with your shield, or on it.") as vo:
            self.clear(0.3)
            bg2 = vase_bg()
            self.add(bg2)
            self.play(FadeIn(bg2), FadeIn(boy), FadeIn(age), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.4 - 0.5))
            self.play(FadeIn(mother, shift=UP * 0.2), FadeIn(motto, shift=DOWN * 0.2), run_time=max(0.5, vo.duration * 0.6))


    # 3 the pass --------------------------------------------------------------
    def the_pass(self):
        land = mountains_and_sea()
        label = VGroup(txt("THERMOPYLAE", 44, CREAM), txt("“THE HOT GATES”", 26, BLACK, font=SANS)).arrange(DOWN, buff=0.1)
        fit(label).move_to(P(0, 3.15))
        wall = shield_wall(4, -1.55, -0.05, 0.36).scale(0.8).move_to(P(-1.0, 0.2))
        narrow = VGroup(Line(P(-0.35, 0.45), P(-0.35, -0.55), stroke_color=CREAM, stroke_width=3),
                        Line(P(0.35, 0.45), P(0.35, -0.55), stroke_color=CREAM, stroke_width=3))
        with self.voiceover("With a few thousand Greek allies, they marched to Thermopylae. The Hot Gates. A pass "
                            "so narrow, Persia's numbers meant almost nothing.") as vo:
            self.clear(0.3)
            self.add(land)
            self.play(FadeIn(land), FadeIn(label), run_time=0.7)
            self.play(FadeIn(wall, shift=RIGHT * 0.4), run_time=0.7)
            self.wait(max(0.1, vo.duration * 0.55 - 1.4))
            self.play(Create(narrow), run_time=0.5)
            self.play(Indicate(narrow, color=RED, scale_factor=1.1), run_time=max(0.4, vo.duration * 0.45 - 0.5))

        bg = vase_bg()
        sitter = hoplite(1).scale(1.05).move_to(P(-0.7, -1.6), aligned_edge=DOWN)
        sitter[7].set_opacity(0)          # helmet crest off: he is combing his hair
        sitter[8].set_opacity(0)
        c = sitter[6].get_center()
        hair = Polygon(c + P(-0.22, 0.18), c + P(0.12, 0.24), c + P(0.05, -0.05), c + P(-0.25, -0.95), c + P(-0.45, -0.85),
                       fill_color=BLACK, fill_opacity=1, stroke_width=0)
        comb = VGroup(rect(0, 0, 0.3, 0.07, CREAM), *[Line(P(0.03 + 0.045 * i, 0), P(0.03 + 0.045 * i, -0.1),
                                                           stroke_color=CREAM, stroke_width=2) for i in range(6)])
        comb.move_to(c + P(-0.45, 0.05))
        rock = Polygon(P(1.0, -1.6), P(2.5, -1.6), P(2.4, -0.6), P(1.4, -0.4), fill_color=BLACK, fill_opacity=1, stroke_width=0)
        scout = persian(-1).scale(0.55).move_to(P(1.5, -1.6), aligned_edge=DOWN)
        seen = VGroup(txt("THEY WERE", 30, BLACK, font=SANS), txt("COMBING THEIR HAIR.", 34, BLACK)).arrange(DOWN, buff=0.08)
        fit(seen).move_to(P(0, 3.1))
        with self.voiceover("A Persian scout rode up to spy on them. What he saw made no sense. The Spartans were "
                            "calmly exercising, and combing their long hair.") as vo:
            self.clear(0.3)
            self.add(bg)
            self.play(FadeIn(bg), FadeIn(sitter), FadeIn(hair), FadeIn(scout), FadeIn(rock), run_time=0.6)
            self.play(scout.animate.shift(UP * 0.35), run_time=max(0.3, vo.duration * 0.25))
            self.wait(max(0.1, vo.duration * 0.25 - 0.3))
            self.add(comb)
            for _ in range(2):
                self.play(comb.animate.shift(DOWN * 0.7), run_time=max(0.25, vo.duration * 0.1), rate_func=there_and_back)
            self.play(FadeIn(seen), run_time=max(0.4, vo.duration * 0.25))
        custom = VGroup(txt("A SPARTAN CUSTOM:", 26, BLACK, font=SANS), txt("PREPARE TO DIE WELL", 34, RED)).arrange(DOWN, buff=0.08)
        fit(custom).move_to(P(0, 3.1))
        days = ValueTracker(0)
        counter = live_text(lambda: f"DAY {int(days.get_value()) + 1}", size=40, color=BLACK, font=SERIF).move_to(P(0.9, 0.9))
        with self.voiceover("It was their custom: before facing death, they groomed themselves. Xerxes waited four days "
                            "for them to run. They never did.") as vo:
            self.play(FadeOut(seen), FadeIn(custom), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.35 - 0.5))
            self.play(FadeIn(counter), run_time=0.3)
            self.play(days.animate.set_value(3.99), run_time=max(0.5, vo.duration * 0.45), rate_func=linear)
            self.play(Indicate(sitter, color=RED, scale_factor=1.03), run_time=max(0.3, vo.duration * 0.2 - 0.3))

        self.tense_on()
        scroll = VGroup(RoundedRectangle(width=3.6, height=1.3, corner_radius=0.1, fill_color=CREAM, fill_opacity=1, stroke_width=0),
                        txt("“LAY DOWN YOUR WEAPONS.”", 26, BLACK)).move_to(P(0, 2.1))
        fit(scroll[1], 3.3).move_to(scroll[0])
        with self.voiceover("Xerxes sent a message: Lay down your weapons.") as vo:
            self.play(FadeOut(label), FadeIn(scroll, shift=DOWN * 0.3), run_time=0.6)
            self.wait(max(0.1, vo.duration - 0.6))

        greek = txt("ΜΟΛΩΝ ΛΑΒΕ", 66, RED).move_to(P(0, 1.3))
        english = txt("“COME AND TAKE THEM.”", 30, CREAM).move_to(P(0, 0.35))
        fit(greek, 4.0)
        fit(english, 4.0)
        legend = txt("as the legend tells it", 20, STONE, "MEDIUM", SANS).move_to(P(0, -0.2))
        with self.voiceover("Leonidas replied with two words. Molon labe. Come and take them.", rate="+6%") as vo:
            self.clear(0.3)
            dark = backdrop(BLACK)
            self.add(dark)
            self.play(FadeIn(dark), run_time=0.3)
            self.wait(max(0.1, vo.duration * 0.35 - 0.3))
            self.sfx("clash", gain=-4)
            self.play(FadeIn(greek, scale=1.4), run_time=0.4)
            self.play(FadeIn(english), FadeIn(legend), run_time=max(0.4, vo.duration * 0.65 - 0.4))

    # 4 battle ----------------------------------------------------------------
    def battle(self):
        sky = backdrop(CLAY)
        sun_disc = VGroup(glow(P(0.9, 2.6), CREAM, (0.6, 1.0), (0.2, 0.08)),
                          Circle(radius=0.45, fill_color=CREAM, fill_opacity=1, stroke_width=0).move_to(P(0.9, 2.6)))
        wall = shield_wall(7, -1.9, -1.25, 0.63)
        shade = backdrop(BLACK).set_opacity(0)
        quote = VGroup(txt("“GOOD.", 34, CREAM), txt("THEN WE'LL FIGHT", 34, CREAM), txt("IN THE SHADE.”", 40, RED)
                       ).arrange(DOWN, buff=0.1).move_to(P(0, 1.2))
        who = txt("— DIENEKES, SPARTAN", 20, STONE, "MEDIUM", SANS).next_to(quote, DOWN, buff=0.2)
        with self.voiceover("Persian archers boasted their arrows would blot out the sun.") as vo:
            self.clear(0.3)
            self.add(sky, sun_disc, wall, shade)
            self.play(FadeIn(sky), FadeIn(sun_disc), FadeIn(wall), run_time=0.5)
            rain = arrow_rain(70)
            self.add(rain)
            self.sfx("arrows", gain=-6)
            self.play(shade.animate.set_opacity(0.55), sun_disc.animate.set_opacity(0.2), run_time=max(0.6, vo.duration - 0.5))
        with self.voiceover("A Spartan named Dienekes just shrugged: Good. Then we'll fight in the shade.", rate="+8%") as vo:
            self.wait(max(0.1, vo.duration * 0.3))
            self.play(FadeIn(quote, shift=UP * 0.2), FadeIn(who), run_time=max(0.5, vo.duration * 0.6))

        land = mountains_and_sea()
        greeks = shield_wall(4, -1.55, -0.05, 0.36).scale(0.8).move_to(P(-1.0, 0.2))
        waves_of_men = persian_horde(3, 6, 0.4, -0.35, 0.3, 0.22, 0.26, immortal=False)
        days = txt("TWO DAYS", 46, CREAM).move_to(P(0, 3.2))
        with self.voiceover("For two days, wave after wave crashed against the Greek shield wall.") as vo:
            self.clear(0.3)
            self.add(land)
            self.play(FadeIn(land), FadeIn(greeks), FadeIn(days), run_time=0.5)
            for _ in range(2):
                self.add(waves_of_men)
                self.play(waves_of_men.animate.shift(LEFT * 0.9), run_time=max(0.3, vo.duration * 0.22))
                self.sfx("clash", gain=-8)
                self.play(waves_of_men.animate.shift(RIGHT * 0.9).set_opacity(0.3), Wiggle(greeks, scale_value=1.02),
                          run_time=max(0.3, vo.duration * 0.22))
                waves_of_men.set_opacity(1)

        immortals = persian_horde(3, 6, 0.4, -0.35, 0.3, 0.22, 0.26, immortal=True)
        tag = VGroup(txt("THE IMMORTALS", 36, CREAM), txt("XERXES' ELITE GUARD", 20, BLACK, font=SANS)).arrange(DOWN, buff=0.08)
        tag.move_to(P(0, 2.2))
        back = txt("THROWN BACK.", 40, RED).move_to(P(0, -1.2))
        with self.voiceover("Even the Immortals, the king's elite guard, were thrown back.") as vo:
            self.play(FadeOut(waves_of_men), FadeOut(days), FadeIn(immortals), FadeIn(tag), run_time=0.5)
            self.play(immortals.animate.shift(LEFT * 0.9), run_time=max(0.3, vo.duration * 0.3))
            self.sfx("clash", gain=-5)
            self.play(immortals.animate.shift(RIGHT * 1.6).set_opacity(0.2), FadeIn(back, scale=1.3),
                      run_time=max(0.4, vo.duration * 0.5))
        trick = VGroup(txt("FAKE RETREAT", 40, CREAM), txt("THEN TURN AND STRIKE", 24, CREAM, font=SANS)).arrange(DOWN, buff=0.08)
        trick.move_to(P(0, 3.2))
        with self.voiceover("They even faked retreats. When the Persians chased them, they turned around... and cut "
                            "them down.") as vo:
            self.play(FadeOut(immortals), FadeOut(back), FadeOut(tag), FadeIn(trick), run_time=0.4)
            chasers = persian_horde(2, 6, 0.4, -0.35, 0.3, 0.22, 0.26)
            self.add(chasers)
            self.play(greeks.animate.shift(LEFT * 0.6), chasers.animate.shift(LEFT * 1.0), run_time=max(0.4, vo.duration * 0.4))
            self.sfx("clash", gain=-4)
            self.play(greeks.animate.shift(RIGHT * 0.9), chasers.animate.shift(RIGHT * 0.7).set_opacity(0),
                      run_time=max(0.4, vo.duration * 0.4))
        king = xerxes().scale(0.85).move_to(P(0, -1.6), aligned_edge=DOWN)
        times = txt("3 TIMES", 56, RED).move_to(P(0, 3.05))
        with self.voiceover("Watching from his throne, Xerxes is said to have leapt to his feet three times, in fear "
                            "for his army.") as vo:
            self.clear(0.3)
            bg = vase_bg()
            self.add(bg)
            self.play(FadeIn(bg), FadeIn(king), run_time=0.4)
            seated = king[2]
            step = max(0.15, (vo.duration - 0.8) / 7)
            for i in range(3):
                self.play(seated.animate.shift(UP * 0.4), run_time=step)
                if i == 0:
                    self.play(FadeIn(times, scale=1.3), run_time=0.2)
                self.play(seated.animate.shift(DOWN * 0.4), run_time=step)
        self.tense_off()

    # 5 betrayal --------------------------------------------------------------
    def betrayal(self):
        self.mutes.append((round(self.now, 1), round(self.now + 2.6, 1)))
        cliffs, path, dashes, moon = mountain_path()
        traitor = VGroup(Circle(radius=0.12, fill_color=CREAM, fill_opacity=1, stroke_width=0).move_to(P(0, 0.42)),
                         Polygon(P(-0.15, 0), P(0.15, 0), P(0.1, 0.32), P(-0.1, 0.32), fill_color=CREAM, fill_opacity=1, stroke_width=0)
                         ).scale(0.9).move_to(path.point_from_proportion(0.02), aligned_edge=DOWN)
        followers = VGroup(*[persian(1).scale(0.18).move_to(path.point_from_proportion(0.0), aligned_edge=DOWN) for _ in range(5)])
        name = VGroup(txt("EPHIALTES", 40, CREAM), txt("A LOCAL GREEK", 20, STONE, "MEDIUM", SANS)).arrange(DOWN, buff=0.08)
        name.move_to(P(0, 3.15))
        with self.voiceover("Then... a traitor.", rate="-4%") as vo:
            self.clear(0.4)
            self.add(cliffs, moon)
            self.play(FadeIn(cliffs), FadeIn(moon), run_time=0.6)
            self.play(FadeIn(traitor), FadeIn(name), run_time=max(0.4, vo.duration - 0.6))
        self.tense_on()
        with self.voiceover("A local Greek named Ephialtes showed the Persians a hidden mountain path. Right behind "
                            "the Greek lines.") as vo:
            self.play(LaggedStart(*[FadeIn(d) for d in dashes], lag_ratio=0.03), run_time=vo.duration * 0.4)
            self.add(followers)
            prog = ValueTracker(0.02)
            traitor.add_updater(lambda m: m.move_to(path.point_from_proportion(prog.get_value()), aligned_edge=DOWN))
            for i, f in enumerate(followers):
                f.add_updater(lambda m, i=i: m.move_to(path.point_from_proportion(max(0.0, prog.get_value() - 0.04 * (i + 1))),
                                                       aligned_edge=DOWN))
            self.play(prog.animate.set_value(0.92), run_time=max(0.6, vo.duration * 0.6), rate_func=linear)
            traitor.clear_updaters()
            for f in followers:
                f.clear_updaters()
        self.tense_off()

        bg = vase_bg(CLAY_DARK)
        king = hoplite(1).scale(1.2).move_to(P(0, -1.6), aligned_edge=DOWN)
        allies = VGroup(*[hoplite(-1).scale(0.5).move_to(P(x, -1.6), aligned_edge=DOWN) for x in (-1.9, -1.5, 1.5, 1.9)])
        stayed = VGroup(txt("300 SPARTANS", 30, CREAM), txt("+ ABOUT 1,000 OTHERS", 24, BLACK, font=SANS),
                        txt("WHO REFUSED TO LEAVE", 24, BLACK, font=SANS)).arrange(DOWN, buff=0.08).move_to(P(0, 3.0))
        with self.voiceover("Leonidas knew it was over. He sent most of the allies home. But he stayed. With his three "
                            "hundred, and around a thousand others who refused to leave.", rate="+10%",
                            sub="Leonidas knew it was over. He sent most of the allies home. But he stayed. With his 300, "
                                "and around a thousand others who refused to leave.") as vo:
            self.clear(0.4)
            self.add(bg)
            self.play(FadeIn(bg), FadeIn(king), FadeIn(allies), run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.3 - 0.6))
            self.play(*[a.animate.shift(RIGHT * 1.2 * np.sign(a.get_center()[0])).set_opacity(0) for a in allies],
                      run_time=max(0.5, vo.duration * 0.3))
            self.play(FadeIn(stayed, shift=DOWN * 0.2), run_time=max(0.5, vo.duration * 0.4))

    # 6 last stand ------------------------------------------------------------
    def last_stand(self):
        self.tense_on()
        bg = backdrop(CLAY)
        hill = Ellipse(width=5.5, height=1.8, fill_color=CLAY_DARK, fill_opacity=1, stroke_width=0).move_to(P(0, -1.9))
        ring = VGroup(*[hoplite(1 if x < 0 else -1, spear_angle=0.5).scale(0.6).move_to(P(x, -1.15 + 0.08 * abs(x)), aligned_edge=DOWN)
                        for x in (-1.6, -0.8, 0.0, 0.8, 1.6)])
        stages = [txt("SPEARS", 44, BLACK), txt("SWORDS", 44, BLACK), txt("BARE HANDS", 44, RED)]
        for s_ in stages:
            s_.move_to(P(0, 2.5))
        with self.voiceover("On the third morning, they fought until their spears broke. Then with swords. Then "
                            "with their bare hands.", rate="+12%") as vo:
            self.clear(0.4)
            self.add(bg, hill)
            self.play(FadeIn(bg), FadeIn(hill), FadeIn(ring), run_time=0.5)
            part = (vo.duration - 0.5) / 3
            for i, s_ in enumerate(stages):
                self.sfx("clash", gain=-6)
                anims = [FadeIn(s_, scale=1.3)]
                if i > 0:
                    anims.append(FadeOut(stages[i - 1]))
                if i == 0:
                    anims += [h.spear.animate.set_opacity(0.2) for h in ring]
                self.play(*anims, Wiggle(ring, scale_value=1.02, rotation_angle=0.02), run_time=part)
        king_body = ring[2]
        body_txt = VGroup(txt("LEONIDAS FELL.", 40, CREAM), txt("4 TIMES", 54, RED),
                          txt("THEY FOUGHT TO BRING HIM BACK", 22, CREAM, font=SANS)).arrange(DOWN, buff=0.2)
        fit(body_txt).move_to(P(0, 2.35))
        with self.voiceover("When Leonidas fell, his men charged four times to drag his body back from the enemy.",
                            rate="+8%") as vo:
            self.play(FadeOut(stages[-1]), king_body.animate.rotate(PI / 2).shift(DOWN * 0.35), FadeIn(body_txt[0]),
                      run_time=max(0.4, vo.duration * 0.35))
            self.play(FadeIn(body_txt[1:]), run_time=0.4)
            for _ in range(2):
                self.sfx("clash", gain=-8)
                self.play(Wiggle(VGroup(ring[1], ring[3]), scale_value=1.06, rotation_angle=0.05),
                          run_time=max(0.3, (vo.duration * 0.65 - 0.4) / 2))
        self.tense_off()

        self.mutes.append((round(self.now, 1), round(self.now + 5.5, 1)))
        fallen = txt("THEY FELL.", 54, CREAM).move_to(P(0, 1.0))
        with self.voiceover("In the end, almost all of the three hundred fell.", rate="-6%",
                            sub="In the end, almost all of the 300 fell.") as vo:
            self.play(*[h.animate.rotate(-PI / 2 * (1 if h.get_center()[0] < 0 else -1)).shift(DOWN * 0.3).set_opacity(0.6)
                        for h in ring if h is not king_body], FadeOut(body_txt), run_time=vo.duration * 0.6)
            self.play(FadeIn(fallen), run_time=max(0.4, vo.duration * 0.4))
        self.wait(0.6)

    # 7 legacy ----------------------------------------------------------------
    def legacy(self):
        bg = vase_bg()
        ships = VGroup(*[trireme().scale(0.7).move_to(P(x, y)) for x, y in ((-1.2, 1.9), (0.6, 2.2), (-0.3, 1.3), (1.4, 1.4))])
        sea = rect(-2.5, 0.6, 2.5, 1.4, SEA, opacity=0.5)
        victories = VGroup(txt("SALAMIS", 34, BLACK), txt("PLATAEA", 34, BLACK)).arrange(RIGHT, buff=0.6).move_to(P(0, -0.2))
        crossed = VGroup(*[Line(P(-1.6, -1.2), P(1.6, -1.2), stroke_color=RED, stroke_width=0)])
        time = txt("THEY BOUGHT GREECE TIME", 28, RED, font=SANS)
        fit(time).move_to(P(0, 3.25))
        with self.voiceover("But they bought Greece time. Months later, the Greeks crushed the Persian fleet at "
                            "Salamis, and then their army at Plataea.") as vo:
            self.clear(0.5)
            self.add(bg)
            self.play(FadeIn(bg), FadeIn(time), run_time=0.6)
            self.play(FadeIn(sea), LaggedStart(*[FadeIn(s, shift=RIGHT * 0.3) for s in ships], lag_ratio=0.2),
                      run_time=max(0.5, vo.duration * 0.45))
            self.play(FadeIn(victories[0]), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.3 - 0.5))
            self.play(FadeIn(victories[1]), run_time=0.5)

        stone = stele().scale(0.95).move_to(P(0, 0.85))
        epitaph = VGroup(txt("“Go tell the Spartans,", 30, CREAM, "MEDIUM"), txt("stranger passing by,", 30, CREAM, "MEDIUM"),
                         txt("that here, obedient to their laws,", 30, CREAM, "MEDIUM"), txt("we lie.”", 38, RED)
                         ).arrange(DOWN, buff=0.1)
        for e in epitaph:
            fit(e, 4.0)
        epitaph.move_to(P(0, 1.0))
        self.clear(0.5)
        dark = backdrop(BLACK)
        self.add(dark)
        self.play(FadeIn(dark), FadeIn(stone, shift=UP * 0.2), run_time=0.8)
        self.mutes.append((round(self.now, 1), round(self.now + 0.8, 1)))
        with self.voiceover("Their epitaph reads: Go tell the Spartans, stranger passing by... that here, obedient "
                            "to their laws, we lie.", rate="-4%") as vo:
            self.wait(1.2)
            self.play(stone.animate.set_opacity(0.15), run_time=0.6)
            for e in epitaph:
                self.play(FadeIn(e, shift=UP * 0.1), run_time=0.4)
                self.wait(max(0.1, vo.duration / 4 - 0.55))

        final = VGroup(txt("300", 150, RED), txt("men.", 44, CREAM, "MEDIUM")).arrange(DOWN, buff=0.0).move_to(P(0, 1.4))
        outlived = txt("A story that outlived the empire.", 30, CREAM, "MEDIUM")
        fit(outlived).move_to(P(0, -0.3))
        with self.voiceover("Three hundred men. And a story that has outlived the empire they stood against.", rate="+2%",
                            sub="300 men. And a story that has outlived the empire they stood against.") as vo:
            self.play(FadeOut(epitaph), FadeOut(stone), run_time=0.5)
            self.sfx("taiko", gain=-6)
            self.play(FadeIn(final, scale=1.2), run_time=0.6)
            self.play(FadeIn(outlived), run_time=max(0.4, vo.duration - 1.1))
        self.wait(0.6)
        sign = VGroup(txt("THERMOPYLAE", 44, CREAM), txt("480 BC", 26, STONE, "MEDIUM", SANS)).arrange(DOWN, buff=0.12).move_to(P(0, 1.0))
        self.play(FadeOut(final), FadeOut(outlived), run_time=0.5)
        self.play(FadeIn(sign), run_time=0.6)
        self.wait(1.0)
        self.play(FadeOut(sign), run_time=0.8)
