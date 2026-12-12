"""The shapes the pictures of the profile are made of: a card, a capsule, a line.

The look is the one of a product page: a black or a light gray card, large type,
a headline in the grays of a metal, and the grays of Apple around it. GitHub
removes the styles of a README, so everything that has a shape on the page is a
picture drawn here.

A picture loads nothing: GitHub serves the SVG of a repository with a policy that
blocks web fonts, so the text is set in the fonts of the system. Each line has the
width `tools.typeset` computes: see that module.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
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
# where the baseline of a word is, under the middle of its capsule, as a part of the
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
    capsule: str
    capsule_opacity: float
    glows: tuple[str, str]
    glow_opacity: float
    # the dot of a status
    live: str
    # a second line of small type, under a muted one
    faint: str
    # a headline in the grays of a metal: where each gray is on its way across the
    # headline, from 0 to 1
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


# the grays of Apple; the lights of a corner are the ones of my LinkedIn banner
PALETTES: dict[str, Palette] = {
    "light": Palette(
        canvas="#f5f5f7",
        ink="#1d1d1f",
        muted="#6e6e73",
        hairline="#d2d2d7",
        capsule="#ffffff",
        capsule_opacity=0.65,
        glows=("#b9d0ff", "#dccbff"),
        glow_opacity=0.55,
        live="#34c759",
        faint="#6e6e73",
        metal=(
            (0, "#48484a"),
            (0.22, "#2c2c2e"),
            (0.48, "#000000"),
            (0.72, "#3a3a3c"),
            (1, "#636366"),
        ),
        beam="#1d1d1f",
        beam_opacity=0.45,
        accent="#0071e3",
        on_accent="#ffffff",
        link="#0066cc",
        page="#ffffff",
    ),
    "dark": Palette(
        canvas="#000000",
        ink="#f5f5f7",
        muted="#98989d",
        hairline="#3a3a3c",
        capsule="#1c1c1e",
        capsule_opacity=0.7,
        glows=("#2457d6", "#6d3fd9"),
        glow_opacity=0.42,
        live="#30d158",
        faint="#86868b",
        metal=(
            (0, "#8e8e93"),
            (0.22, "#d9d9de"),
            (0.48, "#ffffff"),
            (0.72, "#c9c9ce"),
            (1, "#77777c"),
        ),
        beam="#ffffff",
        beam_opacity=0.85,
        accent="#0071e3",
        on_accent="#ffffff",
        link="#2997ff",
        page="#0d1117",
    ),
}


@dataclass(frozen=True)
class Glow:
    """A soft disc of light behind the text, placed from the bottom right corner of
    its card: the banner has its light there."""

    # from the right edge to the centre, and from the bottom edge down to it
    left: float
    below: float
    radius: float
    # which of the two colours of the palette, and how much of its opacity
    colour: int
    strength: float = 1


@dataclass(frozen=True)
class Run:
    """A part of a line written in one colour."""

    words: str
    fill: str


@dataclass(frozen=True)
class Pill:
    """The capsules of a row: the type of their words, and their measures."""

    kind: Type
    height: int
    # inside a capsule on each side of its word, between two capsules, between two rows
    pad: int
    gap: int
    row_gap: int

    def width_of(self, word: str) -> int:
        return math.ceil(width_of(line=word, kind=self.kind)) + 2 * self.pad

    def row_width(self, words: Sequence[str]) -> int:
        return sum(self.width_of(word) for word in words) + self.gap * (len(words) - 1)

    def height_of(self, rows: int) -> int:
        return rows * (self.height + self.row_gap) - self.row_gap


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
    """The grays of a metal across a headline, from `start` to `end` in the pixels of
    the picture: a line filled with url(#key) has them. One gradient for the lines of
    a headline, so that the light crosses them as one piece."""
    stops: str = "".join(
        f'<stop offset="{offset:g}" stop-color="{colour}"/>'
        for offset, colour in palette.metal
    )
    return (
        f'<linearGradient id="{key}" gradientUnits="userSpaceOnUse"'
        f' x1="{number(start[0])}" y1="{number(start[1])}"'
        f' x2="{number(end[0])}" y2="{number(end[1])}">{stops}</linearGradient>'
    )


def capsule(x: float, y: float, width: float, height: float, palette: Palette) -> str:
    """A rounded box with a hairline. The line is drawn half a pixel inside the
    box, so that it stays whole."""
    return (
        f'<rect x="{number(x + 0.5)}" y="{number(y + 0.5)}"'
        f' width="{number(width - 1)}" height="{number(height - 1)}"'
        f' rx="{number((height - 1) / 2)}" fill="{palette.capsule}"'
        f' fill-opacity="{palette.capsule_opacity:g}" stroke="{palette.hairline}"/>'
    )


def pill_row(
    words: Sequence[str], pill: Pill, palette: Palette, x: float, y: float
) -> list[str]:
    """A row of capsules, from its left end."""
    shapes: list[str] = []
    for word in words:
        width: int = pill.width_of(word)
        shapes.append(
            capsule(x=x, y=y, width=width, height=pill.height, palette=palette)
        )
        shapes.append(
            text(
                line=word,
                x=x + width / 2,
                y=y + pill.height / 2 + BASELINE * pill.kind.size,
                kind=pill.kind,
                fill=palette.ink,
            )
        )
        x += width + pill.gap
    return shapes


def card(
    width: float,
    height: float,
    radius: float,
    palette: Palette,
    glows: Sequence[Glow] = (),
    x: float = 0,
    y: float = 0,
    key: str = "card",
) -> list[str]:
    """A card with its background, and its glows cut at its edge. `key` names the
    card inside its picture: two cards of one picture have two keys."""
    shape: str = (
        f'x="{number(x)}" y="{number(y)}" width="{number(width)}"'
        f' height="{number(height)}" rx="{number(radius)}"'
    )
    if not glows:
        return [f'<rect {shape} fill="{palette.canvas}"/>']
    gradients: list[str] = [
        f'<radialGradient id="{key}-glow-{colour}">'
        f'<stop offset="0" stop-color="{palette.glows[colour]}"/>'
        f'<stop offset="1" stop-color="{palette.glows[colour]}" stop-opacity="0"/>'
        "</radialGradient>"
        for colour in sorted({glow.colour for glow in glows})
    ]
    discs: list[str] = [
        disc(
            x=x + width - glow.left,
            y=y + height + glow.below,
            radius=glow.radius,
            fill=f"url(#{key}-glow-{glow.colour})",
            opacity=palette.glow_opacity * glow.strength,
        )
        for glow in glows
    ]
    return [
        "<defs>",
        *gradients,
        f'<clipPath id="{key}"><rect {shape}/></clipPath>',
        "</defs>",
        f'<rect {shape} fill="{palette.canvas}"/>',
        f'<g clip-path="url(#{key})">',
        *discs,
        "</g>",
    ]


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
