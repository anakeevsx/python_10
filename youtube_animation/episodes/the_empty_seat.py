"""The Empty Seat - a 45-second story Short (vertical 9:16).

Render:
  python render.py episodes/the_empty_seat.py TheEmptySeat --shorts --burn-subs --preview
  python render.py episodes/the_empty_seat.py TheEmptySeat --shorts --burn-subs
"""
from __future__ import annotations

import numpy as np
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, PI, Arc, Circle, Dot, Ellipse, FadeIn,
                   FadeOut, Line, ParametricFunction, Polygon, Rectangle, Rotate,
                   RoundedRectangle, Text, VGroup, Wiggle, Write, config, linear,
                   there_and_back)

from yt import VoiceoverScene

# ---------------------------------------------------------------- palette
NIGHT = "#1E1519"      # warm dark wall
WOOD = "#5A3A22"
WOOD_DARK = "#3B2516"
TABLE = "#7A4E2D"
BOOTH = "#7A2E2E"
BOOTH_DARK = "#561F20"
WINDOW = "#0C1A2E"
LAMP = "#FFB86B"
CREAM = "#F3E9DC"
SKIN = "#E8C4A0"
SKIN_2 = "#F1C9A5"
SKIN_SHADE = "#C99C78"
CARDIGAN = "#5B5F66"
WHITE_HAIR = "#ECECEC"
TEAL = "#2E6F73"
INK = "#3A2A22"
# flashback: soft sepia tones
SEPIA_BG = "#3B2E28"
SEPIA_1 = "#E8D5B5"
SEPIA_2 = "#C9A27E"
SEPIA_3 = "#8A6A50"

W, H = 4.5, 8.0        # vertical frame in Manim units (1080x1920)
TABLE_Y = -0.6
RNG = np.random.default_rng(47)


def rect(x0, y0, x1, y1, color, opacity=1.0, **kw):
    r = Rectangle(width=x1 - x0, height=y1 - y0, fill_color=color, fill_opacity=opacity,
                  stroke_width=0, **kw)
    return r.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])


def glow(center, color=LAMP, radii=(0.5, 1.0, 1.6, 2.4), opacities=(0.12, 0.07, 0.05, 0.035)):
    return VGroup(*[Circle(radius=r, fill_color=color, fill_opacity=o, stroke_width=0)
                    .move_to(center) for r, o in zip(radii, opacities)])


# ---------------------------------------------------------------- weather
def falling(n, box, speed, drift, make, rng=RNG):
    """Particles (rain/snow) that fall inside box=(x0,y0,x1,y1) forever."""
    x0, y0, x1, y1 = box
    parts = VGroup(*[make().move_to([rng.uniform(x0, x1), rng.uniform(y0, y1), 0])
                     for _ in range(n)])

    def update(group, dt):
        for p in group:
            p.shift([drift * dt, -speed * dt, 0])
            x, y, _ = p.get_center()
            if y < y0:
                p.move_to([rng.uniform(x0, x1), y1, 0])
            elif x < x0:
                p.move_to([x1, y, 0])
            elif x > x1:
                p.move_to([x0, y, 0])

    parts.add_updater(update)
    return parts


def rain(box):
    return falling(55, box, speed=3.6, drift=-0.35, make=lambda: Line(
        ORIGIN, [-0.035, -0.2, 0], stroke_width=1.6, stroke_color="#9CC0E6",
        stroke_opacity=0.55))


def snow(box, n=60):
    return falling(n, box, speed=0.45, drift=0.08, make=lambda: Dot(
        radius=RNG.uniform(0.015, 0.04), color=WHITE_HAIR, fill_opacity=0.8))


def steam(anchor, opacity=0.4, height=0.75):
    """Two wavy wisps rising from anchor() (a function returning a point)."""
    clock = [0.0]

    def wisps():
        x0, y0, _ = anchor()
        out = VGroup()
        for i, dx in enumerate((-0.05, 0.05)):
            phase = clock[0] * 2.2 + i * 1.9
            c = ParametricFunction(
                lambda u, dx=dx, phase=phase: np.array(
                    [x0 + dx + 0.07 * u * np.sin(7 * u - phase), y0 + 0.04 + u * height, 0]),
                t_range=[0, 1, 0.05], stroke_width=3, stroke_color=CREAM)
            c.set_stroke(opacity=[opacity, 0])
            out.add(c)
        return out

    group = wisps()

    def update(m, dt):
        clock[0] += dt
        m.become(wisps())

    group.add_updater(update)
    return group


