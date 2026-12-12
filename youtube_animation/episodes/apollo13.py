"""Apollo 13 - a 5-part Shorts series (vertical 9:16, ~45 s each).

A mission timer ticks in the corner of every part; parts 1-4 cut hard on the cliffhanger.

Render one part (preview / final):
  python render.py episodes/apollo13.py Part1TheBang --shorts --burn-subs --preview
  python render.py episodes/apollo13.py Part1TheBang --shorts --burn-subs
Parts: Part1TheBang, Part2Lifeboat, Part3SilentKiller, Part4TheBurn, Part5Blackout
"""
from __future__ import annotations

import os

import numpy as np
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, PI, AnnularSector, Arc, Circle, Create,
                   Difference, Dot, Ellipse, FadeIn, FadeOut, Flash, GrowFromCenter, Group,
                   Indicate, LaggedStart, Line, ParametricFunction, Polygon, Rectangle,
                   RoundedRectangle, Text, ValueTracker, VGroup, Wiggle, Write, config,
                   linear, there_and_back)

from yt import VoiceoverScene
from yt.shapes import backdrop, glow, rect

# ---------------------------------------------------------------- palette
SPACE = "#04060B"
PANEL = "#262C36"
PANEL_DARK = "#171B22"
BUTTON = "#3A424F"
AMBER = "#FFB547"
RED = "#FF4A3D"
DARK_RED = "#4A1515"
GREEN = "#5CE08A"
ICE = "#9FD8FF"
WHITE = "#F2F4F7"
GREY = "#8A93A3"
SILVER = "#D7DBE2"
GOLD = "#D9A93E"
EARTH_BLUE = "#2F7DD1"
EARTH_GREEN = "#4E9A5A"
SKIN = "#E2B48F"
MONO = "JetBrains Mono"
SANS = "Inter"
RADIO_VOICE = "en-US-GuyNeural"     # the astronaut / capcom voice on the radio
RNG = np.random.default_rng(13)
os.environ.setdefault("YT_EDGE_RATE", "-10%")   # calmer documentary pace (~45 s per part)


def txt(s, size=30, color=WHITE, weight="BOLD", font=SANS):
    return Text(s, font=font, weight=weight, font_size=size, color=color)


def fit(m, width=4.1):
    if m.width > width:
        m.scale_to_fit_width(width)
    return m


def fmt_met(seconds: int) -> str:
    h, rest = divmod(int(seconds), 3600)
    m, s = divmod(rest, 60)
    return f"T+{h}:{m:02d}:{s:02d}"


def live_text(get, size=28, color=AMBER, font=MONO, edge=None):
    """Text that re-renders whenever get() returns a new string."""
    state = {"s": get(), "color": color, "drawn": color}
    t = Text(state["s"], font=font, weight="BOLD", font_size=size, color=color)

    def update(m):
        s = get()
        if s != state["s"] or state["drawn"] != state["color"]:
            state["s"], state["drawn"] = s, state["color"]
            new = Text(s, font=font, weight="BOLD", font_size=size, color=state["color"])
            new.scale(m.height / new.height if new.height else 1)
            if edge is None:
                new.move_to(m)
            else:
                new.move_to(m, aligned_edge=edge)
            m.become(new)

    t.add_updater(update)
    t.state = state
    return t


# ---------------------------------------------------------------- space props
def starfield(n=110, seed=3):
    rng = np.random.default_rng(seed)
    w, h = config.frame_width, config.frame_height
    return VGroup(*[Dot([rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2), 0],
                        radius=rng.uniform(0.007, 0.022), color=WHITE,
                        fill_opacity=rng.uniform(0.35, 1.0)) for _ in range(n)])


def earth(r=0.6):
    ocean = Circle(radius=r, fill_color=EARTH_BLUE, fill_opacity=1, stroke_width=0)
    lands = VGroup(*[Ellipse(width=w * r, height=h * r, fill_color=EARTH_GREEN, fill_opacity=1,
                             stroke_width=0).rotate(a).move_to([x * r, y * r, 0])
                     for x, y, w, h, a in ((-0.3, 0.2, 0.7, 0.42, 0.5), (0.35, -0.25, 0.45, 0.6, -0.3),
                                           (0.05, 0.6, 0.4, 0.18, 0.1), (-0.25, -0.5, 0.35, 0.2, 0.8))])
    clouds = VGroup(*[Arc(radius=rr * r, start_angle=a, angle=0.9, stroke_color=WHITE,
                          stroke_width=3, stroke_opacity=0.7)
                      for rr, a in ((0.55, 0.3), (0.75, 2.4), (0.35, 4.0), (0.8, 5.2))])
    shade = Difference(Circle(radius=r), Circle(radius=r).shift(LEFT * 0.45 * r)).set_fill(
        "#000000", 0.5).set_stroke(width=0)
    atmo = Circle(radius=r * 1.05, stroke_color=ICE, stroke_width=4, stroke_opacity=0.5)
    return VGroup(glow(ORIGIN, ICE, (r * 1.3, r * 1.7), (0.12, 0.05)), ocean, lands, clouds,
                  shade, atmo)


def moon(r=0.45):
    disc = Circle(radius=r, fill_color="#A7A9AE", fill_opacity=1, stroke_width=0)
    craters = VGroup(*[Circle(radius=cr * r, fill_color="#8E9096", fill_opacity=1, stroke_width=0)
                       .move_to([x * r, y * r, 0]) for x, y, cr in
                       ((-0.3, 0.3, 0.18), (0.25, -0.2, 0.25), (0.1, 0.5, 0.1), (-0.4, -0.35, 0.12),
                        (0.5, 0.25, 0.09))])
    shade = Difference(Circle(radius=r), Circle(radius=r).shift(RIGHT * 0.4 * r)).set_fill(
        "#000000", 0.45).set_stroke(width=0)
    return VGroup(disc, craters, shade)


def spacecraft():
    """Apollo stack pointing right: service module, command module, lunar module."""
    bell = Polygon([-1.25, 0.12, 0], [-1.25, -0.12, 0], [-1.5, -0.27, 0], [-1.5, 0.27, 0],
                   fill_color="#5C6370", fill_opacity=1, stroke_width=0)
    sm = rect(-1.25, -0.3, -0.1, 0.3, SILVER)
    stripes = VGroup(*[Line([x, -0.3, 0], [x, 0.3, 0], stroke_color="#AEB4BE", stroke_width=2)
                       for x in (-1.0, -0.45, -0.25)])
    panel = rect(-0.85, -0.3, -0.5, 0.3, "#C8CDD6")
    cm = Polygon([-0.1, 0.3, 0], [-0.1, -0.3, 0], [0.45, -0.08, 0], [0.45, 0.08, 0],
                 fill_color="#ECEEF2", fill_opacity=1, stroke_width=0)
    window = rect(0.08, 0.04, 0.16, 0.12, AMBER)
    tunnel = rect(0.45, -0.05, 0.56, 0.05, "#9AA1AC")
    ascent = Polygon([-0.28, 0.1, 0], [0.28, 0.1, 0], [0.32, 0.35, 0], [0.15, 0.55, 0],
                     [-0.15, 0.55, 0], [-0.32, 0.35, 0], fill_color="#B9BEC6", fill_opacity=1,
                     stroke_width=0)
    lm_window = Polygon([-0.1, 0.4, 0], [0.0, 0.4, 0], [-0.05, 0.3, 0], fill_color="#1A1F27",
                        fill_opacity=1, stroke_width=0)
    descent = rect(-0.38, -0.32, 0.38, 0.1, GOLD)
    legs = VGroup(*[VGroup(Line([sx * 0.36, -0.2, 0], [sx * 0.6, -0.55, 0], stroke_color="#8C7A4A",
                                stroke_width=4),
                           Ellipse(width=0.16, height=0.05, fill_color="#8C7A4A", fill_opacity=1,
                                   stroke_width=0).move_to([sx * 0.6, -0.57, 0])) for sx in (-1, 1)])
    lm = VGroup(legs, descent, ascent, lm_window).rotate(PI / 2)
    lm.next_to(tunnel, RIGHT, buff=0)
    craft = VGroup(bell, sm, stripes, panel, cm, window, tunnel, lm)
    craft.parts = dict(bell=bell, sm=sm, panel=panel, cm=cm, window=window, lm=lm, descent=descent)
    return craft


