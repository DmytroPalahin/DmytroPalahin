"""The buttons under the picture of the top: a capsule per link, as a picture.

A README has no button: a link is text, or a picture. Each button is a capsule of
the look of the page, in a light and a dark theme. The main one is filled, the
others have a hairline. A button says the same word in every language.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from tools.draw import BASELINE, PALETTES, capsule, document, number, text
from tools.typeset import Type, width_of

if TYPE_CHECKING:
    from tools.content import Button
    from tools.draw import Palette

KIND = "buttons"
HEIGHT = 40
# inside a button, on each side of its word
PAD = 20
LABEL: Type = Type(size=15, weight=500)


def width_of_button(button: Button) -> int:
    return math.ceil(width_of(line=button.label, kind=LABEL)) + 2 * PAD


def render(button: Button, theme: str) -> str:
    """The SVG of one button."""
    palette: Palette = PALETTES[theme]
    width: int = width_of_button(button)
    shape: str = (
        # the main button is the reverse of the page: ink for its box, and the
        # colour of a card for its word
        f'<rect width="{width}" height="{HEIGHT}" rx="{number(HEIGHT / 2)}"'
        f' fill="{palette.ink}"/>'
        if button.primary
        else capsule(x=0, y=0, width=width, height=HEIGHT, palette=palette)
    )
    return document(
        width=width,
        height=HEIGHT,
        label=button.label,
        body=[
            shape,
            text(
                line=button.label,
                x=width / 2,
                y=HEIGHT / 2 + BASELINE * LABEL.size,
                kind=LABEL,
                fill=palette.canvas if button.primary else palette.ink,
            ),
        ],
    )