# ---------------------------------------------------------------- props
def mug(x, color=CREAM, y=TABLE_Y + 0.05):
    body = RoundedRectangle(width=0.26, height=0.24, corner_radius=0.05, fill_color=color,
                            fill_opacity=1, stroke_width=0).move_to([x, y + 0.13, 0])
    handle = Arc(radius=0.07, start_angle=-PI / 2, angle=PI, stroke_color=color,
                 stroke_width=5).move_to([x + 0.15, y + 0.13, 0])
    saucer = Ellipse(width=0.42, height=0.06, fill_color=color, fill_opacity=1,
                     stroke_width=0).move_to([x, y + 0.01, 0])
    return VGroup(saucer, handle, body)


def wall_clock(center, hour=11, minute=47, radius=0.38):
    face = Circle(radius=radius, fill_color=CREAM, fill_opacity=1, stroke_color=WOOD,
                  stroke_width=6).move_to(center)
    ticks = VGroup(*[Line(ORIGIN, [0, 0.06, 0], stroke_color=INK, stroke_width=2)
                     .move_to(center + 0.8 * radius * np.array([np.cos(a), np.sin(a), 0]))
                     .rotate(a - PI / 2) for a in np.arange(12) * PI / 6])
    h_ang = PI / 2 - (hour % 12 + minute / 60) * PI / 6
    m_ang = PI / 2 - minute * PI / 30
    hour_hand = Line(center, center + 0.5 * radius * np.array([np.cos(h_ang), np.sin(h_ang), 0]),
                     stroke_color=INK, stroke_width=4)
    min_hand = Line(center, center + 0.75 * radius * np.array([np.cos(m_ang), np.sin(m_ang), 0]),
                    stroke_color=INK, stroke_width=3)
    return VGroup(face, ticks, hour_hand, min_hand, Dot(center, radius=0.03, color=INK))


# ---------------------------------------------------------------- people
def seated_person(side, body, skin, hair, style, apron=False, mustache=False, glasses=False):
    """side=-1: sits on the left booth facing right; side=+1: right booth facing left."""
    s = side
    legs = VGroup(rect(min(s * 1.6, s * 0.95), -1.55, max(s * 1.6, s * 0.95), -1.35, "#2B2B33"),
                  rect(min(s * 1.05, s * 0.88), -2.5, max(s * 1.05, s * 0.88), -1.4, "#2B2B33"))
    torso = RoundedRectangle(width=0.75, height=1.25, corner_radius=0.25, fill_color=body,
                             fill_opacity=1, stroke_width=0).move_to([s * 1.65, -0.75, 0])
    parts = VGroup(legs, torso)
    if apron:
        parts.add(RoundedRectangle(width=0.4, height=0.7, corner_radius=0.08, fill_color=CREAM,
                                   fill_opacity=1, stroke_width=0).move_to([s * 1.45, -1.0, 0]))
    head_c = np.array([s * 1.5, 0.15, 0])
    if style == "bald":
        parts.add(Circle(radius=0.34, fill_color=hair, fill_opacity=1, stroke_width=0)
                  .move_to(head_c + [s * 0.06, -0.02, 0]))
    elif style == "short":
        parts.add(Circle(radius=0.35, fill_color=hair, fill_opacity=1, stroke_width=0)
                  .move_to(head_c + [s * 0.05, 0.05, 0]))
    elif style == "bun":
        parts.add(Circle(radius=0.36, fill_color=hair, fill_opacity=1, stroke_width=0)
                  .move_to(head_c + [s * 0.06, 0.03, 0]),
                  Circle(radius=0.16, fill_color=hair, fill_opacity=1, stroke_width=0)
                  .move_to(head_c + [s * 0.3, 0.25, 0]))
    head = Circle(radius=0.32, fill_color=skin, fill_opacity=1, stroke_width=0).move_to(head_c)
    face_dir = -s
    eye = Dot(head_c + [face_dir * 0.17, 0.05, 0], radius=0.03, color=INK)
    nose = Circle(radius=0.06, fill_color=skin, fill_opacity=1, stroke_width=0).move_to(
        head_c + [face_dir * 0.31, -0.02, 0])
    ear = Ellipse(width=0.1, height=0.15, fill_color=SKIN_SHADE, fill_opacity=1,
                  stroke_width=0).move_to(head_c + [s * 0.08, 0, 0])
    parts.add(head, nose, ear, eye)
    if mustache:
        parts.add(Ellipse(width=0.2, height=0.07, fill_color=WHITE_HAIR, fill_opacity=1,
                          stroke_width=0).move_to(head_c + [face_dir * 0.24, -0.12, 0]))
        parts.add(Line(head_c + [face_dir * 0.1, 0.14, 0], head_c + [face_dir * 0.23, 0.12, 0],
                       stroke_color=WHITE_HAIR, stroke_width=4))
    if glasses:
        parts.add(Circle(radius=0.08, stroke_color="#C8C8C8", stroke_width=2)
                  .move_to(eye.get_center()))
    arm = Line([s * 1.55, -0.35, 0], [s * 0.8, -0.5, 0], stroke_color=body, stroke_width=22)
    hand = Dot([s * 0.8, -0.5, 0], radius=0.075, color=skin)
    parts.add(arm, hand)
    parts.hand = VGroup(arm, hand)
    return parts