def capsule():
    """The command module alone, heat shield down."""
    body = Polygon([-0.55, 0, 0], [0.55, 0, 0], [0.16, 0.85, 0], [-0.16, 0.85, 0],
                   fill_color="#ECEEF2", fill_opacity=1, stroke_width=0)
    nose = rect(-0.16, 0.85, 0.16, 0.98, "#C9CED6")
    shield = Ellipse(width=1.16, height=0.22, fill_color="#5A3E2B", fill_opacity=1,
                     stroke_width=0).move_to([0, 0, 0])
    window = rect(-0.08, 0.45, 0.06, 0.57, "#1A1F27")
    return VGroup(body, nose, shield, window)


def co2(scale=1.0):
    c = Circle(radius=0.075, fill_color="#30343B", fill_opacity=1, stroke_color=GREY, stroke_width=1.5)
    o1 = Circle(radius=0.065, fill_color=RED, fill_opacity=1, stroke_width=0).shift(LEFT * 0.14)
    o2 = o1.copy().shift(RIGHT * 0.28)
    return VGroup(o1, o2, c).scale(scale)


def drifting(group, box, speed=0.25, rng=RNG):
    x0, y0, x1, y1 = box
    vel = {id(m): rng.normal(0, speed, 2) for m in group}

    def update(g, dt):
        for m in g:
            v = vel.setdefault(id(m), rng.normal(0, speed, 2))
            m.shift([v[0] * dt, v[1] * dt, 0])
            x, y, _ = m.get_center()
            if not x0 < x < x1:
                v[0] *= -1
            if not y0 < y < y1:
                v[1] *= -1
            m.rotate(0.6 * dt)

    group.add_updater(update)
    return group


def red_x(m, color=RED, width=8):
    c, w, h = m.get_center(), m.width * 0.6, m.height * 0.6
    return VGroup(Line(c + [-w, h, 0], c + [w, -h, 0], stroke_color=color, stroke_width=width),
                  Line(c + [-w, -h, 0], c + [w, h, 0], stroke_color=color, stroke_width=width))


def stamp(word, color=RED, size=56, angle=0.15):
    t = txt(word, size, color)
    box = RoundedRectangle(width=t.width + 0.35, height=t.height + 0.3, corner_radius=0.08,
                           stroke_color=color, stroke_width=7)
    return fit(VGroup(box, t).rotate(angle), 4.0)


def card(width=4.1, height=2.2):
    return RoundedRectangle(width=width, height=height, corner_radius=0.2, fill_color="#0B0F15",
                            fill_opacity=0.93, stroke_color=AMBER, stroke_width=2)


