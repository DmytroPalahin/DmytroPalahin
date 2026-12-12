"""The buttons under the picture of the top: one action, then quiet buttons.

A README has no button: a link is text, or a picture. One button is the action of
the page: a box full of the ink of its theme, its word in the colour of a card.
The others are quiet: a small card with a hairline around it, its word in ink.
Each one draws its own background, so it is read on a page of either theme. A
button has a light and a dark picture, in a wide layout and in a smaller one for
a phone, where the three must stay on one row. The pictures of a layout have one
height, so that their words share a line. A button says the same word in every
language.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import TYPE_CHECKING

from tools.draw import BASELINE, LAYOUTS, PALETTES, document, number, text
from tools.typeset import Type, width_of

if TYPE_CHECKING:
    from tools.content import Button
    from tools.draw import Palette

KIND = "buttons"
# the line around a quiet button, in pixels
LINE = 1


@dataclass(frozen=True)
class Shape:
    """The measures of a button, in pixels."""

    height: int
    # the corners of the box: rounded, not the half circle of a capsule
    radius: int
    label: Type
    # inside the action, on each side of its word
    pad: int
    # inside a quiet button, on each side of its word
    quiet_pad: int


# The page of GitHub has 293 pixels for the buttons on a phone 375 pixels wide, and
# 278 on one of 360: the narrow buttons need 268 with the spaces between them.
SHAPES: dict[str, Shape] = {
    "wide": Shape(
        height=42,
        radius=11,
        label=Type(size=16, weight=500),
        pad=20,
        quiet_pad=16,
    ),
    "narrow": Shape(
        height=36,
        radius=10,
        label=Type(size=14, weight=500),
        pad=14,
        quiet_pad=12,
    ),
}


def width_of_button(button: Button, layout: str = LAYOUTS[0]) -> int:
    shape: Shape = SHAPES[layout]
    word: int = math.ceil(width_of(line=button.label, kind=shape.label))
    return word + 2 * (shape.pad if button.primary else shape.quiet_pad)


def box(button: Button, shape: Shape, width: int, palette: Palette) -> str:
    """The box of a button: full of ink for the action, a card with a hairline for
    a quiet one."""
    if button.primary:
        return (
            f'<rect width="{width}" height="{shape.height}" rx="{shape.radius}"'
            f' fill="{palette.ink}"/>'
        )
    # a line is drawn half on each side of its path: the path is inside the picture
    inset: float = LINE / 2
    return (
        f'<rect x="{number(inset)}" y="{number(inset)}"'
        f' width="{number(width - LINE)}" height="{number(shape.height - LINE)}"'
        f' rx="{number(shape.radius - inset)}" fill="{palette.canvas}"'
        f' stroke="{palette.hairline}" stroke-width="{LINE}"/>'
    )


def render(button: Button, theme: str, layout: str = LAYOUTS[0]) -> str:
    """The SVG of one button: its box, and its word in the middle."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    width: int = width_of_button(button=button, layout=layout)
    word: str = text(
        line=button.label,
        x=width / 2,
        y=shape.height / 2 + BASELINE * shape.label.size,
        kind=shape.label,
        fill=palette.canvas if button.primary else palette.ink,
    )
    return document(
        width=width,
        height=shape.height,
        label=button.label,
        body=[box(button=button, shape=shape, width=width, palette=palette), word],
    )
