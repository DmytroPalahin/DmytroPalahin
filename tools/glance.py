"""The picture of the figures: a few facts about me, each on its own tile.

A figure in large type and a short line under it, as a product page gives its
numbers. The wide picture has the tiles side by side, the narrow one two per row.
The tiles have one height: the one of the longest line.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from tools.draw import PALETTES, Glow, card, document, text
from tools.typeset import Type, width_of, wrapped

if TYPE_CHECKING:
    from tools.content import Profile
    from tools.draw import Palette

KIND = "glance"


@dataclass(frozen=True)
class Shape:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    # the tiles of a row, and the room between two tiles
    columns: int
    gap: int
    radius: int
    # inside a tile, on each side of its lines
    pad: int
    figure: Type
    # from the top of a tile to the baseline of the figure, then to the first
    # baseline of the line under it, then between two baselines
    figure_drop: int
    caption: Type
    caption_drop: int
    caption_leading: int
    bottom: int
    glow: Glow

    @property
    def tile(self) -> float:
        """The width of a tile."""
        return (self.width - self.gap * (self.columns - 1)) / self.columns

    @property
    def room(self) -> float:
        return self.tile - 2 * self.pad


SHAPES: dict[str, Shape] = {
    "wide": Shape(
        width=880,
        columns=4,
        gap=16,
        radius=22,
        pad=22,
        figure=Type(size=34, weight=600, tracking=-0.02),
        figure_drop=58,
        caption=Type(size=13.5, weight=400),
        caption_drop=28,
        caption_leading=19,
        bottom=26,
        glow=Glow(left=0, below=20, radius=150, colour=0, strength=0.7),
    ),
    "narrow": Shape(
        width=360,
        columns=2,
        gap=12,
        radius=18,
        pad=16,
        figure=Type(size=27, weight=600, tracking=-0.02),
        figure_drop=46,
        caption=Type(size=12.5, weight=400),
        caption_drop=24,
        caption_leading=17,
        bottom=20,
        glow=Glow(left=0, below=20, radius=130, colour=0, strength=0.7),
    ),
}


def captions_of(
    profile: Profile, entries: dict[str, Any], shape: Shape
) -> list[list[str]]:
    """The line under each figure, broken to the width of a tile."""
    return [
        wrapped(sentence=entries[key]["caption"], kind=shape.caption, room=shape.room)
        for key in profile.highlights
    ]


def tile_height(captions: list[list[str]], shape: Shape) -> int:
    lines: int = max(len(caption) for caption in captions)
    return (
        shape.figure_drop
        + shape.caption_drop
        + (lines - 1) * shape.caption_leading
        + shape.bottom
    )


def size_of(profile: Profile, entries: dict[str, Any], layout: str) -> tuple[int, int]:
    """The width and the height of a picture, in pixels."""
    shape: Shape = SHAPES[layout]
    height: int = tile_height(
        captions=captions_of(profile=profile, entries=entries, shape=shape),
        shape=shape,
    )
    rows: int = -(-len(profile.highlights) // shape.columns)
    return shape.width, rows * (height + shape.gap) - shape.gap


def label_of(profile: Profile, entries: dict[str, Any]) -> str:
    """What a screen reader says in place of the picture."""
    return " ".join(
        f"{entries[key]['figure']}: {entries[key]['caption']}."
        for key in profile.highlights
    )


def problems(code: str, profile: Profile, entries: dict[str, Any]) -> list[str]:
    """The figures and the words too wide for a tile; empty when each one fits."""
    found: list[str] = []
    for layout, shape in SHAPES.items():
        for key in profile.highlights:
            lines: list[tuple[str, Type]] = [
                (entries[key]["figure"], shape.figure),
                *((word, shape.caption) for word in entries[key]["caption"].split()),
            ]
            found.extend(
                f"{code}.toml: [highlights] {key}: '{line}' needs"
                f" {width_of(line=line, kind=kind):.0f} pixels, a tile of the"
                f" {layout} picture has {shape.room:.0f}"
                for line, kind in lines
                if width_of(line=line, kind=kind) > shape.room
            )
    return found


def render(profile: Profile, entries: dict[str, Any], theme: str, layout: str) -> str:
    """The SVG of one picture."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    captions: list[list[str]] = captions_of(
        profile=profile, entries=entries, shape=shape
    )
    height: int = tile_height(captions=captions, shape=shape)
    body: list[str] = []
    for position, key in enumerate(profile.highlights):
        left: float = (position % shape.columns) * (shape.tile + shape.gap)
        top: int = (position // shape.columns) * (height + shape.gap)
        body.extend(
            card(
                x=left,
                y=top,
                width=shape.tile,
                height=height,
                radius=shape.radius,
                palette=palette,
                glows=(shape.glow,),
                key=f"tile-{position}",
            )
        )
        body.append(
            text(
                line=entries[key]["figure"],
                x=left + shape.pad,
                y=top + shape.figure_drop,
                kind=shape.figure,
                fill=palette.ink,
                anchor="start",
            )
        )
        body.extend(
            text(
                line=line,
                x=left + shape.pad,
                y=top
                + shape.figure_drop
                + shape.caption_drop
                + number * shape.caption_leading,
                kind=shape.caption,
                fill=palette.muted,
                anchor="start",
            )
            for number, line in enumerate(captions[position])
        )
    width, total = size_of(profile=profile, entries=entries, layout=layout)
    return document(
        width=width,
        height=total,
        label=label_of(profile=profile, entries=entries),
        body=body,
    )
