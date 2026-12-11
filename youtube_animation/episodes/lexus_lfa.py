"""The Car That Faked Its Own Needle - Lexus LFA story Short (vertical 9:16, ~1:40).

Original script and artwork. Render:
  python render.py episodes/lexus_lfa.py LexusLFA --shorts --burn-subs --preview
  python render.py episodes/lexus_lfa.py LexusLFA --shorts --burn-subs
"""
from __future__ import annotations

import os

import numpy as np
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, PI, Arc, Circle, Create, Dot, Ellipse, FadeIn,
                   FadeOut, Flash, GrowFromCenter, Group, Indicate, LaggedStart, Line,
                   ParametricFunction, Polygon, Rectangle, RoundedRectangle, Text, ValueTracker,
                   VGroup, VMobject, Wiggle, Write, config, linear, rate_functions, there_and_back)

from yt import VoiceoverScene
from yt.shapes import backdrop, glow, live_text, rect

VOICE = "en-US-GuyNeural"     # Microsoft voice with a "passion" style: more energy

BG = "#07070B"
INK = "#121218"
CRIMSON = "#E0313B"
WHITE = "#F4F4F6"
SILVER = "#C9CED6"
GREY = "#6E7480"
AMBER = "#FFB547"
BLUEPRINT = "#0E2A4A"
GREEN = "#4CC38A"
SANS = "Inter"
MONO = "JetBrains Mono"
RNG = np.random.default_rng(10)


def txt(s, size=36, color=WHITE, weight="BOLD", font=SANS):
    return Text(s, font=font, weight=weight, font_size=size, color=color)


def fit(m, width=4.1):
    if m.width > width:
        m.scale_to_fit_width(width)
    return m


def P(x, y):
    return np.array([x, y, 0.0])


# ---------------------------------------------------------------- artwork
def supercar(color=SILVER, outline=False):
    """Low wedge supercar, side view, about 3.8 units long, centred."""
    pts = [P(1.86, -0.12), P(1.9, 0.03), P(1.62, 0.19), P(1.05, 0.29), P(0.55, 0.36),
           P(0.12, 0.6), P(-0.45, 0.63), P(-0.95, 0.5), P(-1.45, 0.39), P(-1.84, 0.35),
           P(-1.9, 0.12), P(-1.84, -0.12), P(-1.5, -0.2), P(0.0, -0.2), P(1.5, -0.2)]
    body = VMobject()
    body.set_points_smoothly([*pts, pts[0]])
    if outline:
        body.set_fill(opacity=0).set_stroke(WHITE, 3)
    else:
        body.set_fill(color, 1).set_stroke(width=0)
    glass = Polygon(P(0.5, 0.33), P(0.12, 0.55), P(-0.45, 0.58), P(-0.9, 0.45), P(-0.95, 0.36),
                    fill_color="#1A1D24", fill_opacity=0 if outline else 1,
                    stroke_color=WHITE, stroke_width=2 if outline else 0)
    intake = Polygon(P(-0.35, 0.05), P(0.15, 0.1), P(0.05, -0.08), P(-0.3, -0.08),
                     fill_color="#1A1D24", fill_opacity=0 if outline else 1,
                     stroke_color=WHITE, stroke_width=2 if outline else 0)
    head = Line(P(1.5, 0.16), P(1.82, 0.06), stroke_color=WHITE, stroke_width=4)
    tail = Line(P(-1.86, 0.27), P(-1.58, 0.31), stroke_color=CRIMSON, stroke_width=5)
    wheels = VGroup()
    for x in (-1.12, 1.12):
        tyre = Circle(radius=0.35, fill_color="#0D0D10", fill_opacity=0 if outline else 1,
                      stroke_color=WHITE if outline else "#0D0D10", stroke_width=3 if outline else 0)
        rim = Circle(radius=0.23, fill_color="#3A3F48", fill_opacity=0 if outline else 1,
                     stroke_color=SILVER, stroke_width=2)
        spokes = VGroup(*[Line(ORIGIN, 0.21 * np.array([np.cos(a), np.sin(a), 0]),
                               stroke_color=SILVER, stroke_width=3) for a in np.arange(5) * 2 * PI / 5])
        caliper = Arc(radius=0.17, start_angle=0.3, angle=1.0, stroke_color=CRIMSON, stroke_width=5)
        wheels.add(VGroup(tyre, rim, spokes, caliper).move_to(P(x, -0.2)))
    car = VGroup(body, glass, intake, head, tail, wheels)
    car.wheels = wheels
    return car


