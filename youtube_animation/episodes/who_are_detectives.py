"""Who Are Detectives? Explained in 1 Minute - explainer Short (vertical 9:16).

Render:
  python render.py episodes/who_are_detectives.py WhoAreDetectives --shorts --burn-subs --preview
  python render.py episodes/who_are_detectives.py WhoAreDetectives --shorts --burn-subs
"""
from __future__ import annotations

import numpy as np
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, PI, Arc, Circle, Create, Dot, Ellipse,
                   FadeIn, FadeOut, Flash, GrowFromCenter, Group, Indicate, LaggedStart, Line,
                   ParametricFunction, Polygon, Rectangle, Rotate, RoundedRectangle, Star,
                   Text, VGroup, Write, config, linear, there_and_back, smooth)

from yt import VoiceoverScene
from yt.shapes import backdrop, glow, rect

# ---------------------------------------------------------------- noir palette
NIGHT = "#0E121A"
NAVY = "#18202E"
BUILDING = "#1C2433"
SHADOW = "#07090D"
AMBER = "#FFB547"
WINDOW_LIT = "#F2C46D"
PAPER = "#F1E9DA"
INK = "#2A2320"
RED = "#D64545"
TAPE = "#F5D000"
CORK = "#9A6B3F"
WOOD = "#5C3A21"
SKIN = "#D9A982"
GREEN = "#4CC38A"
STEEL = "#C9CED6"
FONT = "Inter"
RNG = np.random.default_rng(7)


def label(text, size=34, color=PAPER, weight="BOLD"):
    return Text(text, font=FONT, weight=weight, font_size=size, color=color)


def step_header(n, title):
    pill_text = label(f"STEP {n}", 24, SHADOW)
    pill = RoundedRectangle(width=pill_text.width + 0.35, height=0.42, corner_radius=0.21,
                            fill_color=AMBER, fill_opacity=1, stroke_width=0)
    pill_text.move_to(pill)
    name = label(title, 40)
    if name.width > 4.1:
        name.scale_to_fit_width(4.1)
    return VGroup(VGroup(pill, pill_text), name).arrange(DOWN, buff=0.18).move_to([0, 3.2, 0])


# ---------------------------------------------------------------- props
def detective(color=SHADOW, rim=None):
    """Standing detective in a trench coat and fedora; origin at his feet center."""
    legs = VGroup(rect(-0.22, 0, -0.06, 1.0, color), rect(0.06, 0, 0.22, 1.0, color))
    coat = Polygon([-0.55, 0.85, 0], [0.55, 0.85, 0], [0.38, 2.75, 0], [-0.38, 2.75, 0],
                   fill_color=color, fill_opacity=1, stroke_width=0)
    collar = Polygon([-0.38, 2.75, 0], [0.38, 2.75, 0], [0.18, 2.35, 0], [0, 2.6, 0],
                     [-0.18, 2.35, 0], fill_color=color, fill_opacity=1, stroke_width=0)
    belt = rect(-0.47, 1.55, 0.47, 1.65, "#0B0E13")
    head = Circle(radius=0.27, fill_color=color, fill_opacity=1, stroke_width=0).move_to([0, 3.0, 0])
    brim = Ellipse(width=0.95, height=0.14, fill_color=color, fill_opacity=1,
                   stroke_width=0).move_to([0, 3.2, 0])
    crown = RoundedRectangle(width=0.55, height=0.34, corner_radius=0.08, fill_color=color,
                             fill_opacity=1, stroke_width=0).move_to([0, 3.38, 0])
    band = rect(-0.275, 3.23, 0.275, 3.3, "#2A2F3A")
    arm = Line([0.33, 2.55, 0], [0.75, 1.85, 0], stroke_color=color, stroke_width=20)
    fig = VGroup(legs, coat, collar, belt, arm, head, brim, crown, band)
    if rim:
        fig.set_stroke(rim, width=1.5, opacity=0.6)
    fig.hand = np.array([0.75, 1.85, 0])
    return fig


def magnifier(radius=0.42, color=STEEL):
    lens = Circle(radius=radius, stroke_color=color, stroke_width=9, fill_color="#BFE3FF",
                  fill_opacity=0.12)
    shine = Arc(radius=radius * 0.7, start_angle=PI * 0.6, angle=PI * 0.35,
                stroke_color=PAPER, stroke_width=4, stroke_opacity=0.7)
    handle = Line(ORIGIN, [0.55, -0.55, 0], stroke_color="#6B4A2E", stroke_width=16).shift(
        [radius * 0.7, -radius * 0.7, 0])
    return VGroup(handle, lens, shine)


