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