def boxy_sedan(color="#7C828C"):
    body = RoundedRectangle(width=1.3, height=0.36, corner_radius=0.06, fill_color=color, fill_opacity=1,
                            stroke_width=0)
    cabin = Polygon(P(-0.38, 0.18), P(0.42, 0.18), P(0.3, 0.46), P(-0.28, 0.46), fill_color=color,
                    fill_opacity=1, stroke_width=0)
    win = Polygon(P(-0.3, 0.2), P(0.35, 0.2), P(0.26, 0.4), P(-0.22, 0.4), fill_color="#2A2E35",
                  fill_opacity=1, stroke_width=0)
    wheels = VGroup(*[Circle(radius=0.14, fill_color="#111", fill_opacity=1, stroke_width=0).move_to(P(x, -0.18))
                      for x in (-0.4, 0.4)])
    return VGroup(cabin, win, body, wheels)


def tachometer(r=1.45):
    """Neon tachometer 0-9 (x1000 rpm). Returns group with .rpm (ValueTracker) and .needle."""
    def ang(v):
        return np.deg2rad(225 - 270 * v / 9)
    base = Arc(radius=r, start_angle=ang(0), angle=ang(9) - ang(0), stroke_color="#2A2D35", stroke_width=14)
    red = Arc(radius=r, start_angle=ang(8), angle=ang(9) - ang(8), stroke_color=CRIMSON, stroke_width=14)
    ticks = VGroup(*[Line(r * 0.86 * np.array([np.cos(ang(v)), np.sin(ang(v)), 0]),
                          r * 0.97 * np.array([np.cos(ang(v)), np.sin(ang(v)), 0]),
                          stroke_color=CRIMSON if v >= 8 else WHITE, stroke_width=4) for v in range(10)])
    nums = VGroup(*[txt(str(v), 26, CRIMSON if v >= 8 else WHITE).move_to(
        r * 0.7 * np.array([np.cos(ang(v)), np.sin(ang(v)), 0])) for v in range(10)])
    rpm = ValueTracker(0.8)
    needle = Line(ORIGIN, P(r * 0.8, 0), stroke_color=CRIMSON, stroke_width=7)

    def turn(m):
        a = ang(rpm.get_value())
        m.become(Line(ORIGIN, r * 0.82 * np.array([np.cos(a), np.sin(a), 0]), stroke_color=CRIMSON,
                      stroke_width=7).shift(hub.get_center()))
    hub = Dot(ORIGIN, radius=0.09, color=WHITE)
    needle.add_updater(turn)
    g = VGroup(base, red, ticks, nums, needle, hub)
    g.rpm, g.needle, g.hub = rpm, needle, hub
    return g


def pixel_screen(r=0.95, color=CRIMSON):
    dots = VGroup()
    for x in np.arange(-r, r + 0.01, 0.12):
        for y in np.arange(-r, r + 0.01, 0.12):
            if x * x + y * y < r * r:
                dots.add(rect(x - 0.045, y - 0.045, x + 0.045, y + 0.045, "#2A1014"))
    lit = VGroup(*[d for d in dots if abs(d.get_center()[1]) < 0.06 and d.get_center()[0] > -0.6])
    return dots, lit


def carbon_weave(cols=12, rows=10, size=0.3):
    tiles = VGroup()
    for i in range(cols):
        for j in range(rows):
            shade = "#2B2D33" if (i + j) % 2 == 0 else "#17181C"
            t = rect(0, 0, size, size, shade)
            stripe = Line(P(0.03, 0.03), P(size - 0.03, size - 0.03) if (i + j) % 2 == 0
                          else P(size - 0.03, 0.03), stroke_color="#3A3D45", stroke_width=1.5)
            tiles.add(VGroup(t, stripe.move_to(t)).move_to(P(i * size, j * size)))
    return tiles.move_to(ORIGIN)


def v10_top():
    """Ten cylinder bores in a V (top view)."""
    bores = VGroup()
    for side in (-1, 1):
        for k in range(5):
            bores.add(Circle(radius=0.2, fill_color="#2A2D35", fill_opacity=1, stroke_color=SILVER,
                             stroke_width=3).move_to(P(side * (0.35 + 0.05 * k), 1.0 - 0.48 * k)))
    crank = RoundedRectangle(width=0.22, height=2.3, corner_radius=0.1, fill_color="#3A3F48",
                             fill_opacity=1, stroke_width=0).move_to(P(0, 0.05))
    return VGroup(crank, bores)


def price_tag(text):
    t = txt(text, 44, INK)
    body = Polygon(P(-t.width / 2 - 0.5, 0), P(-t.width / 2 - 0.15, 0.42), P(t.width / 2 + 0.25, 0.42),
                   P(t.width / 2 + 0.25, -0.42), P(-t.width / 2 - 0.15, -0.42), fill_color=AMBER,
                   fill_opacity=1, stroke_width=0)
    hole = Circle(radius=0.08, fill_color=BG, fill_opacity=1, stroke_width=0).move_to(P(-t.width / 2 - 0.15, 0))
    return VGroup(body, hole, t.move_to(P(0.1, 0)))


