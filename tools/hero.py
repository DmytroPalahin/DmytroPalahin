"""The picture at the top of a README: the role, a title and a line of facts, as an SVG.

GitHub removes the styles of a README, so its only large type is a picture. Each
language has four of them: a light and a dark theme, each in a wide layout and in a
narrow one for a phone. The README chooses between them with <picture>; see
`tools.readme.picture`.

A picture carries its own background: on a client that ignores the theme of the
reader (the mobile applications of GitHub show the light picture on a dark page) the
text stays readable. It loads nothing: GitHub serves the SVG of a repository with a
policy that blocks web fonts, so the text is set in the fonts of the system, as the
page around it is.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from xml.sax.saxutils import escape

from tools import ASSETS

if TYPE_CHECKING:
    from pathlib import Path

    from tools.languages import Language

FOLDER: Path = ASSETS / "hero"
# the first theme and the first layout are the ones of the <img> of a README: what a
# client shows when it reads no <source>
THEMES: tuple[str, ...] = ("light", "dark")
LAYOUTS: tuple[str, ...] = ("wide", "narrow")
FONTS = (
    "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI Variable Display',"
    " 'Segoe UI', Roboto, 'Helvetica Neue', 'Noto Sans', Arial, sans-serif"
)
RADIUS = 20

# the width of a character, as a part of the size of the type: thin ones, wide ones,
# capitals and digits, Cyrillic small letters, then every other one. The fonts of FONTS
# differ from one system to the next, so the figures are on the wide side: a line that
# `problems` accepts fits in all of them
THIN: frozenset[str] = frozenset(" .,:;·'\u2019!|-()[]ijlItfr")
WIDE: frozenset[str] = frozenset("mwMW@—жшщюым")
# the Cyrillic block of Unicode
CYRILLIC: range = range(0x0400, 0x0500)
WIDTH_THIN = 0.36
WIDTH_WIDE = 0.92
WIDTH_CAPITAL = 0.72
WIDTH_CYRILLIC = 0.64
WIDTH_OTHER = 0.6


@dataclass(frozen=True)
class Palette:
    surface: str
    hairline: str
    ink: str
    muted: str


# the grays of the other repositories: the website of git-cheat-sheet, the previews
PALETTES: dict[str, Palette] = {
    "light": Palette(
        surface="#f5f5f7", hairline="#e8e8ed", ink="#1d1d1f", muted="#6e6e73"
    ),
    "dark": Palette(
        surface="#161617", hairline="#2c2c2e", ink="#f5f5f7", muted="#98989d"
    ),
}


@dataclass(frozen=True)
class Type:
    """A kind of line: its size, and the distance between two baselines."""

    size: int
    leading: int
    weight: int
    # between two letters, in pixels: tight for a title, open for a short label
    spacing: float


@dataclass(frozen=True)
class Layout:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    # the room that stays free on each side of the longest line
    margin: int
    # from the top to the first baseline, between the blocks, under the last baseline
    top: int
    gap_title: int
    gap_facts: int
    bottom: int
    eyebrow: Type
    title: Type
    facts: Type


# A README is about 850 pixels wide on a computer and 360 on a phone: at these widths
# a picture is shown at its own size, and its type keeps the sizes written here.
SHAPES: dict[str, Layout] = {
    "wide": Layout(
        width=880,
        margin=48,
        top=62,
        gap_title=58,
        gap_facts=44,
        bottom=52,
        eyebrow=Type(size=15, leading=20, weight=500, spacing=0.3),
        title=Type(size=40, leading=46, weight=600, spacing=-0.8),
        facts=Type(size=17, leading=24, weight=400, spacing=0),
    ),
    "narrow": Layout(
        width=360,
        margin=20,
        top=44,
        gap_title=40,
        gap_facts=32,
        bottom=38,
        eyebrow=Type(size=12, leading=16, weight=500, spacing=0.24),
        title=Type(size=27, leading=32, weight=600, spacing=-0.5),
        facts=Type(size=13, leading=19, weight=400, spacing=0),
    ),
}


def path_of(language: Language, theme: str, layout: str) -> Path:
    suffix: str = "" if layout == LAYOUTS[0] else f"-{layout}"
    return FOLDER / f"{language.code}-{theme}{suffix}.svg"


def lines_of(hero: dict[str, Any], layout: str) -> tuple[list[str], list[str]]:
    """The lines of the title and of the facts, as a layout breaks them."""
    if layout == "narrow":
        return list(hero["headline_mobile"]), list(hero["subline"])
    # the wide picture has the room to write the facts on one line
    return list(hero["headline"]), [" ".join(hero["subline"])]


def width_of(line: str, kind: Type) -> float:
    """The width of a line in pixels: an estimate, on the wide side."""
    total: float = 0
    for character in line:
        if character in THIN:
            total += WIDTH_THIN
        elif character in WIDE:
            total += WIDTH_WIDE
        elif character.isupper() or character.isdigit():
            total += WIDTH_CAPITAL
        elif ord(character) in CYRILLIC:
            total += WIDTH_CYRILLIC
        else:
            total += WIDTH_OTHER
    return total * kind.size + max(kind.spacing, 0) * len(line)


def problems(code: str, hero: dict[str, Any]) -> list[str]:
    """The lines too long for their picture; empty when each one fits."""
    found: list[str] = []
    for layout, shape in SHAPES.items():
        title, facts = lines_of(hero=hero, layout=layout)
        room: int = shape.width - 2 * shape.margin
        blocks: tuple[tuple[str, Type, list[str]], ...] = (
            ("eyebrow", shape.eyebrow, [hero["eyebrow"]]),
            ("headline", shape.title, title),
            ("subline", shape.facts, facts),
        )
        for name, kind, lines in blocks:
            found.extend(
                f"{code}.toml: [hero] {name}: '{line}' needs about"
                f" {width_of(line=line, kind=kind):.0f} pixels,"
                f" the {layout} picture has {room}"
                for line in lines
                if width_of(line=line, kind=kind) > room
            )
    return found


def text(line: str, y: int, kind: Type, fill: str, x: int) -> str:
    spacing: str = f' letter-spacing="{kind.spacing:g}"' if kind.spacing else ""
    return (
        f'        <text x="{x}" y="{y}" font-size="{kind.size}"'
        f' font-weight="{kind.weight}"{spacing} fill="{fill}">{escape(line)}</text>'
    )


def render(hero: dict[str, Any], theme: str, layout: str) -> str:
    """The SVG of one picture."""
    palette: Palette = PALETTES[theme]
    shape: Layout = SHAPES[layout]
    title, facts = lines_of(hero=hero, layout=layout)
    middle: int = shape.width // 2

    y: int = shape.top
    rows: list[str] = [
        text(
            line=hero["eyebrow"], y=y, kind=shape.eyebrow, fill=palette.muted, x=middle
        )
    ]
    for number, line in enumerate(title):
        y += shape.title.leading if number else shape.gap_title
        rows.append(text(line=line, y=y, kind=shape.title, fill=palette.ink, x=middle))
    for number, line in enumerate(facts):
        y += shape.facts.leading if number else shape.gap_facts
        rows.append(
            text(line=line, y=y, kind=shape.facts, fill=palette.muted, x=middle)
        )
    height: int = y + shape.bottom

    # the hairline is drawn half a pixel inside the edge, so that it stays whole
    frame: str = (
        f'    <rect x="0.5" y="0.5" width="{shape.width - 1}" height="{height - 1}"'
        f' rx="{RADIUS}" fill="{palette.surface}" stroke="{palette.hairline}"/>'
    )
    opening: str = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {shape.width} {height}"'
        f' width="{shape.width}" height="{height}" role="img">'
    )
    return "\n".join(
        [
            opening,
            f"    <title>{escape(hero['alt'])}</title>",
            frame,
            f'    <g font-family="{FONTS}" text-anchor="middle">',
            *rows,
            "    </g>",
            "</svg>",
            "",
        ]
    )
