"""Example explainer: how a web page reaches your screen (~40 s).

Render:  python render.py episodes/example_how_internet_works.py HowInternetWorks
"""
from manim import (DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow,
                   Indicate, LaggedStart, MoveAlongPath, RoundedRectangle, Text,
                   VGroup, Dot, Write)

from yt import VoiceoverScene, style


def box(label: str, color) -> VGroup:
    rect = RoundedRectangle(corner_radius=0.2, width=3.2, height=1.4,
                            stroke_color=color, stroke_width=4)
    text = Text(label, font=style.FONT, font_size=style.BODY_SIZE, color=style.FG)
    return VGroup(rect, text)


class HowInternetWorks(VoiceoverScene):
    def construct(self):
        title = Text("How the Internet Works", font=style.FONT,
                     font_size=style.TITLE_SIZE, color=style.ACCENT)

        with self.voiceover("Every time you open a website, a tiny journey happens "
                            "in less than a second.") as vo:
            self.play(Write(title), run_time=vo.duration * 0.6)

        self.play(title.animate.scale(0.6).to_edge(UP))

        you = box("You", style.ACCENT_2).shift(LEFT * 4.5)
        dns = box("DNS", style.MUTED).shift(UP * 0.3)
        server = box("Server", style.ACCENT).shift(RIGHT * 4.5)

        with self.voiceover("Your browser first asks a DNS server: where does this "
                            "website actually live?") as vo:
            self.play(FadeIn(you, shift=UP), run_time=0.6)
            self.play(FadeIn(dns, shift=UP), run_time=0.6)
            ask = Arrow(you.get_right(), dns.get_left(), color=style.ACCENT_2)
            self.play(GrowArrow(ask))
            self.play(Indicate(dns, color=style.ACCENT_2))

        with self.voiceover("The DNS answers with an address, a string of numbers "
                            "that points to a real computer.") as vo:
            ip = Text("142.250.74.14", font=style.FONT, font_size=28,
                      color=style.ACCENT).next_to(dns, DOWN)
            self.play(Write(ip), run_time=vo.duration * 0.5)

        with self.voiceover("Then your request travels across the network to that "
                            "server, and the page comes back to you.") as vo:
            self.play(FadeOut(ask), FadeIn(server, shift=UP))
            path = Arrow(you.get_right(), server.get_left(), buff=0.1,
                         color=style.ACCENT).shift(DOWN * 1.8)
            self.play(Create(path))
            packet = Dot(color=style.ACCENT).move_to(path.get_start())
            self.play(MoveAlongPath(packet, path), run_time=1.2)
            self.play(packet.animate.move_to(path.get_start()), run_time=1.2)

        with self.voiceover("That's it. Ask, find, fetch. Subscribe for more "
                            "simple explanations!") as vo:
            words = VGroup(*[Text(w, font=style.FONT, font_size=48, color=c)
                             for w, c in [("Ask", style.ACCENT_2), ("Find", style.MUTED),
                                          ("Fetch", style.ACCENT)]]).arrange(RIGHT, buff=1)
            self.play(FadeOut(VGroup(you, dns, server, ip, path, packet)))
            self.play(LaggedStart(*[FadeIn(w, shift=UP) for w in words], lag_ratio=0.4))
