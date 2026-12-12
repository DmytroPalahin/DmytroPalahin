"""The buttons under the picture of the top: one action, then links, as pictures.

A README has no button: a link is text, or a picture. As on a product page, one
button is the action, a blue capsule with its word in white, and the others are
links: a blue word and a chevron, no box. Each one has a light and a dark
picture, of one height so that their words share a line. A button says the same
word in every language.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from tools.draw import BASELINE, PALETTES, document, number, text
from tools.typeset import Type, width_of

if TYPE_CHECKING:
    from tools.content import Button
    from tools.draw import Palette

KIND = "buttons"
HEIGHT = 42
LABEL: Type = Type(size=16, weight=500)
# inside the action, on each side of its word
PAD = 22
# on each side of a link: with the space a README puts between two pictures, the
# room between two links
LINK_PAD = 12
# the chevron after the word of a link: how far from the word, how wide, how high
CHEVRON_GAP = 7
CHEVRON_WIDTH = 5
CHEVRON_HEIGHT = 10
CHEVRON_STROKE = 1.6


def width_of_button(button: Button) -> int:
    word: int = math.ceil(width_of(line=button.label, kind=LABEL))
    if button.primary:
        return word + 2 * PAD
    return word + CHEVRON_GAP + CHEVRON_WIDTH + 2 * LINK_PAD


def action(button: Button, palette: Palette) -> list[str]:
    """The action of the page: a capsule of the blue, its word in the middle."""
    width: int = width_of_button(button)
    capsule: str = (
        f'<rect width="{width}" height="{HEIGHT}" rx="{number(HEIGHT / 2)}"'
        f' fill="{palette.accent}"/>'
    )
    return [
        capsule,
        text(
            line=button.label,
            x=width / 2,
            y=HEIGHT / 2 + BASELINE * LABEL.size,
            kind=LABEL,
            fill=palette.on_accent,
        ),
    ]


def link(button: Button, palette: Palette) -> list[str]:
    """A link: its word in blue, then a chevron that says it leads somewhere."""
    left: float = width_of_button(button) - LINK_PAD - CHEVRON_WIDTH
    top: float = (HEIGHT - CHEVRON_HEIGHT) / 2
    chevron: str = (
        f'<path d="M{number(left)} {number(top)}'
        f"l{CHEVRON_WIDTH} {number(CHEVRON_HEIGHT / 2)}"
        f'-{CHEVRON_WIDTH} {number(CHEVRON_HEIGHT / 2)}" fill="none"'
        f' stroke="{palette.link}" stroke-width="{CHEVRON_STROKE}"'
        ' stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return [
        text(
            line=button.label,
            x=LINK_PAD,
            y=HEIGHT / 2 + BASELINE * LABEL.size,
            kind=LABEL,
            fill=palette.link,
            anchor="start",
        ),
        chevron,
    ]


def render(button: Button, theme: str) -> str:
    """The SVG of one button."""
    palette: Palette = PALETTES[theme]
    return document(
        width=width_of_button(button),
        height=HEIGHT,
        label=button.label,
        body=(
            action(button=button, palette=palette)
            if button.primary
            else link(button=button, palette=palette)
        ),
    )
