"""The buttons under the picture of the top: three small cards, alike.

A README has no button: a link is text, or a picture. A button is a small card
with a hairline around it, its word in ink. The three are alike: none is a box of
another colour, and their order says which comes first. Each one draws its own
background, so it is read on a page of either theme. A button has a light and a
dark picture, in a wide layout and in a smaller one for a phone, where the three
must stay on one row. The pictures of a layout have one height, so that their
words share a line. A button says the same word in every language.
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
# the line around a button, in pixels
LINE = 1


@dataclass(frozen=True)
class Shape:
    """The measures of a button, in pixels."""

    height: int
    # the corners of the box: rounded, not the half circle of a capsule
    radius: int
    label: Type
    # inside the box, on each side of its word
    pad: int


# The page of GitHub has 278 pixels for the buttons on a phone 360 pixels wide, and
# 238 on one of 320: the narrow buttons need 230 with the spaces between them, the
# wide ones 275.
SHAPES: dict[str, Shape] = {
    "wide": Shape(
        height=42,
        radius=11,
        label=Type(size=16, weight=500),
        pad=16,
    ),
    "narrow": Shape(
        height=36,
        radius=10,
        label=Type(size=14, weight=500),
        pad=12,
    ),
}


def width_of_button(button: Button, layout: str = LAYOUTS[0]) -> int:
    shape: Shape = SHAPES[layout]
    word: int = math.ceil(width_of(line=button.label, kind=shape.label))
    return word + 2 * shape.pad


def box(shape: Shape, width: int, palette: Palette) -> str:
    """The box of a button: a card with a hairline around it."""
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
        fill=palette.ink,
    )
    return document(
        width=width,
        height=shape.height,
        label=button.label,
        body=[box(shape=shape, width=width, palette=palette), word],
    )