def meter(name, frac, color=GREEN, width=2.5):
    label = txt(name, 20, WHITE, font=MONO)
    frame = RoundedRectangle(width=width, height=0.26, corner_radius=0.06, stroke_color=GREY,
                             stroke_width=2)
    fill = rect(0, 0, max(0.02, width * frac), 0.2, color)
    fill.move_to(frame, aligned_edge=LEFT).shift(RIGHT * 0.03)
    g = VGroup(label, VGroup(frame, fill)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
    g.fill_bar, g.full = fill, width - 0.06
    return g


def drain(m, frac, color=None):
    anim = m.fill_bar.animate.stretch_to_fit_width(max(0.02, m.full * frac), about_edge=LEFT)
    if color:
        anim = anim.set_color(color)
    return anim


def thermometer(frac=0.8):
    tube = RoundedRectangle(width=0.26, height=1.6, corner_radius=0.13, stroke_color=WHITE,
                            stroke_width=3).move_to([0, 0.35, 0])
    bulb = Circle(radius=0.21, fill_color=RED, fill_opacity=1, stroke_color=WHITE,
                  stroke_width=3).move_to([0, -0.55, 0])
    mercury = rect(-0.06, -0.45, 0.06, -0.45 + 1.45 * frac, RED)
    g = VGroup(mercury, tube, bulb)
    g.mercury = mercury
    return g


def snowflake(size=0.18, color=WHITE):
    return VGroup(*[Line(ORIGIN, [size * np.cos(a), size * np.sin(a), 0], stroke_color=color,
                         stroke_width=2) for a in np.arange(6) * PI / 3])


# ---------------------------------------------------------------- interiors
def cabin(lm=False, seed=5):
    """Cockpit seen from behind the crew: console, windows, warning lights, three heads."""
    rng = np.random.default_rng(seed)
    bg = backdrop("#11151B")
    console = RoundedRectangle(width=4.4, height=2.5, corner_radius=0.15, fill_color=PANEL,
                               fill_opacity=1, stroke_width=0).move_to([0, 0.45, 0])
    buttons, lit = VGroup(), VGroup()
    for y in np.arange(-0.55, 1.05, 0.27):
        for x in np.arange(-1.9, 1.95, 0.32):
            b = rect(x - 0.09, y - 0.06, x + 0.09, y + 0.06, BUTTON)
            if rng.random() < 0.22:
                b.set_fill(rng.choice([GREEN, AMBER, "#7FB8FF"]), 0.9)
                lit.add(b)
            buttons.add(b)
    warnings = VGroup(*[rect(x - 0.22, 1.33, x + 0.22, 1.5, DARK_RED) for x in np.arange(-1.65, 1.8, 0.55)])
    if lm:   # the lunar module has small triangular windows
        windows = VGroup(*[Polygon([sx * 0.3, 2.45, 0], [sx * 1.4, 2.45, 0], [sx * 0.3, 1.85, 0],
                                   fill_color=SPACE, fill_opacity=1, stroke_color=GREY,
                                   stroke_width=4) for sx in (-1, 1)])
    else:
        windows = VGroup(*[RoundedRectangle(width=1.0, height=0.55, corner_radius=0.15, fill_color=SPACE,
                                            fill_opacity=1, stroke_color=GREY, stroke_width=4)
                           .move_to([x, 2.1, 0]) for x in (-1.2, 0, 1.2)])
    stars = VGroup(*[Dot(w.get_center() + [rng.uniform(-0.3, 0.3), rng.uniform(-0.12, 0.12), 0],
                         radius=0.012, color=WHITE) for w in windows for _ in range(4)])
    heads = VGroup()
    for x in (-1.3, 0, 1.3):
        heads.add(VGroup(
            Ellipse(width=1.05, height=0.6, fill_color="#DADDE2", fill_opacity=1,
                    stroke_width=0).move_to([x, -1.75, 0]),
            Circle(radius=0.33, fill_color="#EDEDED", fill_opacity=1, stroke_width=0).move_to([x, -1.2, 0]),
            rect(x - 0.33, -1.42, x + 0.33, -1.3, "#6B4A2E"),
            Circle(radius=0.1, fill_color="#2A2A2A", fill_opacity=1, stroke_width=0).move_to([x - 0.32, -1.25, 0]),
            Circle(radius=0.1, fill_color="#2A2A2A", fill_opacity=1, stroke_width=0).move_to([x + 0.32, -1.25, 0])))
    g = VGroup(bg, windows, stars, console, buttons, warnings, heads)
    g.lit, g.warnings, g.heads, g.windows = lit, warnings, heads, windows
    return g


def blink(group, color=RED, off=DARK_RED, period=0.5):
    clock = [0.0]

    def update(g, dt):
        clock[0] += dt
        on = (clock[0] % period) < period / 2
        g.set_fill(color if on else off, 1)

    group.add_updater(update)
    return group


def mission_control(seed=2):
    rng = np.random.default_rng(seed)
    bg = backdrop("#0D131C")
    screen = rect(-2.1, 1.0, 2.1, 2.5, "#0F2A22")
    screen_frame = Rectangle(width=4.2, height=1.5, stroke_color="#39414D", stroke_width=5).move_to(screen)
    track = ParametricFunction(lambda t: np.array([-1.8 + 3.6 * t, 1.35 + 0.9 * np.sin(PI * t) * 0.9, 0]),
                               t_range=[0, 1, 0.02], stroke_color=GREEN, stroke_width=3)
    people = VGroup()
    for x in (-1.5, -0.5, 0.5, 1.5):
        people.add(Ellipse(width=0.8, height=0.55, fill_color="#1E2530", fill_opacity=1,
                           stroke_width=0).move_to([x, -0.45, 0]),
                   Circle(radius=0.2, fill_color="#1E2530", fill_opacity=1, stroke_width=0).move_to([x, -0.02, 0]))
    consoles = VGroup(rect(-2.4, -1.6, 2.4, -0.55, "#2B323D"))
    for x in np.arange(-2.0, 2.1, 0.55):
        consoles.add(rect(x - 0.2, -0.95, x + 0.2, -0.68, rng.choice(["#1F6B4E", "#2E5E8A"])))
    return VGroup(bg, screen, screen_frame, track, people, consoles)


# ---------------------------------------------------------------- series base
class ApolloPart(VoiceoverScene):
    subtitle_chars = 24

    def voiceover(self, text, pad=0.45, **kw):
        return super().voiceover(text, pad=pad, **kw)
    part = 0
    title = ""
    met_start = 0               # mission elapsed time at the start, in seconds
    next_title: str | None = None

    def construct(self):
        if config.frame_width > config.frame_height:
            raise SystemExit("Render with --shorts: this series is vertical (9:16).")
        self.chrome()
        self.story()
        self.ending()
        self.add_ambience("hum", gain=-26)

    # header + ticking mission timer, always on top
    def chrome(self):
        badge_t = txt(f"PART {self.part}/5", 20, SPACE)
        badge = VGroup(RoundedRectangle(width=badge_t.width + 0.3, height=0.36, corner_radius=0.18,
                                        fill_color=AMBER, fill_opacity=1, stroke_width=0), badge_t)
        badge_t.move_to(badge[0])
        badge.move_to([-2.1, 3.62, 0], aligned_edge=LEFT)
        title = fit(txt(self.title, 40), 4.2).move_to([-2.1, 3.1, 0], aligned_edge=LEFT)
        t0 = self.now
        self.met_running = True
        self.met_value = [self.met_start]

        def met():
            if getattr(self, "met_running", True):
                self.met_value[0] = self.met_start + int(self.now - t0)
            return fmt_met(self.met_value[0])

        self.met_fn = met
        self.timer = live_text(met, size=24, color=AMBER, edge=RIGHT).move_to([2.1, 3.62, 0], aligned_edge=RIGHT)
        dot = Dot([0, 0, 0], radius=0.05, color=RED).next_to(self.timer, LEFT, buff=0.12)
        blink(VGroup(dot), RED, "#3A1010", 1.0)
        self.header = VGroup(badge, title, dot, self.timer).set_z_index(10)
        scrim = rect(-2.4, 2.75, 2.4, 4.1, SPACE, opacity=0.55).set_z_index(9)
        self.add(scrim, self.header)

    def set_timer_color(self, color):
        self.timer.state["color"] = color

    def clear(self, run_time=0.4, keep=()):
        keep = set(map(id, keep)) | {id(m) for m in self.header} | {id(self.header)}
        gone = [m for m in self.mobjects if id(m) not in keep and m.z_index < 9]
        for m in gone:
            m.clear_updaters()
        if gone:
            self.play(FadeOut(Group(*gone)), run_time=run_time)

    def ending(self):
        """Hard cut on the cliffhanger, then a 'next part' card."""
        if not self.next_title:
            return
        black = backdrop(SPACE).set_z_index(30)
        self.add(black)
        self.sfx("click", gain=-4)
        self.wait(0.35)
        nxt = VGroup(txt("NEXT", 26, GREY), txt(f"PART {self.part + 1}", 54, AMBER),
                     fit(txt(self.next_title, 40, WHITE), 4.0)).arrange(DOWN, buff=0.15).set_z_index(31)
        self.play(FadeIn(nxt, shift=UP * 0.2), run_time=0.35)
        self.wait(1.1)

    def flash(self, color=WHITE, opacity=0.85, run_time=0.5):
        f = backdrop(color).set_opacity(opacity).set_z_index(20)
        self.add(f)
        self.play(f.animate.set_opacity(0), run_time=run_time)
        self.remove(f)

    def shake(self, group, run_time=0.6, amp=0.08):
        """Quick camera-style shake of a group."""
        def jitter(m, alpha):
            m.shift(RNG.normal(0, amp * (1 - alpha), 3) * [1, 1, 0])
        start = group.copy()
        from manim import UpdateFromAlphaFunc
        self.play(UpdateFromAlphaFunc(group, lambda m, a: (m.become(start), jitter(m, a))),
                  run_time=run_time)
        group.become(start)


# ======================================================================== PART 1
class Part1TheBang(ApolloPart):
    part, title, met_start, next_title = 1, "THE BANG", 55 * 3600 + 54 * 60 + 53 - 7, "LIFEBOAT"

    def story(self):
        stars = starfield()
        home = earth(0.5).move_to([-1.35, -1.2, 0])
        target = moon(0.38).move_to([1.4, 2.15, 0])
        craft = spacecraft().scale(0.55).rotate(0.5).move_to([0.25, 0.55, 0])
        path = ParametricFunction(lambda t: np.array([-1.35 + 1.55 * t, -1.2 + 1.7 * t ** 0.8, 0]),
                                  t_range=[0.12, 0.85, 0.02], stroke_color=AMBER, stroke_width=2)
        path.set_stroke(opacity=0.6)
        dist = VGroup(txt("200,000 MILES", 26, WHITE), txt("from home", 22, GREY, "MEDIUM")
                      ).arrange(DOWN, buff=0.06)
        fit(dist, 2.6).move_to([0.75, -0.85, 0])
        crew = txt("3 ASTRONAUTS", 30, WHITE).move_to([0.6, 1.55, 0])

        with self.voiceover("Fifty-five hours into the mission. Three astronauts, two hundred "
                            "thousand miles from home.") as vo:
            self.add(stars)
            self.play(FadeIn(stars), FadeIn(home), FadeIn(target), run_time=0.8)
            self.play(Create(path), FadeIn(craft, shift=UP * 0.2 + RIGHT * 0.2), run_time=1.2)
            self.play(FadeIn(crew, shift=UP * 0.2), run_time=0.6)
            self.play(FadeIn(dist), craft.animate.shift(RIGHT * 0.12 + UP * 0.08),
                      run_time=max(0.5, vo.duration - 2.6), rate_func=linear)

        cab = cabin()
        with self.voiceover("Then... a bang. The ship shudders. Warning lights flood the cabin.") as vo:
            self.wait(0.75)
            self.sfx("bang", gain=-2)
            debris = VGroup(*[Dot(craft.parts["panel"].get_center(), radius=RNG.uniform(0.02, 0.05),
                                  color=RNG.choice([SILVER, GREY, "#FFD9A0"])) for _ in range(22)])
            craft.parts["panel"].set_fill("#22252B")
            self.add(debris)
            self.flash()
            self.play(*[d.animate.shift(RNG.normal(0, 1.1, 3) * [1, 1, 0]).set_opacity(0) for d in debris],
                      Wiggle(craft, scale_value=1.04, rotation_angle=0.06), run_time=0.9)
            self.clear(0.25)
            self.add(cab)
            self.sfx("alarm", gain=-12)
            blink(cab.warnings)
            self.play(FadeIn(cab), run_time=0.3)
            self.shake(cab, run_time=max(0.4, vo.duration - 2.6))

        quote = VGroup(txt("“WE'VE HAD", 38, WHITE), txt("A PROBLEM.”", 38, WHITE),
                       txt("— JIM LOVELL", 22, AMBER, "MEDIUM")).arrange(DOWN, buff=0.1)
        q_card = card(4.0, quote.height + 0.5)
        q = VGroup(q_card, quote).move_to([0, 0.6, 0])
        with self.voiceover("Jim Lovell calls Houston:") as vo:
            self.play(FadeIn(q_card), run_time=0.3)
        with self.voiceover("We've had a problem.", voice=RADIO_VOICE, radio=True) as vo:
            self.sfx("static", gain=-20)
            self.play(LaggedStart(*[FadeIn(l, shift=UP * 0.1) for l in quote], lag_ratio=0.35),
                      run_time=vo.duration * 0.8)

        board = card(4.1, 2.75).move_to([0, 0.75, 0])
        t2 = meter("O2 TANK 2", 0.85, width=2.1)
        t1 = meter("O2 TANK 1", 0.85, width=2.1)
        pw = meter("POWER", 0.9, AMBER, width=2.1)
        gauges = VGroup(t2, t1, pw).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to(board).shift(LEFT * 0.55)
        tag2 = txt("EXPLODED", 20, RED, font=MONO).next_to(t2[1], RIGHT, buff=0.12)
        tag1 = txt("LEAKING", 20, AMBER, font=MONO).next_to(t1[1], RIGHT, buff=0.12)
        for tag in (tag2, tag1):
            fit(tag, 1.0)
        with self.voiceover("Oxygen tank two has exploded. Tank one is leaking too. Power is "
                            "draining. Oxygen is draining.") as vo:
            self.play(FadeOut(q), FadeIn(board), FadeIn(gauges), run_time=0.5)
            part = (vo.duration - 0.5) / 3
            self.play(drain(t2, 0.0, RED), FadeIn(tag2, scale=1.4), run_time=part)
            self.play(drain(t1, 0.55, AMBER), FadeIn(tag1), run_time=part)
            self.play(drain(pw, 0.3, RED), drain(t1, 0.35, RED), run_time=part, rate_func=linear)

        self.clear(0.3)
        big_moon = moon(1.1).move_to([0, 0.6, 0])
        landing = txt("MOON LANDING", 30, WHITE).next_to(big_moon, DOWN, buff=0.25)
        cancel = stamp("CANCELLED", RED, 50, 0.18).move_to(big_moon)
        with self.voiceover("And the Moon landing? Cancelled.") as vo:
            self.add(stars)
            self.play(FadeIn(big_moon, scale=0.8), FadeIn(landing), run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.55 - 0.6))
            self.sfx("click", gain=-2)
            self.play(FadeIn(cancel, scale=1.8), run_time=0.25)

        goal_earth = earth(0.9).move_to([0, 0.75, 0])
        goal = VGroup(txt("ONE GOAL:", 26, GREY), txt("GET HOME ALIVE", 40, GREEN)).arrange(
            DOWN, buff=0.1).move_to([0, -0.85, 0])
        with self.voiceover("Now there's only one goal: get home alive.") as vo:
            self.play(FadeOut(VGroup(big_moon, landing, cancel)), FadeIn(goal_earth, scale=0.7), run_time=0.6)
            self.play(Write(fit(goal)), run_time=max(0.4, vo.duration - 0.7))

        need = VGroup(*[rect(0, 0, 0.8, 0.5, GREEN) for _ in range(4)]).arrange(RIGHT, buff=0.12)
        built = VGroup(*[rect(0, 0, 0.8, 0.5, AMBER) for _ in range(2)]).arrange(RIGHT, buff=0.12)
        rows = VGroup(VGroup(txt("THEY NEED", 22, GREY, font=MONO), need).arrange(DOWN, aligned_edge=LEFT, buff=0.1),
                      VGroup(txt("BUILT FOR", 22, GREY, font=MONO), built).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([0, 0.7, 0])
        days_n = txt("4 DAYS", 26, GREEN).next_to(need, DOWN, buff=0.0).align_to(need, RIGHT)
        days_b = txt("2 DAYS", 26, AMBER).next_to(built, RIGHT, buff=0.2)
        days_n.next_to(rows[0][0], RIGHT, buff=0.3)
        gap = VGroup(*[Rectangle(width=0.8, height=0.5, stroke_color=RED, stroke_width=3)
                       .move_to(need[i]).align_to(built, DOWN) for i in (2, 3)])
        with self.voiceover("They have four days. The spacecraft was built to last two.") as vo:
            self.play(FadeOut(VGroup(goal_earth, goal)), run_time=0.3)
            self.play(FadeIn(rows[0][0]), LaggedStart(*[GrowFromCenter(b) for b in need], lag_ratio=0.2),
                      FadeIn(days_n), run_time=1.0)
            self.wait(max(0.1, vo.duration * 0.45 - 1.3))
            self.play(FadeIn(rows[1][0]), LaggedStart(*[GrowFromCenter(b) for b in built], lag_ratio=0.3),
                      FadeIn(days_b), run_time=0.8)
            self.play(Create(gap), run_time=0.5)

        with self.voiceover("Timer started.") as vo:
            self.clear(0.25)
            self.set_timer_color(RED)
            big = fit(live_text(self.met_fn, size=62, color=RED), 4.0).move_to([0, 0.6, 0])
            label = txt("MISSION CLOCK", 22, GREY, font=MONO).next_to(big, UP, buff=0.2)
            self.play(FadeIn(big, scale=0.5), FadeIn(label), run_time=0.5)
            self.sfx("beep", gain=-4)
        self.wait(0.7)


# ======================================================================== PART 2
class Part2Lifeboat(ApolloPart):
    part, title, met_start, next_title = 2, "LIFEBOAT", 58 * 3600, "THE SILENT KILLER"

    def story(self):
        stars = starfield(seed=8)
        craft = spacecraft().scale(0.95).move_to([0, 0.85, 0])
        p = craft.parts
        with self.voiceover("The command ship is dying.") as vo:
            self.add(stars)
            self.play(FadeIn(stars), FadeIn(craft), run_time=0.6)
            self.play(p["window"].animate.set_fill("#333840"), p["cm"].animate.set_fill("#7D838E"),
                      p["sm"].animate.set_fill("#6F7682"), run_time=max(0.4, vo.duration - 0.6))

        dots = VGroup(*[Dot(p["cm"].get_center() + [0, (i - 1) * 0.12, 0], radius=0.06, color=GREEN)
                        for i in range(3)])
        lm_label = txt("LUNAR MODULE", 24, GOLD).next_to(p["lm"], DOWN, buff=0.3)
        lm_label.shift(RIGHT * min(0, 2.1 - lm_label.get_right()[0]))
        spec = VGroup(txt("BUILT FOR", 22, GREY, font=MONO),
                      txt("2 MEN · 2 DAYS", 36, WHITE)).arrange(DOWN, buff=0.1).move_to([0, -1.05, 0])
        with self.voiceover("So the crew climbs into the lunar module, a tiny lander built for "
                            "two men for two days.") as vo:
            self.play(FadeIn(dots), run_time=0.3)
            self.play(LaggedStart(*[d.animate.move_to(p["lm"].get_center() + [(i - 1) * 0.15, 0, 0])
                                    for i, d in enumerate(dots)], lag_ratio=0.3), run_time=1.4)
            self.play(Indicate(p["lm"], color="#FFE08A", scale_factor=1.1), FadeIn(lm_label), run_time=0.8)
            self.wait(max(0.1, vo.duration - 3.4))
            self.play(FadeIn(spec, shift=UP * 0.2), run_time=0.6)

        new_spec = VGroup(txt("MUST KEEP", 22, GREY, font=MONO),
                          txt("3 MEN · 4 DAYS", 36, RED)).arrange(DOWN, buff=0.1).move_to(spec)
        with self.voiceover("Now it must keep three men alive for four.") as vo:
            self.play(FadeOut(spec, shift=UP * 0.3), FadeIn(new_spec, shift=UP * 0.3), run_time=0.6)
            self.play(Indicate(new_spec[1], color=RED), run_time=max(0.4, vo.duration - 0.6))

        self.clear(0.3)
        cab = cabin(lm=True)
        pw = meter("POWER", 0.8, AMBER, 2.2)
        ox = meter("OXYGEN", 0.8, GREEN, 2.2)
        meters = VGroup(pw, ox).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        m_card = VGroup(card(2.7, 1.5), meters).move_to([0.75, 0.55, 0])
        meters.move_to(m_card[0])
        switches = VGroup(*[RoundedRectangle(width=0.12, height=0.32, corner_radius=0.05, fill_color=SILVER,
                                             fill_opacity=1, stroke_width=0).rotate(0.4).move_to([-1.75 + 0.3 * i, 0.55, 0])
                            for i in range(4)])
        with self.voiceover("Every switch they flip burns precious power. Every breath uses oxygen.") as vo:
            self.add(cab)
            self.play(FadeIn(cab), FadeIn(m_card), FadeIn(switches), run_time=0.5)
            half = (vo.duration - 0.5) / 2
            for i, s in enumerate(switches):
                self.sfx("click", gain=-10)
                self.play(s.animate.rotate(-0.8), drain(pw, 0.8 - 0.1 * (i + 1)), run_time=half / 4)
            puffs = VGroup(*[Circle(radius=0.08, fill_color=WHITE, fill_opacity=0.3, stroke_width=0)
                             .move_to(h[1].get_top()) for h in cab.heads])
            self.play(puffs.animate.shift(UP * 0.5).scale(2).set_opacity(0), drain(ox, 0.55), run_time=half)

        icons = VGroup(
            VGroup(Polygon([0, -0.3, 0], [0.22, 0.0, 0], [0.08, 0.05, 0], [0.12, 0.32, 0], [-0.2, -0.05, 0],
                           [-0.05, -0.05, 0], fill_color="#FF8A3D", fill_opacity=1, stroke_width=0),
                   txt("HEATERS", 18, WHITE, font=MONO).shift(DOWN * 0.55)),
            VGroup(Circle(radius=0.22, fill_color="#FFE27A", fill_opacity=1, stroke_width=0).shift(UP * 0.05),
                   rect(-0.1, -0.3, 0.1, -0.15, GREY), txt("LIGHTS", 18, WHITE, font=MONO).shift(DOWN * 0.55)),
            VGroup(RoundedRectangle(width=0.6, height=0.42, corner_radius=0.05, fill_color="#3F7FD0",
                                    fill_opacity=1, stroke_width=0).shift(UP * 0.05),
                   rect(-0.15, -0.3, 0.15, -0.2, GREY), txt("COMPUTERS", 18, WHITE, font=MONO).shift(DOWN * 0.55)),
        ).arrange(RIGHT, buff=0.35).move_to([0, 0.55, 0])
        i_card = card(4.1, 1.7).move_to(icons)
        title = txt("HOUSTON: SHUT IT ALL DOWN", 24, AMBER, font=MONO)
        fit(title, 3.9).next_to(i_card, UP, buff=0.12)
        with self.voiceover("Houston orders everything shut down: heaters, lights, computers.") as vo:
            self.play(FadeOut(m_card), FadeOut(switches), FadeIn(i_card), FadeIn(icons), FadeIn(title), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.4 - 0.5))
            part = vo.duration * 0.6 / 3
            xs = VGroup(*[red_x(ic[0]) for ic in icons])
            for ic, x in zip(icons, xs):
                self.sfx("click", gain=-6)
                self.play(ic[0].animate.set_fill(GREY, 0.5), Create(x), run_time=part)
            self.play(cab.lit.animate.set_fill(BUTTON, 1), run_time=0.3)

        cold = backdrop(ICE).set_opacity(0.0)
        frost = VGroup(*[snowflake(RNG.uniform(0.08, 0.16), WHITE).move_to(
            w.get_center() + [RNG.uniform(-0.6, 0.6), RNG.uniform(-0.2, 0.25), 0]) for w in cab.windows for _ in range(5)])
        temp = VGroup(thermometer(0.7)).move_to([1.6, 0.4, 0])
        with self.voiceover("The cabin starts to freeze.") as vo:
            self.play(FadeOut(VGroup(i_card, icons, title, xs)), run_time=0.3)
            self.add(cold)
            self.play(cold.animate.set_opacity(0.14), LaggedStart(*[FadeIn(f, scale=0.3) for f in frost], lag_ratio=0.05),
                      FadeIn(temp), run_time=max(0.6, vo.duration - 0.3))
            self.play(temp[0].mercury.animate.stretch_to_fit_height(0.3, about_edge=DOWN).set_color(ICE), run_time=0.8)

        check = VGroup(Circle(radius=0.35, fill_color=GREEN, fill_opacity=1, stroke_width=0),
                       Line([-0.15, 0, 0], [-0.03, -0.13, 0], stroke_color=SPACE, stroke_width=8),
                       Line([-0.03, -0.13, 0], [0.18, 0.15, 0], stroke_color=SPACE, stroke_width=8)).move_to([0, 0.55, 0])
        with self.voiceover("Their lifeboat is working.") as vo:
            self.play(GrowFromCenter(check), run_time=0.5)

        molecules = VGroup(*[co2(0.9).move_to([RNG.uniform(-1.9, 1.9), RNG.uniform(-1.0, 2.2), 0]).set_opacity(0)
                             for _ in range(14)])
        drifting(molecules, (-2.0, -1.2, 2.0, 2.4), 0.2)
        redglow = backdrop(RED).set_opacity(0)
        with self.voiceover("But something invisible is about to kill them.") as vo:
            self.play(FadeOut(check), run_time=0.3)
            self.add(molecules, redglow)
            self.play(molecules.animate.set_opacity(0.85), redglow.animate.set_opacity(0.12),
                      run_time=max(0.6, vo.duration - 0.3))
        self.wait(0.3)