def silhouette():
    """The wife, barely there: a soft white shape on the right booth, no outlines."""
    shape = VGroup(
        RoundedRectangle(width=0.75, height=1.25, corner_radius=0.3).move_to([1.65, -0.75, 0]),
        Circle(radius=0.36).move_to([1.56, 0.18, 0]),
        Circle(radius=0.16).move_to([1.8, 0.4, 0]))
    soft = VGroup(*[shape.copy().scale(k).set_fill("#FFFFFF", opacity=o).set_stroke(width=0)
                    for k, o in ((1.12, 0.03), (1.05, 0.04), (1.0, 0.06))])
    return soft


def waitress():
    """Mia, standing, facing left. Built at x~1.75, move as a whole."""
    x = 1.75
    legs = VGroup(rect(x - 0.15, -2.6, x - 0.05, -1.65, SKIN_2), rect(x + 0.05, -2.6, x + 0.15, -1.65, SKIN_2),
                  rect(x - 0.2, -2.65, x - 0.0, -2.55, INK), rect(x, -2.65, x + 0.2, -2.55, INK))
    skirt = Polygon([x - 0.42, -1.7, 0], [x + 0.42, -1.7, 0], [x + 0.24, -0.5, 0], [x - 0.24, -0.5, 0],
                    fill_color=TEAL, fill_opacity=1, stroke_width=0)
    torso = RoundedRectangle(width=0.52, height=0.85, corner_radius=0.18, fill_color=TEAL,
                             fill_opacity=1, stroke_width=0).move_to([x, 0.0, 0])
    apron = Polygon([x - 0.3, -1.45, 0], [x + 0.05, -1.45, 0], [x - 0.05, -0.45, 0], [x - 0.24, -0.45, 0],
                    fill_color=CREAM, fill_opacity=1, stroke_width=0)
    head_c = np.array([x - 0.03, 0.72, 0])
    hair = VGroup(Circle(radius=0.31, fill_color="#4A2C1E", fill_opacity=1, stroke_width=0)
                  .move_to(head_c + [0.06, 0.04, 0]),
                  Circle(radius=0.14, fill_color="#4A2C1E", fill_opacity=1, stroke_width=0)
                  .move_to(head_c + [0.26, 0.24, 0]))
    head = Circle(radius=0.27, fill_color=SKIN_2, fill_opacity=1, stroke_width=0).move_to(head_c)
    eye = Dot(head_c + [-0.15, 0.04, 0], radius=0.028, color=INK)
    nose = Circle(radius=0.05, fill_color=SKIN_2, fill_opacity=1, stroke_width=0).move_to(
        head_c + [-0.27, -0.02, 0])
    arm = Line([x - 0.05, 0.25, 0], [x - 0.2, -0.55, 0], stroke_color=TEAL, stroke_width=18)
    hand = Dot([x - 0.2, -0.58, 0], radius=0.065, color=SKIN_2)
    return VGroup(legs, skirt, torso, apron, hair, head, nose, eye, arm, hand)