def fingerprint(scale=1.0, color=INK):
    arcs = VGroup()
    for i in range(8):
        r = 0.08 + i * 0.075
        gap = 0.5 + 0.25 * np.sin(i * 1.7)
        arcs.add(Arc(radius=r, start_angle=-PI / 2 + gap / 2 + 0.3 * i, angle=2 * PI - gap,
                     stroke_color=color, stroke_width=4).stretch(1.3, 1))
    return arcs.scale(scale)


def shoe_print(color=PAPER, flip=False):
    sole = Ellipse(width=0.24, height=0.42, fill_color=color, fill_opacity=0.85,
                   stroke_width=0).shift(UP * 0.14)
    heel = Ellipse(width=0.19, height=0.2, fill_color=color, fill_opacity=0.85,
                   stroke_width=0).shift(DOWN * 0.24)
    g = VGroup(sole, heel)
    return g.flip(UP) if flip else g


def evidence_marker(n):
    tent = Polygon([-0.2, 0, 0], [0.2, 0, 0], [0.14, 0.4, 0], [-0.14, 0.4, 0],
                   fill_color=TAPE, fill_opacity=1, stroke_width=0)
    num = label(str(n), 22, SHADOW).move_to([0, 0.18, 0])
    return VGroup(tent, num)


def crime_tape(angle, y, width=6.5):
    band = Rectangle(width=width, height=0.34, fill_color=TAPE, fill_opacity=1, stroke_width=0)
    words = label("CRIME SCENE  •  DO NOT CROSS  •  CRIME SCENE  •  DO NOT CROSS", 17, SHADOW)
    words.scale_to_fit_height(0.15).move_to(band)
    return VGroup(band, words).rotate(angle).move_to([0, y, 0])


def bubble(text, width=None, tail="left", color=PAPER, text_color=INK, size=26):
    t = label(text, size, text_color)
    w = width or t.width + 0.45
    box = RoundedRectangle(width=w, height=t.height + 0.4, corner_radius=0.18,
                           fill_color=color, fill_opacity=1, stroke_width=0)
    s = -1 if tail == "left" else 1
    tip = Polygon([s * 0.15, -box.height / 2 + 0.02, 0], [s * 0.45, -box.height / 2 + 0.02, 0],
                  [s * 0.2, -box.height / 2 - 0.25, 0], fill_color=color, fill_opacity=1,
                  stroke_width=0)
    return VGroup(box, tip, t.move_to(box))


def photo(seed, w=0.8, h=0.95):
    rng = np.random.default_rng(seed)
    frame = rect(-w / 2, -h / 2, w / 2, h / 2, PAPER)
    bg = rect(-w / 2 + 0.06, -h / 2 + 0.18, w / 2 - 0.06, h / 2 - 0.06, "#5C6675")
    head = Circle(radius=0.15, fill_color="#2B313B", fill_opacity=1, stroke_width=0).shift(UP * 0.12)
    body = Ellipse(width=0.5, height=0.32, fill_color="#2B313B", fill_opacity=1,
                   stroke_width=0).shift(DOWN * 0.17)
    hair = Arc(radius=0.15, start_angle=0, angle=PI, stroke_color=rng.choice(["#111", "#7A5230"]),
               stroke_width=6).shift(UP * 0.14)
    return VGroup(frame, bg, body, head, hair).rotate(rng.uniform(-0.12, 0.12))


def sticky(text, color="#F7E07A"):
    note = rect(-0.55, -0.3, 0.55, 0.3, color)
    t = Text(text, font="FreeSerif", slant="ITALIC", font_size=24, color=INK)
    t.scale_to_fit_width(min(t.width, 0.95)).move_to(note)
    return VGroup(note, t)


def pin(point):
    return Dot(point, radius=0.06, color=RED)


def folder():
    back = RoundedRectangle(width=2.4, height=1.6, corner_radius=0.08, fill_color="#C89B5E",
                            fill_opacity=1, stroke_width=0)
    tab = RoundedRectangle(width=0.8, height=0.3, corner_radius=0.06, fill_color="#C89B5E",
                           fill_opacity=1, stroke_width=0).move_to(back.get_corner(UP + LEFT) + [0.5, 0.08, 0])
    front = RoundedRectangle(width=2.4, height=1.4, corner_radius=0.08, fill_color="#D9AE6F",
                             fill_opacity=1, stroke_width=0).shift(DOWN * 0.1)
    stamp = label("EVIDENCE", 30, RED).move_to(front)
    stamp_box = RoundedRectangle(width=stamp.width + 0.25, height=stamp.height + 0.2,
                                 corner_radius=0.05, stroke_color=RED, stroke_width=4).move_to(stamp)
    return VGroup(tab, back, front, VGroup(stamp_box, stamp).rotate(0.12))