# ======================================================================== PART 3
class Part3SilentKiller(ApolloPart):
    part, title, met_start, next_title = 3, "THE SILENT KILLER", 80 * 3600, "THE BURN"

    def story(self):
        cab = cabin(lm=True, seed=9)
        cab.lit.set_fill(BUTTON, 1)
        cold = backdrop(ICE).set_opacity(0.1)
        with self.voiceover("Three men breathing in a tiny capsule.") as vo:
            self.add(cab, cold)
            self.play(FadeIn(cab), run_time=0.5)
            for _ in range(2):
                puffs = VGroup(*[Circle(radius=0.08, fill_color=WHITE, fill_opacity=0.35, stroke_width=0)
                                 .move_to(h[1].get_top()) for h in cab.heads])
                self.add(puffs)
                self.play(puffs.animate.shift(UP * 0.5).scale(2).set_opacity(0),
                          run_time=max(0.4, (vo.duration - 0.5) / 2))
                self.remove(puffs)

        molecules = VGroup(*[co2().move_to([RNG.uniform(-1.9, 1.9), RNG.uniform(-0.9, 2.3), 0]) for _ in range(30)])
        for m in molecules:
            m.set_opacity(0)
        drifting(molecules, (-2.0, -1.0, 2.0, 2.4), 0.25)
        level = meter("CO2 LEVEL", 0.25, AMBER, 2.4)
        filt = VGroup(RoundedRectangle(width=0.9, height=0.9, corner_radius=0.08, fill_color="#3B4048",
                                       fill_opacity=1, stroke_color=GREY, stroke_width=3),
                      txt("FILTER", 16, WHITE, font=MONO).shift(UP * 0.12),
                      txt("FULL", 20, RED, font=MONO).shift(DOWN * 0.18))
        info = VGroup(level, filt).arrange(RIGHT, buff=0.3)
        i_card = VGroup(card(4.1, 1.45), info).move_to([0, 0.55, 0])
        info.move_to(i_card[0])
        with self.voiceover("Carbon dioxide is rising. The filters are full.") as vo:
            self.add(molecules)
            self.play(LaggedStart(*[m.animate.set_opacity(0.9) for m in molecules], lag_ratio=0.05),
                      FadeIn(i_card), run_time=vo.duration * 0.5)
            self.play(drain(level, 0.85, RED), Indicate(filt[2], color=RED, scale_factor=1.3),
                      run_time=vo.duration * 0.45)

        square = VGroup(rect(-0.45, -0.45, 0.45, 0.45, "#5B636F"),
                        VGroup(*[Line([-0.35, y, 0], [0.35, y, 0], stroke_color="#828A96", stroke_width=3)
                                 for y in np.arange(-0.3, 0.35, 0.15)]),
                        txt("SPARE", 18, WHITE, font=MONO).shift(DOWN * 0.7)).move_to([-1.15, 0.6, 0])
        socket = VGroup(Circle(radius=0.48, fill_color="#14181E", fill_opacity=1, stroke_color=SILVER, stroke_width=6),
                        txt("LANDER", 18, WHITE, font=MONO).shift(DOWN * 0.75)).move_to([1.15, 0.6, 0])
        shapes = VGroup(txt("SQUARE", 26, AMBER).next_to(square, UP, buff=0.15),
                        txt("ROUND", 26, ICE).next_to(socket, UP, buff=0.15))
        s_card = card(4.1, 2.3).move_to([0, 0.55, 0])
        with self.voiceover("Spare ones exist, but they're the wrong shape: square, and the "
                            "lander takes round ones.") as vo:
            self.play(FadeOut(i_card), molecules.animate.set_opacity(0.35), FadeIn(s_card), run_time=0.4)
            self.play(FadeIn(square, shift=UP * 0.2), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.45 - 0.9))
            self.play(FadeIn(socket, shift=UP * 0.2), FadeIn(shapes), run_time=0.6)
            self.play(square[0].animate.move_to(socket[0]).scale(0.95), run_time=0.6)
            self.sfx("click", gain=-4)
            self.play(Wiggle(square[0], scale_value=1.05, rotation_angle=0.08), run_time=0.5)
            self.play(Create(red_x(socket[0])), run_time=0.3)

        air = ValueTracker(42 * 3600)
        countdown = live_text(lambda: "{:02d}:{:02d}:{:02d}".format(int(air.get_value()) // 3600,
                                                                    int(air.get_value()) % 3600 // 60,
                                                                    int(air.get_value()) % 60), size=58, color=RED)
        alarm = VGroup(txt("AIR LEFT", 30, RED), countdown).arrange(DOWN, buff=0.2)
        a_card = VGroup(card(4.1, 1.9).set_stroke(RED, 4), alarm).move_to([0, 0.6, 0])
        alarm.move_to(a_card[0])
        with self.voiceover("Warning alarm: forty-two hours of air left.") as vo:
            self.clear(0.3, keep=(cab, cold, molecules))
            self.sfx("alarm", gain=-12)
            blink(cab.warnings)
            self.play(FadeIn(a_card, scale=1.1), molecules.animate.set_opacity(0.8), run_time=0.4)
            self.play(air.animate.set_value(42 * 3600 - 47), run_time=max(0.5, vo.duration - 0.4), rate_func=linear)

        ground = mission_control()
        table = rect(-2.2, -1.5, 2.2, 1.6, "#6E4B2E")
        table_edge = Rectangle(width=4.4, height=3.1, stroke_color="#4A3220", stroke_width=8).move_to(table)
        tape = VGroup(Circle(radius=0.38, fill_color="#9AA1AC", fill_opacity=1, stroke_width=0),
                      Circle(radius=0.17, fill_color="#6E4B2E", fill_opacity=1, stroke_width=0))
        bag = Polygon([-0.45, -0.35, 0], [0.4, -0.4, 0], [0.5, 0.35, 0], [-0.35, 0.42, 0],
                      fill_color="#DDEBFF", fill_opacity=0.45, stroke_color=WHITE, stroke_width=2)
        board = rect(-0.55, -0.35, 0.55, 0.35, "#C69C6D")
        hose = ParametricFunction(lambda t: np.array([0.9 * np.cos(3 * t) * (1 - 0.3 * t), 0.5 * np.sin(3 * t), 0]),
                                  t_range=[0, 2.1, 0.02], stroke_color="#2B2F36", stroke_width=14)
        items = [(tape, "TAPE", [-1.2, 0.85, 0]), (bag, "PLASTIC BAG", [1.15, 0.8, 0]),
                 (board, "CARDBOARD", [-1.1, -0.65, 0]), (hose, "HOSE", [1.1, -0.65, 0])]
        labels = VGroup()
        with self.voiceover("On the ground, engineers dump a pile of random parts on a table: "
                            "tape, a plastic bag, cardboard, a hose.") as vo:
            self.clear(0.3)
            self.add(ground)
            self.play(FadeIn(ground), run_time=0.4)
            self.wait(max(0.1, vo.duration * 0.35 - 0.7))
            self.play(FadeIn(table), FadeIn(table_edge), run_time=0.4)
            part = (vo.duration * 0.65 - 0.4) / 4
            for obj, name, pos in items:
                obj.move_to(pos)
                lab = txt(name, 22, WHITE, font=MONO).next_to(obj, DOWN, buff=0.1)
                labels.add(lab)
                self.sfx("click", gain=-6)
                self.play(FadeIn(obj, shift=DOWN * 0.6, scale=1.3), FadeIn(lab), run_time=part)

        build = txt("“BUILD IT.”", 56, AMBER)
        die = fit(txt("\u201cOR THEY DIE.\u201d", 52, RED), 4.0)
        words = VGroup(build, die).arrange(DOWN, buff=0.3).move_to([0, 0.15, 0])
        dim = backdrop(SPACE).set_opacity(0.7)
        with self.voiceover("Build it, they're told. Or they die.") as vo:
            self.add(dim)
            self.play(FadeIn(dim), FadeIn(build, scale=1.3), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.55 - 0.5))
            self.play(FadeIn(die, scale=1.5), run_time=0.3)
        self.wait(0.4)


