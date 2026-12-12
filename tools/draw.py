"""The shapes the pictures of the profile are made of: a card, a line, a metal.

The look: a card darker or grayer than its page, large type, a headline lit from
above, and around it the grays of the pages of GitHub, so that a card belongs to
the page it is shown on. GitHub removes the styles of a README, so everything
that has a shape on the page is a picture drawn here.

A picture loads nothing: GitHub serves the SVG of a repository with a policy that
blocks web fonts, so the text is set in the fonts of the system. Each line has the
width `tools.typeset` computes: see that module.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from xml.sax.saxutils import escape

from tools import ASSETS
from tools.typeset import Type, width_of

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

# the first theme and the first layout are the ones of the <img> of a README: what a
# client shows when it reads no <source>
THEMES: tuple[str, ...] = ("light", "dark")
LAYOUTS: tuple[str, ...] = ("wide", "narrow")
FONTS = (
    "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI Variable Display',"
    " 'Segoe UI', Roboto, 'Helvetica Neue', 'Noto Sans', Arial, sans-serif"
)
# where the baseline of a word is, under the middle of its button, as a part of the
# size of the type
BASELINE = 0.35
# how much of its width a line has on the left of its `x`, by anchor
BEFORE: dict[str, float] = {"start": 0, "middle": 0.5}


@dataclass(frozen=True)
class Palette:
    # the background of a card
    canvas: str
    ink: str
    muted: str
    hairline: str
    # the dot of a status
    live: str
    # a second line of small type, under a muted one
    faint: str
    # a headline in the grays of a metal: where each gray is on the way of the light
    # over the headline, from 0 to 1
    metal: tuple[tuple[float, str], ...]
    # the thin light at the foot of a card
    beam: str
    beam_opacity: float
    # the one action of the page, and the word written on it
    accent: str
    on_accent: str
    # a link drawn without a card, on the page of GitHub in this theme
    link: str
    page: str


# The grays and the green are the ones of the pages of GitHub, in its light and in
# its dark theme: a card is the inset of its page, its text the text of the page.
# The light of a headline falls from above: its first gray is its brightest.
PALETTES: dict[str, Palette] = {
    "light": Palette(
        canvas="#f6f8fa",
        ink="#1f2328",
        muted="#59636e",
        hairline="#d1d9e0",
        live="#1f883d",
        faint="#656d76",
        metal=((0, "#0d1014"), (0.4, "#262c33"), (1, "#656d76")),
        beam="#1f2328",
        beam_opacity=0.45,
        accent="#0071e3",
        on_accent="#ffffff",
        link="#0066cc",
        page="#ffffff",
    ),
    "dark": Palette(
        canvas="#010409",
        ink="#f0f6fc",
        muted="#9198a1",
        hairline="#3d444d",
        live="#3fb950",
        faint="#7d8590",
        metal=((0, "#ffffff"), (0.4, "#e6eaef"), (1, "#8b949e")),
        beam="#ffffff",
        beam_opacity=0.85,
        accent="#0071e3",
        on_accent="#ffffff",
        link="#2997ff",
        page="#0d1117",
    ),
}


@dataclass(frozen=True)
class Run:
    """A part of a line written in one colour."""

    words: str
    fill: str


def number(value: float) -> str:
    """A measure as an SVG writes it: no more than one decimal, no useless zero."""
    return f"{round(value, 1):g}"


def path_of(kind: str, name: str, theme: str, layout: str = LAYOUTS[0]) -> Path:
    """The file of a picture: assets/<kind>/<name>-<theme>[-narrow].svg."""
    suffix: str = "" if layout == LAYOUTS[0] else f"-{layout}"
    return ASSETS / kind / f"{name}-{theme}{suffix}.svg"


def rich(runs: Sequence[Run], x: float, y: float, kind: Type, anchor: str) -> str:
    """A line of several colours, at the width `tools.typeset` gives it.

    `anchor` says what `x` is: the left end of the line, or its middle. Each colour
    is a <text> of its own, written from its left end at its own width: Safari
    gives the `textLength` of a line to each <tspan> inside it, and a line placed
    by its middle then leaves its place. The spaces around a colour are room
    before and after it, since an SVG drops the spaces at the ends of a <text>.
    A line of several colours is a group without attribute.
    """
    line: str = "".join(run.words for run in runs)
    left: float = x - BEFORE[anchor] * width_of(line=line, kind=kind)
    parts: list[str] = []
    for run in runs:
        words: str = run.words.strip(" ")
        if words:
            indent: str = run.words[: len(run.words) - len(run.words.lstrip(" "))]
            start: float = left + width_of(line=indent, kind=kind)
            parts.append(
                f'<text x="{number(start)}" y="{number(y)}"'
                f' font-size="{number(kind.size)}" font-weight="{kind.weight}"'
                f' fill="{run.fill}"'
                f' textLength="{number(width_of(line=words, kind=kind))}">'
                f"{escape(words)}</text>"
            )
        left += width_of(line=run.words, kind=kind)
    return parts[0] if len(parts) == 1 else f"<g>{''.join(parts)}</g>"


def text(
    line: str, x: float, y: float, kind: Type, fill: str, anchor: str = "middle"
) -> str:
    return rich(runs=[Run(words=line, fill=fill)], x=x, y=y, kind=kind, anchor=anchor)


def disc(x: float, y: float, radius: float, fill: str, opacity: float = 1) -> str:
    return (
        f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(radius)}"'
        f' fill="{fill}" opacity="{opacity:.2f}"/>'
    )


def metal(
    key: str, palette: Palette, start: tuple[float, float], end: tuple[float, float]
) -> str:
    """The grays of a metal over a headline, from `start` to `end` in the pixels of
    the picture: a line filled with url(#key) has them. One gradient for the lines of
    a headline, so that the light falls on them as on one piece."""
    stops: str = "".join(
        f'<stop offset="{offset:g}" stop-color="{colour}"/>'
        for offset, colour in palette.metal
    )
    return (
        f'<linearGradient id="{key}" gradientUnits="userSpaceOnUse"'
        f' x1="{number(start[0])}" y1="{number(start[1])}"'
        f' x2="{number(end[0])}" y2="{number(end[1])}">{stops}</linearGradient>'
    )


def card(width: float, height: float, radius: float, palette: Palette) -> str:
    """The card a picture is drawn on: its own background, whatever the page."""
    return (
        f'<rect x="0" y="0" width="{number(width)}" height="{number(height)}"'
        f' rx="{number(radius)}" fill="{palette.canvas}"/>'
    )


def document(
    width: float,
    height: float,
    label: str,
    body: Iterable[str],
    shown_width: float | None = None,
) -> str:
    """The SVG of a picture. `label` is what a screen reader says in its place.

    A picture is shown at its own size, or at `shown_width` pixels: its shapes are
    then drawn larger, in the same proportions.
    """
    scale: float = (shown_width or width) / width
    opening: str = (
        f'<svg xmlns="http://www.w3.org/2000/svg"'
        f' viewBox="0 0 {number(width)} {number(height)}"'
        f' width="{number(width * scale)}" height="{number(height * scale)}"'
        ' role="img">'
    )
    return "\n".join(
        [
            opening,
            f"<title>{escape(label)}</title>",
            f'<g font-family="{FONTS}">',
            *body,
            "</g>",
            "</svg>",
            "",
        ]
    )