# ---------------------------------------------------------------- the video
class WhoAreDetectives(VoiceoverScene):
    subtitle_chars = 24

    def construct(self):
        if config.frame_width > config.frame_height:
            raise SystemExit("Render with --shorts: this video is vertical (9:16).")
        self.hook()
        self.what_is()
        self.crime_scene()
        self.interrogation()
        self.board()
        self.court()
        self.outro()
        self.add_ambience("rain", gain=-30)

    def clear(self, run_time=0.5):
        for m in self.mobjects:
            m.clear_updaters()
        if self.mobjects:
            self.play(FadeOut(Group(*self.mobjects)), run_time=run_time)

    # 1 ---------------------------------------------------------------------
    def street(self):
        sky = backdrop(NIGHT)
        moon_glow = glow([1.3, 3.0, 0], color="#9FB4D6", radii=(0.4, 0.8, 1.3),
                         opacities=(0.25, 0.08, 0.05)).shift(UP * 0.6 + RIGHT * 0.25)
        moon = Circle(radius=0.28, fill_color="#DDE6F5", fill_opacity=1, stroke_width=0).move_to([1.55, 3.6, 0])
        buildings = VGroup()
        windows = VGroup()
        x = -2.4
        for w, h in ((0.9, 3.4), (1.1, 2.4), (0.8, 4.4), (1.2, 2.9), (0.9, 3.8)):
            buildings.add(rect(x, -2.0, x + w, -2.0 + h, BUILDING))
            for wx in np.arange(x + 0.15, x + w - 0.15, 0.25):
                for wy in np.arange(-1.6, -2.0 + h - 0.3, 0.38):
                    if RNG.random() < 0.3:
                        windows.add(rect(wx, wy, wx + 0.12, wy + 0.18, WINDOW_LIT,
                                         opacity=RNG.uniform(0.5, 0.9)))
            x += w
        street = rect(-2.4, -4.1, 2.4, -2.0, "#0A0D12")
        curb = Line([-2.4, -2.0, 0], [2.4, -2.0, 0], stroke_color="#2C3445", stroke_width=4)
        pole = VGroup(Line([-1.55, -2.0, 0], [-1.55, 1.3, 0], stroke_color="#2B2F38", stroke_width=8),
                      Line([-1.55, 1.3, 0], [-1.25, 1.3, 0], stroke_color="#2B2F38", stroke_width=8),
                      Polygon([-1.38, 1.3, 0], [-1.12, 1.3, 0], [-1.05, 1.15, 0], [-1.45, 1.15, 0],
                              fill_color=AMBER, fill_opacity=1, stroke_width=0))
        cone = Polygon([-1.42, 1.15, 0], [-1.08, 1.15, 0], [0.3, -2.0, 0], [-2.6, -2.0, 0],
                       fill_color=AMBER, fill_opacity=0.09, stroke_width=0)
        lamp_glow = glow([-1.25, 1.1, 0], color=AMBER, radii=(0.25, 0.6, 1.1),
                         opacities=(0.35, 0.12, 0.06))
        fog = VGroup(*[Ellipse(width=4 + i, height=0.8, fill_color="#AFC2DE", fill_opacity=0.05,
                               stroke_width=0).move_to([0.4 * (-1) ** i, -1.8 + 0.25 * i, 0])
                       for i in range(3)])
        return VGroup(sky, moon_glow, moon, buildings, windows, street, curb, cone, pole,
                      lamp_glow, fog)

    def hook(self):
        scene = self.street()
        cop = detective().shift([-0.35, -2.0, 0])
        title = VGroup(label("WHO ARE", 46, PAPER), label("DETECTIVES?", 58, AMBER)
                       ).arrange(DOWN, buff=0.12)
        title.scale_to_fit_width(4.0).move_to([0, 2.75, 0])
        timer = VGroup(Circle(radius=0.36, stroke_color=AMBER, stroke_width=5),
                       label("1:00", 22, AMBER)).move_to([1.6, 1.45, 0])
        lens = magnifier(0.32).move_to(cop[4].get_end() + [0.3, 0.3, 0])

        with self.voiceover("Who are detectives? I'll tell you in one minute.") as vo:
            self.add(scene)
            self.play(FadeIn(scene), FadeIn(cop, shift=LEFT * 0.4), run_time=0.8)
            self.play(Write(title[0]), FadeIn(title[1], scale=1.3), run_time=0.8)
            self.play(FadeIn(lens, scale=0.5), GrowFromCenter(timer), run_time=0.5)
            self.play(Rotate(timer[0], -2 * PI), run_time=max(0.4, vo.duration - 2.3),
                      rate_func=linear)
        self.hook_parts = (scene, cop, title, lens, timer)

    # 2 ---------------------------------------------------------------------
    def what_is(self):
        scene, cop, title, lens, timer = self.hook_parts
        word = VGroup(label("DETECTIVE", 40, AMBER), label("=", 40),
                      label("INVESTIGATOR", 40)).arrange(DOWN, buff=0.2).move_to([0, 2.5, 0])
        truth = label("Goal: find the truth", 30, PAPER, "MEDIUM").next_to(word, DOWN, buff=0.3)

        # two kinds of detectives
        badge = VGroup(Star(n=6, outer_radius=0.62, inner_radius=0.4, fill_color="#E3B341",
                            fill_opacity=1, stroke_width=0),
                       Circle(radius=0.3, fill_color="#B8862B", fill_opacity=1, stroke_width=0),
                       label("PD", 26, SHADOW))
        police = VGroup(badge, label("POLICE", 28, PAPER)).arrange(DOWN, buff=0.2)
        door = VGroup(rect(-0.65, -0.7, 0.65, 0.7, "#2B3445"),
                      rect(-0.52, -0.05, 0.52, 0.58, "#C9D8E8", opacity=0.85),
                      Text("PRIVATE\nINVESTIGATOR", font="FreeSerif", weight="BOLD", font_size=17,
                           color="#8A6A1E", line_spacing=0.9).move_to([0, 0.27, 0]),
                      Dot([0.45, -0.35, 0], radius=0.05, color=AMBER))
        private = VGroup(door, label("PRIVATE", 28, PAPER)).arrange(DOWN, buff=0.2)
        kinds = VGroup(police, private).arrange(RIGHT, buff=0.8).move_to([0, -0.35, 0])
        card = RoundedRectangle(width=4.1, height=2.6, corner_radius=0.25, fill_color=NAVY,
                                fill_opacity=0.92, stroke_color=AMBER, stroke_width=2).move_to(kinds)

        with self.voiceover("A detective is an investigator. Their job is to solve crimes by "
                            "finding the truth.") as vo:
            self.play(FadeOut(title), FadeOut(timer), FadeOut(scene[1]), FadeOut(scene[2]),
                      run_time=0.4)
            self.play(LaggedStart(*[FadeIn(w, shift=UP * 0.2) for w in word], lag_ratio=0.35),
                      run_time=1.2)
            self.play(Write(truth), run_time=0.8)
            # the lens sweeps over the street
            self.play(lens.animate.shift(RIGHT * 0.9 + DOWN * 0.3), run_time=0.8,
                      rate_func=there_and_back)
        with self.voiceover("Some work for the police. Others are private, hired by regular "
                            "people.") as vo:
            self.play(FadeIn(card), FadeIn(police, shift=UP * 0.2), run_time=0.7)
            self.play(Indicate(badge, color="#FFE08A"), run_time=0.7)
            self.wait(max(0.1, vo.duration * 0.45 - 1.4))
            self.play(FadeIn(private, shift=UP * 0.2), run_time=0.7)
        self.clear()

    # 3 ---------------------------------------------------------------------
    def crime_scene(self):
        floor = backdrop("#2A2622")
        boards = VGroup(*[Line([-2.4, y, 0], [2.4, y + 0.3, 0], stroke_color="#221E1B",
                               stroke_width=3) for y in np.arange(-4.2, 4.2, 0.55)])
        light = glow([0, 0.4, 0], color="#FFF1D6", radii=(1.2, 2.2, 3.2),
                     opacities=(0.08, 0.05, 0.03))
        outline = VGroup(  # chalk body outline
            Circle(radius=0.28).move_to([-0.9, 1.2, 0]),
            Polygon([-0.7, 0.95, 0], [0.4, 0.55, 0], [1.3, 0.9, 0], [1.4, 0.55, 0],
                    [0.5, 0.2, 0], [0.9, -0.5, 0], [0.6, -0.6, 0], [0.15, 0.05, 0],
                    [-0.4, 0.35, 0], [-1.3, 0.2, 0], [-1.35, 0.5, 0], [-0.8, 0.75, 0]),
        ).set_stroke(PAPER, width=4, opacity=0.8).set_fill(opacity=0)
        tapes = VGroup(crime_tape(0.32, 2.25), crime_tape(-0.25, -1.75))
        header = step_header(1, "THE CRIME SCENE")
        header_bg = rect(-2.4, 2.6, 2.4, 3.85, SHADOW, opacity=0.75)

        with self.voiceover("Step one: the crime scene. Detectives secure the area and look "
                            "for evidence.") as vo:
            self.add(floor, boards, light)
            self.play(FadeIn(VGroup(floor, boards, light)), Create(outline), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 2) for t in tapes], lag_ratio=0.4),
                      run_time=0.9)
            self.play(FadeIn(header_bg), FadeIn(header, shift=DOWN * 0.2), run_time=0.6)
            markers = VGroup(*[evidence_marker(i + 1).move_to(p) for i, p in enumerate(
                [[-1.6, -0.6, 0], [1.6, 1.4, 0], [1.2, -1.1, 0]])])
            self.play(LaggedStart(*[GrowFromCenter(m) for m in markers], lag_ratio=0.3),
                      run_time=max(0.6, vo.duration - 2.6))

        # fingerprint / footprints / a single hair, each with a pop-up word
        self.play(FadeOut(outline), FadeOut(markers), run_time=0.4)
        print_ = VGroup(RoundedRectangle(width=1.5, height=1.8, corner_radius=0.15,
                                         fill_color=PAPER, fill_opacity=1, stroke_width=0),
                        fingerprint(1.0)).move_to([0, 0.45, 0])
        steps = VGroup(*[shoe_print(flip=i % 2 == 1).rotate(0.25).move_to(
            [0.16 * (-1) ** i, -0.5 + 0.5 * i, 0]) for i in range(4)])
        hair = ParametricFunction(lambda t: np.array([0.4 * t, 0.08 * np.sin(9 * t), 0]),
                                  t_range=[0, 3, 0.02], stroke_color="#3A2A1E", stroke_width=3)
        hair_spot = VGroup(Circle(radius=0.95, fill_color=PAPER, fill_opacity=0.9, stroke_width=0),
                           hair.scale(0.9).move_to(ORIGIN)).move_to([0, 0.45, 0])
        lens = magnifier(0.75)
        lens.shift(hair_spot.get_center() - lens[1].get_center())
        word = label("FINGERPRINTS", 40, AMBER).move_to([0, 2.05, 0])
        shelf = [[-1.35, -1.25, 0], [0, -1.25, 0], [1.35, -1.25, 0]]

        def swap_word(text):
            new = label(text, 40, AMBER)
            if new.width > 4.1:
                new.scale_to_fit_width(4.1)
            new.move_to([0, 2.05, 0])
            return FadeOut(word, shift=UP * 0.3), FadeIn(new, shift=UP * 0.3), new

        with self.voiceover("Fingerprints, footprints, a single hair. Nothing is too small.") as vo:
            part = vo.duration / 4
            self.play(tapes.animate.set_opacity(0.25), FadeIn(print_[0]),
                      Create(print_[1], lag_ratio=0.3), FadeIn(word, shift=UP * 0.3), run_time=part)
            out_, in_, word = swap_word("FOOTPRINTS")
            self.play(print_.animate.scale(0.45).move_to(shelf[0]), out_, in_,
                      LaggedStart(*[FadeIn(st, scale=1.4) for st in steps], lag_ratio=0.5),
                      run_time=part)
            out_, in_, word = swap_word("A SINGLE HAIR")
            self.play(steps.animate.scale(0.45).move_to(shelf[1]), out_, in_,
                      FadeIn(hair_spot), FadeIn(lens, scale=0.6), run_time=part)
            out_, in_, word = swap_word("NOTHING IS TOO SMALL")
            self.play(hair_spot.animate.scale(1.15), lens.animate.scale(1.15), out_, in_,
                      run_time=part * 0.8)
        self.clear()

    # 4 ---------------------------------------------------------------------
    def interrogation(self):
        room = backdrop("#11151C")
        wall = rect(-2.4, -1.0, 2.4, 2.4, "#1A2029")
        cord = Line([0, 4.1, 0], [0, 1.7, 0], stroke_color="#333", stroke_width=3)
        shade = Polygon([-0.15, 1.7, 0], [0.15, 1.7, 0], [0.45, 1.35, 0], [-0.45, 1.35, 0],
                        fill_color="#3D4654", fill_opacity=1, stroke_width=0)
        cone = Polygon([-0.4, 1.35, 0], [0.4, 1.35, 0], [2.0, -1.2, 0], [-2.0, -1.2, 0],
                       fill_color="#FFF3C4", fill_opacity=0.12, stroke_width=0)
        bulb = glow([0, 1.3, 0], color="#FFF3C4", radii=(0.2, 0.5, 1.0), opacities=(0.6, 0.15, 0.06))
        table = VGroup(rect(-1.7, -1.3, 1.7, -1.1, "#4A3B2E"), rect(-1.5, -2.2, -1.35, -1.3, "#3A2E24"),
                       rect(1.35, -2.2, 1.5, -1.3, "#3A2E24"))
        # detective (left, hat) and suspect (right, sweating)
        det = VGroup(Ellipse(width=1.1, height=1.4, fill_color=SHADOW, fill_opacity=1,
                             stroke_width=0).move_to([-1.55, -0.55, 0]),
                     Circle(radius=0.3, fill_color=SHADOW, fill_opacity=1, stroke_width=0).move_to([-1.5, 0.45, 0]),
                     Ellipse(width=0.95, height=0.13, fill_color=SHADOW, fill_opacity=1,
                             stroke_width=0).move_to([-1.5, 0.68, 0]),
                     RoundedRectangle(width=0.52, height=0.3, corner_radius=0.07, fill_color=SHADOW,
                                      fill_opacity=1, stroke_width=0).move_to([-1.5, 0.84, 0]))
        sus = VGroup(Ellipse(width=1.1, height=1.4, fill_color="#5B6B4E", fill_opacity=1,
                             stroke_width=0).move_to([1.55, -0.55, 0]),
                     Circle(radius=0.3, fill_color=SKIN, fill_opacity=1, stroke_width=0).move_to([1.5, 0.45, 0]),
                     Arc(radius=0.3, start_angle=0.2, angle=PI - 0.4, stroke_color="#3B2A1E",
                         stroke_width=9).move_to([1.5, 0.67, 0]),
                     Dot([1.38, 0.5, 0], radius=0.03, color=INK),
                     Line([1.33, 0.32, 0], [1.45, 0.33, 0], stroke_color=INK, stroke_width=3))
        sweat = Ellipse(width=0.07, height=0.12, fill_color="#9FD4FF", fill_opacity=0.9,
                        stroke_width=0).move_to([1.75, 0.55, 0])
        header = step_header(2, "WITNESSES & SUSPECTS")

        q = bubble("Where were you at 9 PM?", size=22, tail="left")
        a = bubble("I was home all night.", size=22, tail="right")
        for b, y in ((q, 1.95), (a, 1.2)):
            if b.width > 4.1:
                b.scale_to_fit_width(4.1)
            b.move_to([0, y, 0])
        with self.voiceover("Step two: witnesses and suspects. They ask questions and listen "
                            "carefully.") as vo:
            self.add(room, wall)
            self.play(FadeIn(VGroup(room, wall, cord, shade, table, det, sus)), run_time=0.7)
            self.play(FadeIn(cone), FadeIn(bulb), run_time=0.5)
            self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.5)
            self.play(FadeIn(q, scale=0.8), run_time=0.5)
            self.play(FadeIn(a, scale=0.8), FadeIn(sweat), run_time=0.5)
            self.play(sweat.animate.shift(DOWN * 0.35).set_opacity(0), run_time=max(0.4, vo.duration - 2.8))

        lie = VGroup(label("LIE?", 64, RED)).rotate(0.18).move_to([0.75, -0.25, 0])
        ring = RoundedRectangle(width=lie.width + 0.35, height=lie.height + 0.3, corner_radius=0.1,
                                stroke_color=RED, stroke_width=6).rotate(0.18).move_to(lie)
        clue = label("muddy shoes", 24, AMBER).move_to([0.95, -1.55, 0])
        with self.voiceover("Often, the lie matters more than the answer.") as vo:
            self.play(Indicate(a, color=RED, scale_factor=1.08), run_time=0.7)
            self.play(FadeIn(VGroup(lie, ring), scale=1.6), run_time=0.4)
            self.play(Flash(ring, color=RED, line_length=0.3), FadeIn(clue, shift=UP * 0.2),
                      run_time=max(0.4, vo.duration - 1.1))
        self.clear()

    # 5 ---------------------------------------------------------------------
    def board(self):
        wall = backdrop("#1B1F27")
        frame = RoundedRectangle(width=4.3, height=5.3, corner_radius=0.08, fill_color=WOOD,
                                 fill_opacity=1, stroke_width=0).move_to([0, 0.05, 0])
        cork = rect(-2.0, -2.45, 2.0, 2.55, CORK)
        specks = VGroup(*[Dot([RNG.uniform(-1.9, 1.9), RNG.uniform(-2.35, 2.45), 0], radius=0.015,
                              color="#7A5230") for _ in range(120)])
        header = step_header(3, "CONNECT THE DOTS")
        header_bg = rect(-2.4, 2.65, 2.4, 3.85, SHADOW, opacity=0.0)
        # items on the board
        victim = photo(1).move_to([0, 0.35, 0])
        s1 = photo(2).move_to([-1.35, 1.6, 0])
        s2 = photo(3).move_to([1.35, 1.6, 0])
        s3 = photo(4).move_to([-1.3, -1.25, 0])
        car = VGroup(rect(-0.5, -0.32, 0.5, 0.32, PAPER), label("CAR\n7XK-219", 16, INK)).move_to([1.3, -1.3, 0])
        pins = VGroup(*[pin(m.get_top() + DOWN * 0.06) for m in (victim, s1, s2, s3, car)])
        strings = VGroup(*[Line(pins[0].get_center(), p.get_center(), stroke_color=RED, stroke_width=3)
                           for p in pins[1:]])
        motive = sticky("MOTIVE?").move_to([-0.75, -0.25, 0]).rotate(-0.08)
        opportunity = sticky("OPPORTUNITY?", "#9FE0C8").move_to([0.85, -0.25, 0]).rotate(0.06)
        odd = sticky("doesn't fit!", "#F7A8A8").move_to([0, -2.0, 0]).rotate(-0.05)

        with self.voiceover("Step three: connecting the dots. Every clue goes on the board.") as vo:
            self.add(wall)
            self.play(FadeIn(VGroup(wall, frame, cork, specks)), FadeIn(header, shift=DOWN * 0.2),
                      run_time=0.7)
            items = [victim, s1, s2, s3, car]
            self.play(LaggedStart(*[FadeIn(m, scale=1.2, shift=DOWN * 0.1) for m in items],
                                  lag_ratio=0.25), run_time=1.4)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in pins], lag_ratio=0.15), run_time=0.5)
            self.play(LaggedStart(*[Create(s) for s in strings], lag_ratio=0.3),
                      run_time=max(0.6, vo.duration - 2.6))
        with self.voiceover("Who had a motive? Who had the opportunity? What doesn't fit?") as vo:
            part = vo.duration / 3
            self.play(FadeIn(motive, shift=DOWN * 0.15), Indicate(s1, scale_factor=1.1), run_time=part)
            self.play(FadeIn(opportunity, shift=DOWN * 0.15), Indicate(s2, scale_factor=1.1), run_time=part)
            self.play(FadeIn(odd, shift=DOWN * 0.15), Indicate(car, color=RED, scale_factor=1.15),
                      run_time=part)
        self.clear()

    # 6 ---------------------------------------------------------------------
    def court(self):
        hall = backdrop("#2A1E17")
        panels = VGroup(*[rect(x, -1.0, x + 0.7, 2.4, "#352619") for x in np.arange(-2.2, 2.3, 0.9)])
        gold = "#D4AF4F"
        pans = VGroup(*[VGroup(Line([sx * 0.7, 0.35, 0], [sx * 0.7 - 0.25, -0.2, 0], stroke_color=gold, stroke_width=3),
                               Line([sx * 0.7, 0.35, 0], [sx * 0.7 + 0.25, -0.2, 0], stroke_color=gold, stroke_width=3),
                               Arc(radius=0.27, start_angle=PI, angle=PI, stroke_color=gold,
                                   stroke_width=6).move_to([sx * 0.7, -0.27, 0]))
                        for sx in (-1, 1)])
        seal = VGroup(Line([0, -0.6, 0], [0, 0.5, 0], stroke_color=gold, stroke_width=7),
                      Line([-0.7, 0.35, 0], [0.7, 0.35, 0], stroke_color=gold, stroke_width=6),
                      Polygon([-0.3, -0.6, 0], [0.3, -0.6, 0], [0, -0.4, 0], fill_color=gold,
                              fill_opacity=1, stroke_width=0),
                      Dot([0, 0.55, 0], radius=0.08, color=gold), pans).move_to([0, 1.45, 0])
        bench = VGroup(rect(-2.4, -2.4, 2.4, -0.2, "#4A3220"), rect(-2.4, -0.3, 2.4, -0.15, "#6A482C"))
        header = step_header(4, "PROOF")
        gavel_head = RoundedRectangle(width=0.8, height=0.32, corner_radius=0.08, fill_color="#7A4E2A",
                                      fill_opacity=1, stroke_width=0)
        gavel = VGroup(Line([0, 0, 0], [0.95, 0, 0], stroke_color="#7A4E2A", stroke_width=12),
                       gavel_head.move_to([0.0, 0, 0]).rotate(PI / 2)).move_to([1.25, 0.35, 0])
        block = Ellipse(width=0.7, height=0.18, fill_color="#5A3A1E", fill_opacity=1,
                        stroke_width=0).move_to([0.85, -0.08, 0])
        guess = label("A GUESS", 40, PAPER).move_to([0, 0.55, 0])
        cross = Line(guess.get_left() + LEFT * 0.1, guess.get_right() + RIGHT * 0.1,
                     stroke_color=RED, stroke_width=8)
        evidence = folder().scale(0.8).move_to([-0.6, -0.95, 0])
        check = VGroup(Circle(radius=0.32, fill_color=GREEN, fill_opacity=1, stroke_width=0),
                       Line([-0.14, 0.0, 0], [-0.03, -0.12, 0], stroke_color=PAPER, stroke_width=7),
                       Line([-0.03, -0.12, 0], [0.16, 0.13, 0], stroke_color=PAPER, stroke_width=7)
                       ).move_to([1.15, -0.85, 0])

        with self.voiceover("Step four: proof. A guess is not enough.") as vo:
            self.add(hall)
            self.play(FadeIn(VGroup(hall, panels, seal, bench)), FadeIn(header, shift=DOWN * 0.2),
                      run_time=0.7)
            self.play(Write(guess), run_time=0.6)
            self.play(Create(cross), run_time=max(0.3, vo.duration - 1.4))
        with self.voiceover("They need evidence strong enough to hold up in court.") as vo:
            self.play(FadeOut(VGroup(guess, cross)), run_time=0.3)
            self.play(FadeIn(evidence, shift=UP * 0.6), FadeIn(block), FadeIn(gavel), run_time=0.7)
            pivot = gavel[0].get_right()
            self.play(Rotate(gavel, 0.6, about_point=pivot), run_time=0.35)
            self.play(Rotate(gavel, -0.6, about_point=pivot), run_time=0.15)
            self.play(Flash(block.get_top(), color=AMBER, line_length=0.35, num_lines=10),
                      GrowFromCenter(check), run_time=0.5)
            self.wait(max(0.1, vo.duration - 2.0 - 0.3))
        self.clear()

    # 7 ---------------------------------------------------------------------
    def outro(self):
        bg = backdrop(NIGHT)
        light = glow([0, 0.6, 0], color=AMBER, radii=(1.0, 1.8, 2.8), opacities=(0.14, 0.08, 0.05))
        shoulders = Ellipse(width=4.2, height=2.6, fill_color=SHADOW, fill_opacity=1,
                            stroke_width=0).move_to([0, -2.3, 0])
        collar = VGroup(Polygon([-1.3, -1.0, 0], [-0.25, -1.1, 0], [-0.6, -2.0, 0], fill_color="#0B0E13",
                                fill_opacity=1, stroke_width=0),
                        Polygon([1.3, -1.0, 0], [0.25, -1.1, 0], [0.6, -2.0, 0], fill_color="#0B0E13",
                                fill_opacity=1, stroke_width=0))
        head = Ellipse(width=1.7, height=2.1, fill_color="#1A1D24", fill_opacity=1,
                       stroke_width=0).move_to([0, 0.05, 0])
        brim = Ellipse(width=3.0, height=0.45, fill_color=SHADOW, fill_opacity=1,
                       stroke_width=0).move_to([0, 0.8, 0])
        crown = RoundedRectangle(width=1.7, height=1.0, corner_radius=0.25, fill_color=SHADOW,
                                 fill_opacity=1, stroke_width=0).move_to([0, 1.3, 0])
        band = rect(-0.85, 0.85, 0.85, 1.05, "#3A2E1E")
        eyes = VGroup(*[Ellipse(width=0.22, height=0.08, fill_color=AMBER, fill_opacity=1,
                                stroke_width=0).move_to([sx * 0.35, 0.3, 0]) for sx in (-1, 1)])
        bust = VGroup(shoulders, collar, head, crown, band, brim, eyes)
        qmark = label("?", 150, AMBER).move_to([1.4, 2.4, 0])
        traits = VGroup(*[label(w, 34, c) for w, c in (("PATIENCE", PAPER), ("LOGIC", PAPER),
                                                       ("COURAGE", AMBER))]
                        ).arrange(DOWN, buff=0.15).move_to([-1.05, 2.75, 0])
        follow_text = label("FOLLOW FOR MORE", 26, PAPER)
        follow = VGroup(RoundedRectangle(width=follow_text.width + 0.6, height=0.62, corner_radius=0.31,
                                         fill_color=RED, fill_opacity=1, stroke_width=0),
                        follow_text).move_to([0, -1.2, 0])
        follow[1].move_to(follow[0])

        with self.voiceover("That's how detectives work: patience, logic, and the courage to "
                            "ask one more question.") as vo:
            self.add(bg)
            self.play(FadeIn(VGroup(bg, light)), FadeIn(bust, shift=UP * 0.3), run_time=0.8)
            self.play(eyes.animate.stretch(0.2, 1), run_time=0.12)
            self.play(eyes.animate.stretch(5, 1), run_time=0.12)
            self.wait(max(0.1, vo.duration * 0.3 - 1.0))
            self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 0.3) for t in traits], lag_ratio=0.6),
                      run_time=vo.duration * 0.45)
            self.play(FadeIn(qmark, scale=0.4), run_time=0.5)
        with self.voiceover("Want a real detective story next? Follow for more.") as vo:
            self.play(qmark.animate.scale(1.15), rate_func=there_and_back, run_time=0.6)
            self.wait(max(0.1, vo.duration * 0.4 - 0.6))
            self.play(GrowFromCenter(follow), run_time=0.5)
            self.play(Indicate(follow, color="#FF6B6B", scale_factor=1.08), run_time=0.7)
        self.wait(0.8)
        self.clear(0.6)