# ---------------------------------------------------------------- the cafe set
def cafe_set(with_clock=True):
    """Static background of the diner. Returns (group, parts dict)."""
    bg = rect(-W / 2, -H / 2, W / 2, H / 2, NIGHT)
    wainscot = rect(-W / 2, -2.6, W / 2, -0.9, WOOD_DARK)
    floor = rect(-W / 2, -H / 2, W / 2, -2.6, "#140E0D")
    floor_line = Line([-W / 2, -2.6, 0], [W / 2, -2.6, 0], stroke_color=WOOD, stroke_width=3)
    win_box = (-2.0, 0.85, 1.0, 3.5)
    window = rect(*win_box[:2], *win_box[2:], WINDOW)
    bokeh = VGroup(*[Circle(radius=RNG.uniform(0.05, 0.16),
                            fill_color=RNG.choice([LAMP, "#6FA8DC", "#E06666"]),
                            fill_opacity=0.22, stroke_width=0)
                     .move_to([RNG.uniform(-1.85, 0.85), RNG.uniform(0.95, 1.9), 0])
                     for _ in range(14)])
    frame = VGroup(Rectangle(width=3.0, height=2.65, stroke_color=WOOD, stroke_width=9)
                   .move_to([-0.5, 2.175, 0]),
                   Line([-0.5, 0.85, 0], [-0.5, 3.5, 0], stroke_color=WOOD, stroke_width=6),
                   Line([-2.0, 2.175, 0], [1.0, 2.175, 0], stroke_color=WOOD, stroke_width=6))
    sign = Text("DINER", font="Inter", weight="BOLD", font_size=22, color="#FF6F61")
    sign.move_to([0.25, 1.35, 0]).set_opacity(0.55)

    def booth(side):
        s = side
        back = RoundedRectangle(width=0.55, height=2.1, corner_radius=0.12, fill_color=BOOTH,
                                fill_opacity=1, stroke_width=0).move_to([s * 2.05, -0.55, 0])
        cushion = rect(min(s * 2.3, s * 1.2), -1.6, max(s * 2.3, s * 1.2), -1.35, BOOTH)
        base = rect(min(s * 2.3, s * 1.3), -2.6, max(s * 2.3, s * 1.3), -1.6, BOOTH_DARK)
        return VGroup(back, base, cushion)

    table = VGroup(rect(-0.08, -2.55, 0.08, TABLE_Y, WOOD_DARK),
                   Ellipse(width=0.8, height=0.12, fill_color=WOOD_DARK, fill_opacity=1,
                           stroke_width=0).move_to([0, -2.57, 0]),
                   rect(-1.1, TABLE_Y - 0.06, 1.1, TABLE_Y + 0.06, TABLE))
    lamp = VGroup(Line([0, 4, 0], [0, 2.05, 0], stroke_color="#222222", stroke_width=3),
                  Polygon([-0.1, 2.05, 0], [0.1, 2.05, 0], [0.32, 1.8, 0], [-0.32, 1.8, 0],
                          fill_color="#C9842B", fill_opacity=1, stroke_width=0))
    light_cone = Polygon([-0.3, 1.8, 0], [0.3, 1.8, 0], [1.3, TABLE_Y, 0], [-1.3, TABLE_Y, 0],
                         fill_color=LAMP, fill_opacity=0.06, stroke_width=0)
    parts = dict(window_box=win_box, booth_left=booth(-1), booth_right=booth(1), table=table)
    group = VGroup(bg, wainscot, floor, floor_line, window, bokeh, sign, frame,
                   glow([0, 1.75, 0]), light_cone, parts["booth_left"], parts["booth_right"])
    if with_clock:
        parts["clock"] = wall_clock(np.array([1.6, 3.1, 0]))
        group.add(parts["clock"])
    group.add(lamp)
    return group, parts


