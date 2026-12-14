"""Small drawing helpers shared by episodes."""
from __future__ import annotations

import numpy as np
from manim import Circle, Rectangle, VGroup, config


def frame_size() -> tuple[float, float]:
    return config.frame_width, config.frame_height


def rect(x0, y0, x1, y1, color, opacity=1.0, **kw) -> Rectangle:
    """Filled rectangle from two corners, no outline."""
    r = Rectangle(width=x1 - x0, height=y1 - y0, fill_color=color, fill_opacity=opacity,
                  stroke_width=0, **kw)
    return r.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])


def backdrop(color) -> Rectangle:
    w, h = frame_size()
    return rect(-w / 2 - 0.1, -h / 2 - 0.1, w / 2 + 0.1, h / 2 + 0.1, color)


def glow(center, color="#FFB86B", radii=(0.5, 1.0, 1.6, 2.4),
         opacities=(0.12, 0.07, 0.05, 0.035)) -> VGroup:
    """Soft light: stacked translucent circles."""
    return VGroup(*[Circle(radius=r, fill_color=color, fill_opacity=o, stroke_width=0)
                    .move_to(np.array(center, dtype=float)) for r, o in zip(radii, opacities)])


def live_text(get, size=28, color="#FFFFFF", font="JetBrains Mono", edge=None, weight="BOLD"):
    """Text that re-renders whenever get() returns a new string (counters, clocks).
    Change its colour with t.state["color"] = ..."""
    from manim import Text

    state = {"s": get(), "color": color, "drawn": color}
    t = Text(state["s"], font=font, weight=weight, font_size=size, color=color)

    def update(m):
        s = get()
        if s != state["s"] or state["drawn"] != state["color"]:
            state["s"], state["drawn"] = s, state["color"]
            new = Text(s, font=font, weight=weight, font_size=size, color=state["color"])
            new.scale(m.height / new.height if new.height else 1)
            new.move_to(m) if edge is None else new.move_to(m, aligned_edge=edge)
            m.become(new)

    t.add_updater(update)
    t.state = state
    return t