# ======================================================================== PART 4
class Part4TheBurn(ApolloPart):
    part, title, met_start, next_title = 4, "THE BURN", 105 * 3600, "BLACKOUT"

    def story(self):
        cab = cabin(lm=True, seed=4)
        cab.lit.set_fill(BUTTON, 1)
        cold = backdrop(ICE).set_opacity(0.16)
        frost = VGroup(*[snowflake(RNG.uniform(0.08, 0.16)).move_to(
            w.get_center() + [RNG.uniform(-0.6, 0.6), RNG.uniform(-0.2, 0.25), 0]) for w in cab.windows for _ in range(6)])
        temp = thermometer(0.6).move_to([-0.95, 0.55, 0])
        reading = txt("38°F", 64, ICE).next_to(temp, RIGHT, buff=0.35)
        reading_c = txt("(3°C)", 26, GREY, "MEDIUM").next_to(reading, DOWN, buff=0.08)
        t_card = card(4.0, 2.4).move_to([0, 0.55, 0])
        with self.voiceover("The crew is freezing. Nearly forty degrees.") as vo:
            self.add(cab, cold, frost)
            self.play(FadeIn(VGroup(cab, cold, frost)), run_time=0.5)
            self.play(FadeIn(t_card), FadeIn(temp), run_time=0.4)
            self.play(temp.mercury.animate.stretch_to_fit_height(0.35, about_edge=DOWN).set_color(ICE),
                      FadeIn(reading), FadeIn(reading_c), run_time=max(0.5, vo.duration - 0.9))

        bottle = VGroup(RoundedRectangle(width=0.6, height=1.1, corner_radius=0.15, stroke_color=WHITE, stroke_width=3),
                        rect(-0.24, -0.5, 0.24, -0.3, "#59A8F5"), rect(-0.12, 0.55, 0.12, 0.7, WHITE))
        water = VGroup(bottle, txt("WATER", 20, WHITE, font=MONO).next_to(bottle, DOWN, buff=0.12),
                       txt("RATIONED", 20, AMBER, font=MONO).next_to(bottle, DOWN, buff=0.42))
        zzz = VGroup(txt("Z", 30, WHITE), txt("Z", 40, WHITE), txt("Z", 52, WHITE)).arrange(RIGHT, buff=0.05, aligned_edge=DOWN)
        zzz[0].shift(DOWN * 0.15)
        zzz[2].shift(UP * 0.15)
        sleep = VGroup(zzz, txt("SLEEP", 20, WHITE, font=MONO).next_to(zzz, DOWN, buff=0.2))
        pair = VGroup(water, sleep).arrange(RIGHT, buff=0.9).move_to([0, 0.55, 0])
        p_card = card(4.1, 2.4).move_to(pair)
        with self.voiceover("Water is rationed, sleep is almost impossible.") as vo:
            self.play(FadeOut(VGroup(t_card, temp, reading, reading_c)), FadeIn(p_card), FadeIn(water), run_time=0.5)
            self.wait(max(0.1, vo.duration * 0.4 - 0.5))
            self.play(FadeIn(sleep), run_time=0.4)
            self.play(Create(red_x(zzz)), run_time=0.4)

        stars = starfield(seed=21)
        home = earth(0.7).move_to([-1.2, -0.85, 0])
        craft = spacecraft().scale(0.38).rotate(PI * 0.82).move_to([1.2, 1.9, 0])
        miss = ParametricFunction(lambda t: np.array([1.2 - 2.6 * t, 1.9 - 1.6 * t, 0]), t_range=[0, 1, 0.02],
                                  stroke_color=RED, stroke_width=3)
        miss_label = txt("MISSES EARTH", 22, RED, font=MONO).move_to([0.75, -0.25, 0])
        dsky = VGroup(RoundedRectangle(width=1.2, height=1.0, corner_radius=0.08, fill_color="#2A2F37",
                                       fill_opacity=1, stroke_color=GREY, stroke_width=2),
                      rect(-0.45, 0.08, 0.45, 0.38, "#0E1410"),
                      VGroup(*[rect(x - 0.08, y - 0.05, x + 0.08, y + 0.05, BUTTON)
                               for x in (-0.3, 0, 0.3) for y in (-0.15, -0.33)]))
        dsky_off = txt("OFF", 26, RED, font=MONO).move_to(dsky[1])
        nav = VGroup(dsky, dsky_off, txt("NAV COMPUTER", 18, WHITE, font=MONO).next_to(dsky, DOWN, buff=0.1)
                     ).move_to([-1.3, 1.65, 0])
        with self.voiceover("They need one more engine burn to aim for Earth, but the navigation "
                            "computer is off.") as vo:
            self.clear(0.3)
            self.add(stars)
            self.play(FadeIn(stars), FadeIn(home), FadeIn(craft), run_time=0.6)
            self.play(Create(miss), FadeIn(miss_label), run_time=vo.duration * 0.45)
            self.play(FadeIn(nav, shift=UP * 0.2), run_time=0.5)
            self.play(Indicate(dsky_off, color=RED, scale_factor=1.3), run_time=max(0.3, vo.duration * 0.55 - 1.1))

        wall = Difference(rect(-2.5, -4.2, 2.5, 4.2, "#1B2027"), Circle(radius=1.35).move_to([0, 0.55, 0]))
        wall.set_fill("#1B2027", 1).set_stroke(width=0)
        rim = Circle(radius=1.35, stroke_color=GREY, stroke_width=10).move_to([0, 0.55, 0])
        cross = VGroup(Line([-1.3, 0.55, 0], [1.3, 0.55, 0], stroke_color=AMBER, stroke_width=3),
                       Line([0, -0.75, 0], [0, 1.85, 0], stroke_color=AMBER, stroke_width=2, stroke_opacity=0.6))
        view_stars = starfield(40, seed=30)
        big_earth = earth(2.6).move_to([0.9, -2.9, 0])
        hand = txt("BY HAND", 30, AMBER).move_to([0, -1.25, 0])
        with self.voiceover("So Lovell does it by hand. He lines the ship up using the edge of the "
                            "Earth in the window.") as vo:
            self.clear(0.3)
            self.add(view_stars, big_earth, wall, rim, cross)
            self.play(FadeIn(VGroup(view_stars, big_earth, wall, rim, cross)), FadeIn(hand), run_time=0.5)
            # nudge the Earth until its edge sits on the crosshair line
            # ocean radius 2.6: centre y = -2.05 puts the Earth's edge right on the line
            self.play(big_earth.animate.move_to([0.25, -2.45, 0]), run_time=vo.duration * 0.35)
            self.play(big_earth.animate.move_to([0.5, -2.15, 0]), run_time=vo.duration * 0.25)
            self.play(big_earth.animate.move_to([0.4, -2.05, 0]), run_time=vo.duration * 0.2)
            self.play(cross.animate.set_color(GREEN), run_time=0.3)

        shot = VGroup(txt("ONE SHOT.", 52, WHITE), fit(txt("NO SECOND CHANCE.", 32, RED), 4.0)).arrange(DOWN, buff=0.15)
        shot_bg = backdrop(SPACE).set_opacity(0.75)
        with self.voiceover("One shot. No second chance.") as vo:
            self.add(shot_bg)
            self.play(FadeIn(shot_bg), FadeIn(shot[0], scale=1.4), run_time=0.4)
            self.wait(max(0.1, vo.duration * 0.4 - 0.4))
            self.play(FadeIn(shot[1], shift=UP * 0.2), run_time=0.4)

        craft2 = spacecraft().scale(0.9).move_to([0.25, 0.75, 0])
        flame = VGroup(Polygon([-1.5 * 0.9, 0.2, 0], [-1.5 * 0.9, -0.2, 0], [-2.5, 0, 0], fill_color="#FF8A3D",
                               fill_opacity=0.9, stroke_width=0),
                       Polygon([-1.5 * 0.9, 0.12, 0], [-1.5 * 0.9, -0.12, 0], [-2.1, 0, 0], fill_color="#FFE27A",
                               fill_opacity=1, stroke_width=0)).shift(RIGHT * 0.25 + UP * 0.75 - [0, 0, 0])
        flame.shift(RIGHT * (craft2.parts["bell"].get_left()[0] - flame.get_right()[0]))

        def flicker(m, dt):
            m.stretch_to_fit_width(RNG.uniform(0.9, 1.25), about_edge=RIGHT)
        with self.voiceover("The engine fires.") as vo:
            self.clear(0.25)
            stars2 = starfield(seed=40)
            self.add(stars2, craft2)
            self.play(FadeIn(stars2), FadeIn(craft2), run_time=0.3)
            self.sfx("engine", gain=-4)
            self.add(flame)
            flame.add_updater(flicker)
            self.play(GrowFromCenter(flame), run_time=0.3)
            self.shake(VGroup(craft2), run_time=max(0.5, vo.duration - 0.6), amp=0.03)

        stars3 = starfield(seed=21)
        home2 = earth(0.7).move_to([-1.2, -0.85, 0])
        craft3 = spacecraft().scale(0.38).rotate(PI * 0.82).move_to([1.2, 1.9, 0])
        hit = ParametricFunction(lambda t: np.array([1.2 - 2.3 * t, 1.9 - 2.65 * t ** 1.3, 0]), t_range=[0, 0.97, 0.02],
                                 stroke_color=GREEN, stroke_width=4)
        course = fit(txt("ON COURSE", 34, GREEN), 2.2).move_to([1.0, -0.05, 0])
        with self.voiceover("And for the first time in days, they're heading home.") as vo:
            self.clear(0.3)
            self.add(stars3)
            self.play(FadeIn(stars3), FadeIn(home2), FadeIn(craft3), run_time=0.4)
            self.play(Create(hit), run_time=vo.duration * 0.6)
            self.play(FadeIn(course, scale=1.3), run_time=0.4)
        self.wait(0.6)