def vignette(strength=0.55):
    return VGroup(*[Rectangle(width=W + 2 * k, height=H + 2 * k, stroke_color=BLACK_,
                              stroke_width=60, stroke_opacity=strength / (i + 1))
                    for i, k in enumerate((0.0, 0.25, 0.5))])


BLACK_ = "#000000"


# ---------------------------------------------------------------- the video
class TheEmptySeat(VoiceoverScene):
    subtitle_chars = 24

    def construct(self):
        if config.frame_width > config.frame_height:
            raise SystemExit("Render with --shorts: this story is vertical (9:16).")
        self.cafe_scenes()
        self.closeup_and_flashback()
        self.note_scene()
        self.final_scene()
        self.add_ambience("rain", gain=-24)

    # 1-3 ------------------------------------------------------------------
    def cafe_scenes(self):
        set_, parts = cafe_set()
        drops = rain(parts["window_box"])
        man = seated_person(-1, CARDIGAN, SKIN, WHITE_HAIR, "bald", mustache=True, glasses=True)
        cup1, cup2 = mug(-0.62), mug(-0.25)
        steam1 = steam(lambda: cup1[2].get_top())
        steam2 = steam(lambda: cup2[2].get_top())
        mia = waitress().shift(RIGHT * 1.2)
        self.man, self.cup1, self.cup2, self.mia = man, cup1, cup2, mia

        with self.voiceover("Every night at 11:47, an old man orders two coffees. "
                            "And drinks only one.") as vo:
            self.add(set_, drops, man, parts["table"])
            self.play(FadeIn(VGroup(set_, man, parts["table"]), run_time=1.0))
            clock = parts["clock"]
            self.play(clock.animate.scale(1.6).move_to([1.35, 2.9, 0]), run_time=0.6)
            self.play(clock.animate.scale(1 / 1.6).move_to([1.6, 3.1, 0]), run_time=0.5)
            self.play(FadeIn(cup1, shift=DOWN * 0.2), FadeIn(cup2, shift=DOWN * 0.2), run_time=0.5)
            self.add(steam1, steam2)
            self.wait(max(0.1, vo.duration * 0.55 - 2.6))
            # he lifts one cup, sips, puts it back
            sip = VGroup(cup1, man.hand)
            self.play(sip.animate.shift(UP * 0.35 + LEFT * 0.2), run_time=0.6)
            self.play(sip.animate.shift(DOWN * 0.35 + RIGHT * 0.2), run_time=0.6)

        with self.voiceover("The waitress, Mia, had watched him for months. He always sat in "
                            "the same booth. He always set the second cup in front of the "
                            "empty seat across from him.") as vo:
            self.play(mia.animate.shift(LEFT * 0.75), run_time=0.8)
            hands = clock[2:4]
            self.play(Rotate(clock[3], -12 * 2 * PI, about_point=clock[0].get_center()),
                      Rotate(clock[2], -2 * PI, about_point=clock[0].get_center()),
                      run_time=vo.duration * 0.4, rate_func=linear)
            self.play(cup2.animate.move_to([0.62, cup2.get_y(), 0]), run_time=1.4)

        with self.voiceover("One night, she finally asked: Sir... who is the other coffee "
                            "for?") as vo:
            self.play(mia.animate.shift(LEFT * 0.75), run_time=1.0)
            self.play(mia[4:8].animate.shift(DOWN * 0.04), rate_func=there_and_back,
                      run_time=0.6)

        for m in (drops, steam1, steam2):
            m.clear_updaters()
        self.play(FadeOut(VGroup(set_, man, parts["table"], cup1, cup2, mia, drops, steam1,
                                 steam2)), run_time=0.6)

    # 4 --------------------------------------------------------------------
    def closeup_and_flashback(self):
        bg = rect(-W / 2, -H / 2, W / 2, H / 2, "#2A1D1A")
        warm = glow([-1.2, 2.2, 0], radii=(1.0, 2.0, 3.2), opacities=(0.10, 0.06, 0.04))
        c = np.array([0, 0.4, 0])
        shoulders = VGroup(Ellipse(width=4.4, height=2.6, fill_color=CARDIGAN, fill_opacity=1,
                                   stroke_width=0).move_to([0, -2.7, 0]),
                           Polygon([-0.45, -1.45, 0], [0.45, -1.45, 0], [0, -2.3, 0],
                                   fill_color=CREAM, fill_opacity=1, stroke_width=0))
        neck = rect(-0.4, -1.6, 0.4, -0.2, SKIN_SHADE)
        side_hair = VGroup(*[Ellipse(width=0.55, height=1.1, fill_color=WHITE_HAIR,
                                     fill_opacity=1, stroke_width=0).move_to(c + [sx * 1.05, 0.25, 0])
                             for sx in (-1, 1)])
        ears = VGroup(*[Ellipse(width=0.35, height=0.55, fill_color=SKIN_SHADE, fill_opacity=1,
                                stroke_width=0).move_to(c + [sx * 1.15, -0.05, 0]) for sx in (-1, 1)])
        head = Ellipse(width=2.3, height=2.6, fill_color=SKIN, fill_opacity=1,
                       stroke_width=0).move_to(c)
        wrinkles = VGroup(*[Arc(radius=0.6, start_angle=PI / 2 - 0.5, angle=1.0,
                                stroke_color=SKIN_SHADE, stroke_width=3).move_to(c + [0, 0.85 + d, 0])
                            for d in (0, 0.15)])
        brows = VGroup(Line(c + [-0.7, 0.45, 0], c + [-0.25, 0.55, 0], stroke_color=WHITE_HAIR,
                            stroke_width=9),
                       Line(c + [0.25, 0.55, 0], c + [0.7, 0.45, 0], stroke_color=WHITE_HAIR,
                            stroke_width=9))
        eyes = VGroup(*[Arc(radius=0.13, start_angle=PI, angle=PI, stroke_color=INK,
                            stroke_width=5).move_to(c + [sx * 0.45, 0.22, 0]) for sx in (-1, 1)])
        glasses = VGroup(*[Circle(radius=0.32, stroke_color="#C8C8C8", stroke_width=4)
                           .move_to(c + [sx * 0.45, 0.22, 0]) for sx in (-1, 1)],
                         Line(c + [-0.13, 0.25, 0], c + [0.13, 0.25, 0], stroke_color="#C8C8C8",
                              stroke_width=4))
        nose = Ellipse(width=0.38, height=0.5, fill_color=SKIN_SHADE, fill_opacity=1,
                       stroke_width=0).move_to(c + [0, -0.15, 0])
        mustache = Ellipse(width=0.95, height=0.28, fill_color=WHITE_HAIR, fill_opacity=1,
                           stroke_width=0).move_to(c + [0, -0.5, 0])
        smile = Arc(radius=0.3, start_angle=PI + 0.6, angle=PI - 1.2, stroke_color=INK,
                    stroke_width=4).move_to(c + [0, -0.75, 0])
        face = VGroup(bg, warm, shoulders, neck, side_hair, ears, head, wrinkles, brows, eyes,
                      glasses, nose, mustache, smile)

        with self.voiceover("He smiled sadly. My wife. She finished her shift here every "
                            "night at midnight. We'd sit together.") as vo:
            self.play(FadeIn(face, scale=1.08), run_time=0.8)
            self.play(smile.animate.stretch(1.25, 0), brows.animate.shift(UP * 0.05),
                      run_time=0.8)
            self.wait(max(0.1, vo.duration * 0.3 - 1.6))
            # flashback: soft sepia memory of the two of them
            memory, wife = self.flashback()
            self.play(FadeIn(memory), run_time=1.0)

        with self.voiceover("She passed away last winter.") as vo:
            flakes = snow((-W / 2, -H / 2, W / 2, H / 2))
            self.play(FadeIn(flakes), run_time=0.5)
            self.play(wife.animate.set_opacity(0), run_time=vo.duration * 0.8)
        self.wait(0.6)
        flakes.clear_updaters()
        self.play(FadeOut(VGroup(memory, flakes, face)), run_time=0.7)

    def flashback(self):
        bg = rect(-W / 2, -H / 2, W / 2, H / 2, SEPIA_BG)
        light = glow([0, 1.6, 0], color=SEPIA_1, radii=(0.8, 1.6, 2.6),
                     opacities=(0.18, 0.1, 0.06))
        table = VGroup(rect(-0.08, -2.55, 0.08, TABLE_Y, SEPIA_3),
                       rect(-1.1, TABLE_Y - 0.06, 1.1, TABLE_Y + 0.06, SEPIA_2))
        booths = VGroup(*[VGroup(
            RoundedRectangle(width=0.55, height=2.1, corner_radius=0.12, fill_color=SEPIA_3,
                             fill_opacity=1, stroke_width=0).move_to([s * 2.05, -0.55, 0]),
            rect(min(s * 2.3, s * 1.2), -1.6, max(s * 2.3, s * 1.2), -1.35, SEPIA_3))
            for s in (-1, 1)])
        him = seated_person(-1, SEPIA_3, SEPIA_1, "#5C4636", "short")
        wife = seated_person(1, SEPIA_2, SEPIA_1, "#6B4A3A", "bun", apron=True)
        cups = VGroup(mug(-0.6, SEPIA_1), mug(0.6, SEPIA_1))
        clock = wall_clock(np.array([0, 2.9, 0]), hour=12, minute=0)
        clock.set_color(SEPIA_1)[1:].set_color(SEPIA_3)
        label = Text("one year ago", font="FreeSerif", slant="ITALIC", font_size=26,
                     color=SEPIA_1).move_to([0, 3.55, 0])
        frame = vignette(0.7)
        memory = VGroup(bg, light, booths, him, wife, table, cups, clock, label, frame)
        return memory, wife

    # 5 --------------------------------------------------------------------
    def note_scene(self):
        set_, parts = cafe_set()
        drops = rain(parts["window_box"])
        man = seated_person(-1, CARDIGAN, SKIN, WHITE_HAIR, "bald", mustache=True, glasses=True)
        cups = VGroup(mug(-0.62), mug(0.62))
        mia = waitress().shift(LEFT * 0.4)
        note = Rectangle(width=0.22, height=0.15, fill_color=CREAM, fill_opacity=1,
                         stroke_width=0)

        with self.voiceover("Mia went quiet. Then she walked to the counter and came back "
                            "with a small folded note.") as vo:
            self.add(set_, drops, man, parts["table"], cups, mia)
            self.play(FadeIn(VGroup(set_, man, parts["table"], cups, mia)), run_time=0.6)
            self.wait(vo.duration * 0.2)
            self.play(mia.animate.shift(RIGHT * 2.6), run_time=1.2)
            note.move_to(mia[-1].get_center() + LEFT * 2.6 + DOWN * 0.05)
            self.wait(0.3)
            self.play(mia.animate.shift(LEFT * 2.6), FadeIn(note, shift=LEFT * 2.6),
                      run_time=1.2)

        drops.clear_updaters()
        self.play(FadeOut(VGroup(set_, man, parts["table"], cups, mia, note, drops)),
                  run_time=0.5)

    # 6 --------------------------------------------------------------------
    def final_scene(self):
        bg = rect(-W / 2, -H / 2, W / 2, H / 2, "#2A1D1A")
        warm = glow([0, 0.8, 0], radii=(1.2, 2.2, 3.4), opacities=(0.10, 0.06, 0.04))
        sleeve = Polygon([-1.2, -4, 0], [0.9, -4, 0], [0.6, -2.4, 0], [-0.8, -2.2, 0],
                         fill_color=TEAL, fill_opacity=1, stroke_width=0)
        palm = RoundedRectangle(width=1.5, height=1.4, corner_radius=0.5, fill_color=SKIN_2,
                                fill_opacity=1, stroke_width=0).move_to([-0.05, -1.75, 0])
        folded = VGroup(Rectangle(width=1.9, height=1.2, fill_color=CREAM, fill_opacity=1,
                                  stroke_color="#D8CBB8", stroke_width=2),
                        Line([-0.95, 0, 0], [0.95, 0, 0], stroke_color="#CDBEA8",
                             stroke_width=2)).rotate(0.08).move_to([0.1, -0.7, 0])
        thumb = RoundedRectangle(width=0.36, height=0.9, corner_radius=0.17, fill_color=SKIN_2,
                                 fill_opacity=1, stroke_width=0).rotate(-0.5).move_to([-0.65, -1.0, 0])
        fingers = VGroup(*[RoundedRectangle(width=0.3, height=0.6, corner_radius=0.14,
                                            fill_color=SKIN_2, fill_opacity=1, stroke_width=0)
                           .move_to([0.1 + 0.3 * i, -1.15 + 0.05 * i, 0]) for i in range(3)])
        hand_shot = VGroup(bg, warm, sleeve, palm, fingers, folded, thumb)

        paper = Rectangle(width=3.7, height=2.4, fill_color=CREAM, fill_opacity=1,
                          stroke_color="#D8CBB8", stroke_width=2).move_to([0, 0.9, 0])
        rules = VGroup(*[Line([-1.7, y, 0], [1.7, y, 0], stroke_color="#C9D6E3", stroke_width=2)
                         for y in np.arange(0.0, 1.9, 0.38)])
        writing = Text("Thank you for\nkeeping my seat.", font="FreeSerif", slant="ITALIC",
                       font_size=40, color=INK, line_spacing=1.2)
        writing.scale_to_fit_width(3.1).move_to([0, 0.95, 0])

        with self.voiceover("Sir... every morning, I find this under that cup. Same "
                            "handwriting. Always the same words.") as vo:
            self.play(FadeIn(hand_shot, shift=UP * 0.3), run_time=0.8)
            self.wait(max(0.1, vo.duration * 0.45 - 0.8))
            self.play(FadeOut(VGroup(palm, fingers, thumb, sleeve)),
                      folded.animate.rotate(-0.08).move_to([0, 0.9, 0]), run_time=0.7)
            self.play(FadeOut(folded), FadeIn(VGroup(paper, rules)), run_time=0.5)

        with self.voiceover("Thank you for keeping my seat.") as vo:
            self.play(Write(writing), run_time=vo.duration * 0.9)

        # back to the booth: steam over the second cup, a faint silhouette
        self.wait(0.4)
        self.play(FadeOut(VGroup(bg, warm, paper, rules, writing)), run_time=0.6)
        set_, parts = cafe_set()
        drops = rain(parts["window_box"])
        man = seated_person(-1, CARDIGAN, SKIN, WHITE_HAIR, "bald", mustache=True, glasses=True)
        cup1, cup2 = mug(-0.62), mug(0.62)
        wisp = steam(lambda: cup2[2].get_top(), opacity=0.55, height=1.0)
        ghost = silhouette()

        with self.voiceover("His hands began to shake.") as vo:
            self.add(set_, drops, man, parts["table"], cup1, cup2)
            self.play(FadeIn(VGroup(set_, man, parts["table"], cup1, cup2)), run_time=0.6)
            self.add(wisp)
            self.play(FadeIn(ghost), run_time=vo.duration * 0.6)
            self.play(Wiggle(man.hand, scale_value=1.04, rotation_angle=0.04, n_wiggles=10),
                      run_time=1.6)
        self.wait(1.5)
        for m in (drops, wisp):
            m.clear_updaters()
        self.play(FadeOut(VGroup(set_, man, parts["table"], cup1, cup2, ghost, drops, wisp)),
                  run_time=1.0)
        title = Text("The Empty Seat", font="FreeSerif", slant="ITALIC", font_size=54,
                     color=CREAM).scale_to_fit_width(3.8)
        self.play(FadeIn(title, shift=UP * 0.2), run_time=1.0)
        self.wait(1.5)
        self.play(FadeOut(title), run_time=0.8)
