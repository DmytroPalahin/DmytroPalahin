"""The buttons under the picture of the top: one action, then links, as pictures.

A README has no button: a link is text, or a picture. As on a product page, one
button is the action, a blue capsule with its word in white, and the others are
links: a blue word and a chevron, no box. Each one has a light and a dark
picture, in a wide layout and in a smaller one for a phone, where the three must
stay on one row. The pictures of a layout have one height, so that their words
share a line. A button says the same word in every language.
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


@dataclass(frozen=True)
class Shape:
    """The measures of a button, in pixels."""

    height: int
    label: Type
    # inside the action, on each side of its word
    pad: int
    # on each side of a link: with the space a README puts between two pictures, the
    # room between two links
    link_pad: int
    # the chevron after the word of a link: how far from the word, how wide, how
    # high, and how thick its line is
    chevron_gap: int
    chevron_width: int
    chevron_height: int
    chevron_stroke: float


# The page of GitHub has 293 pixels for the buttons on a phone 375 pixels wide, and
# 278 on one of 360: the narrow buttons need 271 with the spaces between them.
SHAPES: dict[str, Shape] = {
    "wide": Shape(
        height=42,
        label=Type(size=16, weight=500),
        pad=22,
        link_pad=12,
        chevron_gap=7,
        chevron_width=5,
        chevron_height=10,
        chevron_stroke=1.6,
    ),
    "narrow": Shape(
        height=36,
        label=Type(size=14, weight=500),
        pad=16,
        link_pad=7,
        chevron_gap=5,
        chevron_width=4,
        chevron_height=8,
        chevron_stroke=1.5,
    ),
}


def width_of_button(button: Button, layout: str = LAYOUTS[0]) -> int:
    shape: Shape = SHAPES[layout]
    word: int = math.ceil(width_of(line=button.label, kind=shape.label))
    if button.primary:
        return word + 2 * shape.pad
    return word + shape.chevron_gap + shape.chevron_width + 2 * shape.link_pad


def action(button: Button, shape: Shape, width: int, palette: Palette) -> list[str]:
    """The action of the page: a capsule of the blue, its word in the middle."""
    capsule: str = (
        f'<rect width="{width}" height="{shape.height}"'
        f' rx="{number(shape.height / 2)}" fill="{palette.accent}"/>'
    )
    return [
        capsule,
        text(
            line=button.label,
            x=width / 2,
            y=shape.height / 2 + BASELINE * shape.label.size,
            kind=shape.label,
            fill=palette.on_accent,
        ),
    ]


def link(button: Button, shape: Shape, width: int, palette: Palette) -> list[str]:
    """A link: its word in blue, then a chevron that says it leads somewhere."""
    left: float = width - shape.link_pad - shape.chevron_width
    top: float = (shape.height - shape.chevron_height) / 2
    chevron: str = (
        f'<path d="M{number(left)} {number(top)}'
        f"l{shape.chevron_width} {number(shape.chevron_height / 2)}"
        f'-{shape.chevron_width} {number(shape.chevron_height / 2)}" fill="none"'
        f' stroke="{palette.link}" stroke-width="{shape.chevron_stroke}"'
        ' stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return [
        text(
            line=button.label,
            x=shape.link_pad,
            y=shape.height / 2 + BASELINE * shape.label.size,
            kind=shape.label,
            fill=palette.link,
            anchor="start",
        ),
        chevron,
    ]


def render(button: Button, theme: str, layout: str = LAYOUTS[0]) -> str:
    """The SVG of one button."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    width: int = width_of_button(button=button, layout=layout)
    return document(
        width=width,
        height=shape.height,
        label=button.label,
        body=(
            action(button=button, shape=shape, width=width, palette=palette)
            if button.primary
            else link(button=button, shape=shape, width=width, palette=palette)
        ),
    )