# ======================================================================== PART 5
class Part5Blackout(ApolloPart):
    part, title, met_start, next_title = 5, "BLACKOUT", 142 * 3600 + 40 * 60, None

    def story(self):
        sky = backdrop("#1A0F12")
        streaks = VGroup(*[Line([x, 3.5, 0], [x - 0.3, 2.5, 0], stroke_color="#FFB070", stroke_width=2,
                                stroke_opacity=0.5) for x in np.linspace(-2, 2, 9)])

        def fall(m, dt):
            for s in m:
                s.shift([-0.6 * dt, -7 * dt, 0])
                if s.get_top()[1] < -4.2:
                    s.shift([0.6 * 1.2, 8.4, 0])
        streaks.add_updater(fall)
        cm = capsule().scale(1.4).rotate(0.35).move_to([0, 0.75, 0])
        shield = cm[2].get_center()
        wake = Polygon(shield + [-0.85, 0.05, 0], shield + [0.85, -0.2, 0], shield + [0.9, 2.6, 0],
                       shield + [-0.2, 2.9, 0], fill_color="#FF7A2F", fill_opacity=0.18, stroke_width=0)
        plasma = VGroup(wake, glow(shield + [0.05, -0.1, 0], "#FF6A1F", (0.55, 0.9, 1.35, 1.9),
                                   (0.55, 0.3, 0.16, 0.08)),
                        glow(shield + [0.05, -0.12, 0], "#FFE27A", (0.3, 0.5), (0.7, 0.35)))
        def heat(m, dt):
            m[0].set_fill(opacity=RNG.uniform(0.1, 0.28))
            m[1].scale(RNG.uniform(0.97, 1.03))
        signal = ValueTracker(0.0)
        phase = [0.0]

        def wave():
            a = signal.get_value()
            return ParametricFunction(lambda t: np.array([-1.6 + 3.2 * t, -1.2 + a * 0.25 * np.sin(18 * t + phase[0])
                                                          * np.sin(PI * t) * (1 + 0.4 * np.sin(53 * t)), 0]),
                                      t_range=[0, 1, 0.01], stroke_color=GREEN if a > 0.1 else RED, stroke_width=4)
        radio = wave()

        def upd_wave(m, dt):
            phase[0] += dt * 9
            m.become(wave())
        radio.add_updater(upd_wave)
        lost = txt("SIGNAL LOST", 24, RED, font=MONO).move_to([0, -0.8, 0])
        with self.voiceover("Re-entry. The ship hits the atmosphere and radio goes silent, as always.") as vo:
            self.add(sky, streaks)
            self.play(FadeIn(sky), FadeIn(cm), run_time=0.5)
            self.sfx("whoosh", gain=-6)
            self.add(plasma)
            self.bring_to_front(cm)
            plasma.add_updater(heat)
            self.play(FadeIn(plasma), run_time=0.6)
            self.add(radio)
            self.wait(max(0.1, vo.duration * 0.55 - 1.1))
            self.play(FadeIn(lost), run_time=0.3)

        secs = ValueTracker(0)
        clock = live_text(lambda: "{}:{:02d}".format(int(secs.get_value()) // 60, int(secs.get_value()) % 60),
                          size=90, color=WHITE)
        clock_label = txt("RADIO BLACKOUT", 24, GREY, font=MONO)
        normal = txt("NORMAL: 3:00", 22, GREEN, font=MONO)
        panel = VGroup(clock_label, clock, normal).arrange(DOWN, buff=0.15)
        b_card = VGroup(card(3.6, 2.4), panel).move_to([0, 0.55, 0])
        panel.move_to(b_card[0])
        with self.voiceover("Three minutes of blackout is normal.") as vo:
            plasma.clear_updaters()
            streaks.clear_updaters()
            radio.clear_updaters()
            self.play(FadeOut(VGroup(cm, plasma, lost, radio, streaks)), FadeIn(b_card), run_time=0.4)
            self.play(secs.animate.set_value(170), run_time=max(0.5, vo.duration - 0.4), rate_func=linear)

        ground = mission_control(seed=6)
        speaker = VGroup(RoundedRectangle(width=0.9, height=1.1, corner_radius=0.12, fill_color="#2A313C",
                                          fill_opacity=1, stroke_color=GREY, stroke_width=3),
                         Circle(radius=0.3, fill_color="#14181E", fill_opacity=1, stroke_color=GREY, stroke_width=3)
                         ).move_to([0, 1.75, 0])
        with self.voiceover("Three minutes pass. Nothing. Four. Five.") as vo:
            self.play(secs.animate.set_value(180), run_time=vo.duration * 0.25, rate_func=linear)
            clock.state["color"] = AMBER
            self.play(secs.animate.set_value(240), run_time=vo.duration * 0.35, rate_func=linear)
            clock.state["color"] = RED
            self.play(secs.animate.set_value(300), run_time=vo.duration * 0.35, rate_func=linear)

        with self.voiceover("Mission Control stares at the speaker, waiting. Has the heat shield failed?") as vo:
            self.clear(0.3, keep=())
            self.add(ground, speaker)
            self.play(FadeIn(ground), FadeIn(speaker), run_time=0.4)
            small = VGroup(card(1.7, 0.7), live_text(lambda: "{}:{:02d}".format(int(secs.get_value()) // 60,
                                                                                 int(secs.get_value()) % 60),
                                                     size=40, color=RED)).move_to([0, 0.55, 0])
            small[1].move_to(small[0])
            self.add(small)
            self.sfx("static", gain=-22)
            self.play(secs.animate.set_value(300 + int(vo.duration)), Indicate(speaker, color="#9AA1AC", scale_factor=1.06),
                      run_time=vo.duration * 0.55, rate_func=linear)
            q = txt("HEAT SHIELD FAILED?", 30, RED)
            fit(q).move_to([0, -0.05 - 1.25, 0])
            self.play(FadeIn(q), run_time=0.3)
            self.wait(max(0.1, vo.duration * 0.45 - 0.6))

        radio2 = wave()
        radio2.move_to([0, 0.55, 0])
        radio2.add_updater(lambda m, dt: (phase.__setitem__(0, phase[0] + dt * 9),
                                          m.become(wave().move_to([0, 0.55, 0]))))
        quote = fit(txt("“OKAY, JOE.”", 52, GREEN), 4.0).move_to([0, -0.4, 0])
        with self.voiceover("Then, finally, a voice crackles through:") as vo:
            self.clear(0.3, keep=(ground,))
            dim = backdrop(SPACE).set_opacity(0.6)
            self.add(dim, radio2)
            self.play(FadeIn(dim), run_time=0.3)
            self.sfx("static", gain=-14)
        with self.voiceover("Okay, Joe.", voice=RADIO_VOICE, radio=True) as vo:
            self.play(signal.animate.set_value(1.0), FadeIn(quote, scale=1.3), run_time=min(0.6, vo.duration))

        sky2 = VGroup(rect(-2.5, -4.2, 2.5, 4.2, "#4F8FD8"), rect(-2.5, -4.2, 2.5, 0.0, "#7FB3EA", opacity=0.5))
        ocean = VGroup(rect(-2.5, -4.2, 2.5, -1.25, "#14508F"),
                       *[Arc(radius=0.18, start_angle=0, angle=PI, stroke_color=WHITE, stroke_width=3,
                             stroke_opacity=0.6).move_to([x, y, 0])
                         for x, y in ((-1.6, -1.45), (-0.4, -1.65), (0.9, -1.5), (1.7, -1.8), (-1.0, -1.9))])
        cm2 = capsule().scale(0.75).move_to([0, -0.05, 0])

        def chute(dx):
            stripes = VGroup(*[AnnularSector(inner_radius=0, outer_radius=0.55, angle=PI / 6, start_angle=i * PI / 6,
                                             fill_color=RED if i % 2 == 0 else WHITE, fill_opacity=1, stroke_width=0)
                               for i in range(6)])
            stripes.move_to([dx, 1.75 - abs(dx) * 0.2, 0], aligned_edge=DOWN)
            lines = VGroup(*[Line(stripes.get_corner(DOWN + side), cm2[1].get_top(), stroke_color=WHITE,
                                  stroke_width=1.2, stroke_opacity=0.8) for side in (LEFT, RIGHT)])
            return VGroup(lines, stripes)
        chutes = VGroup(chute(-1.1), chute(0), chute(1.1))
        with self.voiceover("Parachutes open. The ocean waits below.") as vo:
            radio2.clear_updaters()
            self.clear(0.3)
            self.add(sky2, ocean, cm2)
            self.play(FadeIn(VGroup(sky2, ocean, cm2)), run_time=0.4)
            self.sfx("whoosh", gain=-8)
            self.play(LaggedStart(*[GrowFromCenter(c) for c in chutes], lag_ratio=0.25), run_time=0.9)
            self.play(VGroup(cm2, chutes).animate.shift(DOWN * 0.35), run_time=max(0.4, vo.duration - 1.3),
                      rate_func=linear)

        home = VGroup(txt("THREE MEN.", 40, WHITE), fit(txt("HOME ALIVE.", 56, GREEN), 4.0)).arrange(DOWN, buff=0.15)
        home.move_to([0, 2.15, 0])
        with self.voiceover("Three men. Home alive.") as vo:
            self.met_running = False
            self.set_timer_color(GREEN)
            self.play(FadeIn(home[0], shift=UP * 0.2), VGroup(cm2, chutes).animate.shift(DOWN * 0.3),
                      run_time=vo.duration * 0.45)
            self.play(FadeIn(home[1], scale=1.2), run_time=0.5)
        end = VGroup(txt("APOLLO 13", 40, WHITE), txt("APRIL 1970", 24, GREY, "MEDIUM"),
                     txt("“A successful failure.”", 26, AMBER, "MEDIUM")).arrange(DOWN, buff=0.15)
        end_bg = backdrop(SPACE).set_z_index(25)
        end.set_z_index(26)
        self.wait(1.0)
        self.play(FadeIn(end_bg), run_time=0.6)
        self.play(FadeIn(end, shift=UP * 0.2), run_time=0.6)
        self.wait(2.0)