def bubble(text, color=WHITE, tail=1):
    t = txt(text, 30, INK)
    box = RoundedRectangle(width=t.width + 0.45, height=t.height + 0.4, corner_radius=0.2,
                           fill_color=color, fill_opacity=1, stroke_width=0)
    tip = Polygon(P(tail * 0.2, -box.height / 2 + 0.02), P(tail * 0.5, -box.height / 2 + 0.02),
                  P(tail * 0.3, -box.height / 2 - 0.25), fill_color=color, fill_opacity=1, stroke_width=0)
    return VGroup(box, tip, t.move_to(box))


def spotlight(center=P(0, 0.4)):
    cone = Polygon(P(-0.25, 4.1), P(0.25, 4.1), P(2.2, center[1] - 0.55), P(-2.2, center[1] - 0.55),
                   fill_color=WHITE, fill_opacity=0.07, stroke_width=0)
    pool = Ellipse(width=4.2, height=0.5, fill_color=WHITE, fill_opacity=0.08, stroke_width=0).move_to(
        P(0, center[1] - 0.6))
    return VGroup(cone, pool)


# ---------------------------------------------------------------- the video
class LexusLFA(VoiceoverScene):
    subtitle_chars = 24

    def voiceover(self, text, **kw):
        kw.setdefault("voice", VOICE)
        return super().voiceover(text, **kw)

    def construct(self):
        if config.frame_width > config.frame_height:
            raise SystemExit("Render with --shorts: this video is vertical (9:16).")
        self.camera.background_color = BG
        self.mutes = []
        self.hook()
        self.boring_toyota()
        self.start_over()
        self.engine()
        drums_end = self.now
        self.flaws()
        self.ending()
        self.add_music("cinematic", gain=-15, drums=(round(self.drums_start, 1), round(drums_end, 1)),
                       mute=tuple(self.mutes))

    def clear(self, run_time=0.4):
        for m in self.mobjects:
            m.clear_updaters()
        if self.mobjects:
            self.play(FadeOut(Group(*self.mobjects)), run_time=run_time)

    # 1 -------------------------------------------------------------- hook
    def hook(self):
        tach = tachometer().move_to(P(0, 0.9))
        digits_rpm = ValueTracker(800)
        digits = live_text(lambda: f"{int(digits_rpm.get_value()):,}", size=60, color=WHITE).move_to(P(0, -0.95))
        label = txt("RPM", 22, GREY, font=MONO).next_to(digits, DOWN, buff=0.1)
        with self.voiceover("This engine revs so fast... a real needle couldn't keep up!", rate="+25%") as vo:
            self.add(tach, digits, label)
            self.play(FadeIn(tach, scale=0.9), run_time=0.4)
            self.sfx("rev", gain=-8)          # 0.3 s idle, then the 0.6 s rev
            self.wait(0.3)
            # digits get there in 0.6 s, the needle lags far behind
            self.play(digits_rpm.animate.set_value(9000), tach.rpm.animate.set_value(3.2),
                      run_time=0.6, rate_func=linear)
            self.play(tach.rpm.animate.set_value(6.4), run_time=0.9)
            self.play(tach.rpm.animate.set_value(8.8), digits_rpm.animate.set_value(8900), run_time=0.7)
            self.wait(max(0.1, vo.duration - 3.0))
        dots, lit = pixel_screen(0.9)
        dots.move_to(tach.hub)
        lit = VGroup(*[d for d in dots if abs(d.get_center()[1] - tach.hub.get_center()[1]) < 0.07
                       and d.get_center()[0] > tach.hub.get_center()[0] - 0.65])
        with self.voiceover("So they faked one.", rate="+7%") as vo:
            tach.needle.clear_updaters()
            self.play(FadeOut(tach.needle), FadeIn(dots), run_time=0.4)
            self.play(LaggedStart(*[d.animate.set_fill(CRIMSON) for d in lit], lag_ratio=0.08),
                      run_time=max(0.4, vo.duration - 0.3))

        stats = VGroup(*[VGroup(txt(n, 64, c), txt(w, 22, GREY, "MEDIUM", MONO)).arrange(DOWN, buff=0.08)
                         for n, w, c in (("10", "YEARS", WHITE), ("500", "CARS", WHITE), ("1", "SOUND", CRIMSON))]
                       ).arrange(RIGHT, buff=0.45)
        fit(stats, 4.0).move_to(P(0, 1.0))
        with self.voiceover("Ten years. Five hundred cars. And a sound... that still gives people chills.", rate="+15%") as vo:
            self.clear(0.3)
            for s in stats:
                self.play(FadeIn(s, shift=UP * 0.3), run_time=0.35)
                self.wait(max(0.1, vo.duration / 3 - 0.45))

        car = supercar().scale(0.95).move_to(P(0, 0.4))
        streak = Line(P(-3, 0.1), P(3, 0.1), stroke_color=CRIMSON, stroke_width=3)
        title = VGroup(txt("LEXUS", 30, GREY, "MEDIUM"), txt("LFA", 92, WHITE)).arrange(DOWN, buff=0.0).move_to(P(0, 2.3))
        light = spotlight(P(0, 0.4))
        with self.voiceover("This is the story of the Lexus L F A.", sub="This is the story of the Lexus LFA.", rate="+10%") as vo:
            self.play(FadeOut(stats), run_time=0.3)
            self.add(light)
            self.sfx("whoosh", gain=-8)
            car.shift(LEFT * 5)
            self.play(car.animate.shift(RIGHT * 5), Create(streak), FadeIn(light), run_time=1.0,
                      rate_func=rate_functions.ease_out_cubic)
            self.play(FadeIn(title, shift=DOWN * 0.2), FadeOut(streak), run_time=max(0.4, vo.duration - 1.0))
        self.wait(0.4)

    # 2 ------------------------------------------------------- boring Toyota
    def boring_toyota(self):
        cars = VGroup(*[boxy_sedan() for _ in range(3)]).arrange(DOWN, buff=0.45).move_to(P(-1.3, 0.9))
        words = VGroup(*[txt(w, 32, c) for w, c in (("RELIABLE", WHITE), ("SENSIBLE", WHITE), ("BORING.", GREY))])
        for w, c in zip(words, cars):
            fit(w, 2.4).next_to(c, RIGHT, buff=0.3).align_to(P(-0.35, 0), LEFT)
        year = txt("EARLY 2000s", 26, AMBER, font=MONO).move_to(P(0, 3.0))
        with self.voiceover("In the early two thousands, Toyota had a reputation. Reliable. Sensible.", rate="+20%") as vo:
            self.clear(0.4)
            self.play(FadeIn(year), LaggedStart(*[FadeIn(c, shift=RIGHT * 0.3) for c in cars], lag_ratio=0.2),
                      run_time=1.0)
            self.wait(max(0.1, vo.duration * 0.5 - 1.0))
            self.play(FadeIn(words[0]), run_time=0.4)
            self.wait(max(0.1, vo.duration * 0.25 - 0.4))
            self.play(FadeIn(words[1]), run_time=0.4)
        with self.voiceover("Boring.", rate="+5%") as vo:
            self.play(FadeIn(words[2], scale=1.3), cars.animate.set_opacity(0.4), run_time=0.5)

        blueprint = backdrop(BLUEPRINT)
        grid = VGroup(*[Line(P(x, -4.1), P(x, 4.1), stroke_color="#1E4A7A", stroke_width=1) for x in np.arange(-2.4, 2.5, 0.3)],
                      *[Line(P(-2.4, y), P(2.4, y), stroke_color="#1E4A7A", stroke_width=1) for y in np.arange(-4.1, 4.2, 0.3)])
        sketch = supercar(outline=True).scale(1.0).move_to(P(0, 0.9))
        dream = VGroup(txt("THE DREAM:", 26, "#8FB8E8", font=MONO),
                       fit(txt("STAND NEXT TO FERRARI", 34, WHITE), 4.0)).arrange(DOWN, buff=0.12).move_to(P(0, 2.6))
        with self.voiceover("But a small team of engineers had a crazy dream! Build a supercar that could "
                            "stand next to Ferrari.", rate="+23%") as vo:
            self.clear(0.4)
            self.add(blueprint, grid)
            self.play(FadeIn(blueprint), FadeIn(grid), run_time=0.5)
            self.play(Create(sketch, lag_ratio=0.1), run_time=vo.duration * 0.55)
            self.play(Write(dream), run_time=max(0.5, vo.duration * 0.45 - 0.6))

    # 3 -------------------------------------------------------- start over
    def start_over(self):
        car = supercar(SILVER).move_to(P(0, 0.9))
        tag = VGroup(txt("2005", 30, AMBER, font=MONO), txt("ALUMINUM BODY", 30, WHITE)).arrange(DOWN, buff=0.1).move_to(P(0, 2.5))
        years = txt("YEARS OF WORK", 24, GREY, font=MONO).move_to(P(0, -0.3))
        with self.voiceover("By 2005, the car was almost ready. Years of work, in aluminum.", rate="+18%") as vo:
            self.clear(0.4)
            light = spotlight(P(0, 0.9))
            self.add(light)
            self.play(FadeIn(light), FadeIn(car, shift=UP * 0.2), run_time=0.8)
            self.play(FadeIn(tag), run_time=0.5)
            self.play(FadeIn(years), run_time=max(0.4, vo.duration - 1.3))

        stamp_t = txt("SCRAPPED", 60, CRIMSON)
        stamp = VGroup(RoundedRectangle(width=stamp_t.width + 0.4, height=stamp_t.height + 0.3, corner_radius=0.08,
                                        stroke_color=CRIMSON, stroke_width=7), stamp_t).rotate(0.15)
        fit(stamp, 4.0).move_to(P(0, 0.9))
        over = txt("START OVER.", 44, WHITE).move_to(P(0, -0.35))
        with self.voiceover("Then... they made a painful decision. Aluminum wasn't good enough. They threw it "
                            "all away. And started over.", rate="+11%") as vo:
            self.wait(vo.duration * 0.35)
            self.sfx("bang", gain=-14)
            self.play(FadeIn(stamp, scale=1.8), car.animate.set_opacity(0.25), FadeOut(years), run_time=0.3)
            self.wait(max(0.1, vo.duration * 0.4 - 0.3))
            self.play(FadeOut(VGroup(car, stamp, tag)), FadeIn(over, scale=1.2), run_time=0.6)

        weave = carbon_weave(16, 28, 0.3).move_to(P(0, 0))
        shade = backdrop(BG).set_opacity(0.55)
        fiber = txt("CARBON FIBER", 46, WHITE).move_to(P(0, 1.6))
        with self.voiceover("This time, in carbon fiber!", rate="+21%") as vo:
            self.clear(0.3)
            self.play(LaggedStart(*[FadeIn(t) for t in weave], lag_ratio=0.002), run_time=1.0)
            self.add(shade)
            self.play(FadeIn(shade), FadeIn(fiber, scale=1.1), run_time=max(0.4, vo.duration - 1.0))

        threads = VGroup(*[Line(P(-2.0, y), P(2.0, y), stroke_color="#5A5E68", stroke_width=3)
                           for y in np.arange(0.2, 1.75, 0.15)])
        shuttle = RoundedRectangle(width=0.7, height=0.22, corner_radius=0.11, fill_color=AMBER, fill_opacity=1,
                                   stroke_width=0).move_to(P(-1.8, 0.95))
        loom = VGroup(rect(-2.15, 0.0, -1.95, 2.0, "#5C3A21"), rect(1.95, 0.0, 2.15, 2.0, "#5C3A21"),
                      rect(-2.15, 1.95, 2.15, 2.1, "#5C3A21"))
        origin = VGroup(txt("1926", 40, AMBER, font=MONO), fit(txt("TOYODA AUTOMATIC LOOM WORKS", 26, WHITE), 4.0)
                        ).arrange(DOWN, buff=0.1).move_to(P(0, 2.85))
        with self.voiceover("There was no machine to weave it the way they wanted. So Toyota, a company that "
                            "started out building weaving looms, built its own.", rate="+21%") as vo:
            self.clear(0.3)
            self.play(FadeIn(loom), LaggedStart(*[Create(t) for t in threads], lag_ratio=0.1), run_time=1.0)
            self.add(shuttle)
            self.play(shuttle.animate.move_to(P(1.8, 0.95)), run_time=0.8, rate_func=there_and_back)
            self.play(FadeIn(origin, shift=DOWN * 0.2), run_time=0.6)
            rest = max(0.4, vo.duration - 2.4)
            self.play(shuttle.animate.move_to(P(1.8, 0.95)), run_time=rest / 2)
            self.play(shuttle.animate.move_to(P(-1.8, 0.95)), run_time=rest / 2)

    # 4 ------------------------------------------------------------ engine
    def engine(self):
        self.drums_start = self.now
        v10 = v10_top().move_to(P(0, 1.0))
        specs = VGroup(txt("4.8 L", 40, WHITE), txt("V10", 40, CRIMSON), txt("NO TURBO", 40, WHITE)
                       ).arrange(RIGHT, buff=0.35)
        fit(specs).move_to(P(0, -0.65))
        heart = txt("THE HEART", 28, GREY, font=MONO).move_to(P(0, 2.85))
        order = [0, 5, 4, 9, 1, 6, 2, 7, 3, 8]
        clock = [0.0]

        def fire(g, dt):
            clock[0] += dt
            k = order[int(clock[0] * 14) % 10]
            for i, b in enumerate(g[1]):
                b.set_fill(CRIMSON if i == k else "#2A2D35", 1)
        with self.voiceover("And the heart of it? A four point eight liter V10. No turbos!", rate="+23%") as vo:
            self.clear(0.3)
            self.play(FadeIn(heart), FadeIn(v10, scale=0.9), run_time=0.6)
            v10.add_updater(fire)
            self.wait(max(0.1, vo.duration * 0.45 - 0.6))
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in specs], lag_ratio=0.4),
                      run_time=max(0.5, vo.duration * 0.55))

        rpm = ValueTracker(1100)
        counter = live_text(lambda: f"{int(rpm.get_value()):,}", size=84, color=WHITE).move_to(P(0, 1.3))
        rpm_l = txt("RPM", 26, GREY, font=MONO).next_to(counter, DOWN, buff=0.15)
        secs = fit(txt("0.6 SECONDS", 44, CRIMSON), 4.0).move_to(P(0, -0.35))
        with self.voiceover("From idle to nine thousand R P M, in six tenths of a second.", sub="From idle to nine thousand RPM, in six tenths of a second.", rate="+27%") as vo:
            self.clear(0.3)
            self.play(FadeIn(counter), FadeIn(rpm_l), run_time=0.3)
            self.wait(max(0.1, vo.duration * 0.55 - 0.3))
            self.sfx("rev", gain=-10, delay=-0.3)   # skip the idle part
            self.play(rpm.animate.set_value(9000), run_time=0.6, rate_func=linear)
            counter.state["color"] = CRIMSON
            self.play(FadeIn(secs, scale=1.3), run_time=0.3)

        tach = tachometer().move_to(P(0, 1.0))
        dots, _ = pixel_screen(0.9)
        dots.move_to(tach.hub)
        lit = VGroup(*[d for d in dots if abs(d.get_center()[1] - tach.hub.get_center()[1]) < 0.07
                       and d.get_center()[0] > tach.hub.get_center()[0] - 0.65])
        screen = txt("IT'S A SCREEN", 36, WHITE).move_to(P(0, -0.8))
        with self.voiceover("An analog needle physically couldn't follow it. So the tachometer became a screen, "
                            "pretending to be a needle.", rate="+23%") as vo:
            self.clear(0.3)
            self.add(tach)
            self.play(FadeIn(tach), run_time=0.3)
            self.play(tach.rpm.animate.set_value(9), run_time=1.2, rate_func=rate_functions.ease_in_quad)
            self.play(Wiggle(tach.needle, scale_value=1.0, rotation_angle=0.08), run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.45 - 2.1))
            tach.needle.clear_updaters()
            self.play(FadeOut(tach.needle), FadeIn(dots), run_time=0.4)
            self.play(LaggedStart(*[d.animate.set_fill(CRIMSON) for d in lit], lag_ratio=0.08),
                      FadeIn(screen), run_time=max(0.5, vo.duration * 0.55 - 0.5))

        notes = VGroup(*[txt(n, 60, AMBER, "NORMAL", "DejaVu Sans") for n in ("♪", "♫", "♪")])
        for i, n in enumerate(notes):
            n.move_to(P(-1.2 + 1.2 * i, 1.6 + 0.3 * (i % 2)))
        fork = VGroup(Line(P(-0.15, 0.2), P(-0.15, 1.1), stroke_color=SILVER, stroke_width=8),
                      Line(P(0.15, 0.2), P(0.15, 1.1), stroke_color=SILVER, stroke_width=8),
                      Arc(radius=0.15, start_angle=PI, angle=PI, stroke_color=SILVER, stroke_width=8).move_to(P(0, 0.12)),
                      Line(P(0, -0.03), P(0, -0.6), stroke_color=SILVER, stroke_width=8)).move_to(P(0, 0.6))
        yam = VGroup(txt("TUNED BY", 24, GREY, font=MONO), txt("MUSIC ENGINEERS", 40, WHITE)).arrange(DOWN, buff=0.1)
        fit(yam).move_to(P(0, -0.85))
        with self.voiceover("Then Yamaha's music engineers tuned how it sounds. Like an instrument.", rate="+19%") as vo:
            self.clear(0.3)
            self.play(FadeIn(fork, shift=UP * 0.2), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.3) for n in notes], lag_ratio=0.3),
                      Wiggle(fork, scale_value=1.0, rotation_angle=0.03), run_time=1.2)
            self.play(FadeIn(yam), run_time=max(0.4, vo.duration - 1.7))

        phase = [0.0]
        amp = ValueTracker(0.05)

        def wave():
            a = amp.get_value()
            return ParametricFunction(lambda t: P(-2.0 + 4.0 * t, 0.9 + a * np.sin(40 * t + phase[0]) *
                                                  np.sin(PI * t) * (1 + 0.5 * np.sin(97 * t + phase[0] * 1.7))),
                                      t_range=[0, 1, 0.004], stroke_color=CRIMSON, stroke_width=4)
        w = wave()

        def upd(m, dt):
            phase[0] += dt * 25
            m.become(wave())
        w.add_updater(upd)
        listen = txt("LISTEN.", 54, WHITE).move_to(P(0, 3.15))
        red = backdrop(CRIMSON).set_opacity(0)
        peak = txt("9,000 RPM", 46, CRIMSON).move_to(P(0, -1.15))
        mute_from = self.now + 0.2
        with self.voiceover("Listen.", pad=0.1, rate="+3%") as vo:
            self.clear(0.3)
            self.add(red, w)
            self.play(FadeIn(listen), run_time=0.4)
        self.wait(0.5)                                                   # a breath of silence
        self.sfx("rev_long", gain=-1)
        # build-up: the wave and the red light grow with the revs
        self.play(amp.animate.set_value(1.0), red.animate.set_opacity(0.14), run_time=1.4,
                  rate_func=rate_functions.ease_in_quad)
        self.play(FadeIn(peak, scale=1.6), listen.animate.set_color(CRIMSON), run_time=0.25)
        # hold at the top: pulsing, like the engine is screaming
        for _ in range(2):
            self.play(amp.animate.set_value(1.15), red.animate.set_opacity(0.22), run_time=0.7,
                      rate_func=there_and_back)
            self.play(amp.animate.set_value(1.05), run_time=0.6, rate_func=there_and_back)
        # lift off
        self.play(amp.animate.set_value(0.05), red.animate.set_opacity(0), FadeOut(peak),
                  run_time=1.6)
        self.wait(0.3)
        self.mutes.append((round(mute_from, 1), round(self.now, 1)))

    # 5 ------------------------------------------------------------- flaws
    def flaws(self):
        gear = VGroup(Circle(radius=0.55, fill_color="#3A3F48", fill_opacity=1, stroke_width=0),
                      *[rect(-0.1, 0.5, 0.1, 0.75, "#3A3F48").rotate(a, about_point=ORIGIN) for a in np.arange(8) * PI / 4],
                      Circle(radius=0.2, fill_color=BG, fill_opacity=1, stroke_width=0)).move_to(P(-1.05, 1.5))
        harsh = txt("HARSH\nGEARBOX", 28, WHITE).move_to(P(0.85, 1.5))
        tag = price_tag("$375,000").move_to(P(0, -0.2))
        with self.voiceover("It wasn't perfect. The gearbox was harsh. And the price? Almost four hundred "
                            "thousand dollars.", rate="+19%") as vo:
            self.clear(0.4)
            self.play(FadeIn(gear), FadeIn(harsh), run_time=0.5)
            self.play(Wiggle(gear, scale_value=1.05, rotation_angle=0.25, n_wiggles=4), run_time=0.8)
            self.wait(max(0.1, vo.duration * 0.55 - 1.3))
            self.play(FadeIn(tag, shift=DOWN * 0.4, scale=1.2), run_time=0.5)

        bubbles = VGroup(bubble("A TOYOTA?", tail=1).move_to(P(-0.8, 2.3)),
                         bubble("FOR THAT PRICE?!", tail=-1).move_to(P(0.4, 1.2)),
                         bubble("NO WAY.", tail=1).move_to(P(-0.5, 0.1)))
        for b in bubbles:
            fit(b, 4.0)
            b.shift(RIGHT * min(0, 2.15 - b.get_right()[0]) + RIGHT * max(0, -2.15 - b.get_left()[0]))
        with self.voiceover("People laughed! A Toyota? For that price?!", rate="+25%") as vo:
            self.clear(0.3)
            for b in bubbles:
                self.play(FadeIn(b, scale=0.7), run_time=0.3)
                self.wait(max(0.1, vo.duration / 3 - 0.35))

        count = ValueTracker(1)
        number = live_text(lambda: f"{int(count.get_value()):03d}", size=110, color=WHITE).move_to(P(0, 1.3))
        built = txt("CARS BUILT", 26, GREY, font=MONO).next_to(number, DOWN, buff=0.15)
        date = live_text(lambda: "DEC 2010" if count.get_value() < 250 else ("DEC 2011" if count.get_value() < 480 else "DEC 2012"),
                         size=30, color=AMBER).move_to(P(0, 2.75))
        pace = txt("ABOUT ONE A DAY", 28, WHITE).move_to(P(0, -0.35))
        with self.voiceover("Production started in December 2010. About one car a day.", rate="+21%") as vo:
            self.clear(0.3)
            self.play(FadeIn(number), FadeIn(built), FadeIn(date), run_time=0.4)
            self.play(count.animate.set_value(60), FadeIn(pace), run_time=max(0.5, vo.duration - 0.4), rate_func=linear)
        over = txt("THAT'S IT.", 44, CRIMSON).move_to(P(0, -0.35))
        with self.voiceover("Two years later... it was over. Exactly five hundred cars.", rate="+11%") as vo:
            self.play(count.animate.set_value(500), FadeOut(pace), run_time=vo.duration * 0.6,
                      rate_func=rate_functions.ease_out_cubic)
            number.state["color"] = CRIMSON
            self.play(FadeIn(over, scale=1.3), run_time=0.4)

        loss = VGroup(txt("−$", 120, CRIMSON), txt("ON EVERY CAR", 30, WHITE)).arrange(DOWN, buff=0.15).move_to(P(0, 1.1))
        reportedly = txt("(reportedly)", 22, GREY, "MEDIUM").next_to(loss, DOWN, buff=0.15)
        with self.voiceover("And Toyota reportedly lost money on every single one.", rate="+9%") as vo:
            self.clear(0.3)
            self.play(FadeIn(loss[0], scale=1.4), run_time=0.5)
            self.play(FadeIn(loss[1]), FadeIn(reportedly), run_time=max(0.4, vo.duration - 0.5))

    # 6 ------------------------------------------------------------ ending
    def ending(self):
        why = txt("SO WHY?", 70, WHITE).move_to(P(0, 1.0))
        with self.voiceover("So why do it?", rate="+7%") as vo:
            self.clear(0.4)
            self.play(FadeIn(why, scale=1.2), run_time=0.5)
        self.wait(0.5)

        lines = VGroup(fit(txt("NOT TO SELL.", 50, GREY), 4.0), fit(txt("TO PROVE.", 64, CRIMSON), 4.0)
                       ).arrange(DOWN, buff=0.3).move_to(P(0, 1.0))
        with self.voiceover("Because the L F A was never meant to make money. It was meant to prove something.", sub="Because the LFA was never meant to make money. It was meant to prove something.", rate="+15%") as vo:
            self.play(FadeOut(why), FadeIn(lines[0], shift=UP * 0.2), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.55 - 0.5))
            self.play(FadeIn(lines[1], scale=1.2), run_time=0.5)

        car = supercar().move_to(P(0, 0.75))
        light = spotlight(P(0, 0.75))
        halo = glow(P(0, 0.75), CRIMSON, (1.6, 2.3), (0.08, 0.04))
        legend = txt("A LEGEND", 54, WHITE).move_to(P(0, 2.55))
        with self.voiceover("That a company known for sensible cars... could build a legend.", rate="+17%") as vo:
            self.clear(0.4)
            self.add(light, halo)
            self.play(FadeIn(light), FadeIn(halo), FadeIn(car, shift=UP * 0.2), run_time=1.0)
            self.wait(max(0.1, vo.duration * 0.55 - 1.0))
            self.play(FadeIn(legend, shift=DOWN * 0.2), run_time=0.6)

        axes = VGroup(Line(P(-1.8, -0.4), P(1.9, -0.4), stroke_color=GREY, stroke_width=3),
                      Line(P(-1.8, -0.4), P(-1.8, 2.4), stroke_color=GREY, stroke_width=3))
        curve = ParametricFunction(lambda t: P(-1.8 + 3.6 * t, -0.2 + 2.4 * t ** 2.2), t_range=[0, 1, 0.02],
                                   stroke_color=GREEN, stroke_width=6)
        then = txt("2010: $375K", 24, GREY, font=MONO).move_to(P(-0.85, -0.75))
        now = txt("TODAY: 2x+", 34, GREEN).move_to(P(0.6, 2.75))
        with self.voiceover("Today, an L F A can sell for more than twice its original price.", sub="Today, an LFA can sell for more than twice its original price.", rate="+19%") as vo:
            self.clear(0.4)
            self.play(Create(axes), FadeIn(then), run_time=0.6)
            self.play(Create(curve), run_time=max(0.5, vo.duration * 0.6))
            self.play(FadeIn(now, scale=1.2), run_time=0.4)

        q1 = txt("Some things aren't\nbuilt to sell.", 42, GREY, "MEDIUM")
        q2 = txt("They're built to\nbe remembered.", 46, WHITE)
        quote = VGroup(fit(q1), fit(q2)).arrange(DOWN, buff=0.45).move_to(P(0, 1.0))
        with self.voiceover("Some things aren't built to sell.", rate="+5%") as vo:
            self.clear(0.5)
            self.play(FadeIn(q1, shift=UP * 0.2), run_time=max(0.5, vo.duration * 0.6))
        self.wait(0.3)
        with self.voiceover("They're built to be remembered.", rate="+3%") as vo:
            self.play(FadeIn(q2, shift=UP * 0.2), run_time=max(0.5, vo.duration * 0.6))
        self.wait(0.8)
        sign = VGroup(txt("LEXUS LFA", 48, WHITE), fit(txt("2010 \u2013 2012  \u00b7  500 CARS", 24, GREY, "MEDIUM", MONO), 4.0)
                      ).arrange(DOWN, buff=0.15).move_to(P(0, 1.0))
        self.play(FadeOut(quote), run_time=0.5)
        self.sfx("rev", gain=-14)
        self.play(FadeIn(sign, scale=1.05), run_time=0.8)
        self.wait(2.2)
        self.play(FadeOut(sign), run_time=0.8)
