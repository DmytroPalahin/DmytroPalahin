"""The picture of the stack: one card, an area per row, a capsule per technology.

The page of a product gives its specifications this way: the name of an area on
the left, what it holds on the right, a hairline between two areas. The narrow
picture writes the name of an area above its capsules.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from tools.draw import BASELINE, PALETTES, Glow, Pill, card, document, pill_row, text
from tools.typeset import Type, rows_of, width_of, wrapped

if TYPE_CHECKING:
    from tools.content import Area, Profile
    from tools.draw import Palette

KIND = "stack"


@dataclass(frozen=True)
class Shape:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    radius: int
    # inside the card, on each side and above the first area
    pad: int
    label: Type
    label_leading: int
    # the width of the column of the names; 0 writes a name above its capsules
    column: int
    # under a name written above its capsules
    label_gap: int
    pill: Pill
    # between two areas, with the hairline in the middle
    area_gap: int
    glows: tuple[Glow, ...]

    @property
    def room(self) -> int:
        """The width the capsules of an area have."""
        return self.width - 2 * self.pad - self.column

    @property
    def label_room(self) -> int:
        """The width the name of an area has."""
        return self.column - self.pad if self.column else self.room


SHAPES: dict[str, Shape] = {
    "wide": Shape(
        width=880,
        radius=28,
        pad=36,
        label=Type(size=14.5, weight=600),
        label_leading=19,
        column=196,
        label_gap=0,
        pill=Pill(kind=Type(size=14, weight=500), height=30, pad=13, gap=8, row_gap=8),
        area_gap=28,
        glows=(
            Glow(left=30, below=30, radius=330, colour=0, strength=0.8),
            Glow(left=250, below=110, radius=300, colour=1, strength=0.6),
        ),
    ),
    "narrow": Shape(
        width=360,
        radius=22,
        pad=20,
        label=Type(size=13, weight=600),
        label_leading=17,
        column=0,
        label_gap=10,
        pill=Pill(
            kind=Type(size=12.5, weight=500), height=26, pad=10, gap=6, row_gap=6
        ),
        area_gap=24,
        glows=(
            Glow(left=10, below=20, radius=230, colour=0, strength=0.8),
            Glow(left=150, below=80, radius=210, colour=1, strength=0.6),
        ),
    ),
}


@dataclass(frozen=True)
class Block:
    """An area as a picture draws it: its name and its capsules, broken in lines."""

    label: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]

    def label_height(self, shape: Shape) -> int:
        return len(self.label) * shape.label_leading

    def pills_top(self, shape: Shape) -> int:
        """From the top of the area to its first row of capsules."""
        return 0 if shape.column else self.label_height(shape) + shape.label_gap

    def height(self, shape: Shape) -> int:
        pills: int = self.pills_top(shape) + shape.pill.height_of(rows=len(self.rows))
        return max(pills, self.label_height(shape) if shape.column else 0)


def block_of(area: Area, entries: dict[str, Any], shape: Shape) -> Block:
    rows: list[list[int]] = rows_of(
        widths=[shape.pill.width_of(item) for item in area.items],
        gap=shape.pill.gap,
        room=shape.room,
    )
    return Block(
        label=tuple(
            wrapped(sentence=entries[area.key], kind=shape.label, room=shape.label_room)
        ),
        rows=tuple(tuple(area.items[position] for position in row) for row in rows),
    )


def blocks_of(profile: Profile, entries: dict[str, Any], shape: Shape) -> list[Block]:
    return [block_of(area=area, entries=entries, shape=shape) for area in profile.stack]


def height_of(blocks: list[Block], shape: Shape) -> int:
    areas: int = sum(block.height(shape) for block in blocks)
    return 2 * shape.pad + areas + shape.area_gap * (len(blocks) - 1)


def size_of(profile: Profile, entries: dict[str, Any], layout: str) -> tuple[int, int]:
    """The width and the height of a picture, in pixels."""
    shape: Shape = SHAPES[layout]
    blocks: list[Block] = blocks_of(profile=profile, entries=entries, shape=shape)
    return shape.width, height_of(blocks=blocks, shape=shape)


def label_of(profile: Profile, entries: dict[str, Any]) -> str:
    """What a screen reader says in place of the picture: every technology."""
    return " ".join(
        f"{entries[area.key]}: {', '.join(area.items)}." for area in profile.stack
    )


def problems(code: str, profile: Profile, entries: dict[str, Any]) -> list[str]:
    """The capsules and the names too wide for the card; empty when each one fits."""
    found: list[str] = []
    for layout, shape in SHAPES.items():
        for area in profile.stack:
            found.extend(
                f"profile.toml: [[stack]] {area.key}: the capsule '{item}' needs"
                f" {shape.pill.width_of(item)} pixels, the {layout} picture has"
                f" {shape.room}"
                for item in area.items
                if shape.pill.width_of(item) > shape.room
            )
            found.extend(
                f"{code}.toml: [stack] {area.key}: '{word}' needs"
                f" {width_of(line=word, kind=shape.label):.0f} pixels, the name of"
                f" an area has {shape.label_room} in the {layout} picture"
                for word in entries[area.key].split()
                if width_of(line=word, kind=shape.label) > shape.label_room
            )
    return found


def area(block: Block, shape: Shape, palette: Palette, top: int) -> list[str]:
    """An area: its name, then its rows of capsules."""
    pill: Pill = shape.pill
    # the first line of the name stands on the baseline of the first capsules
    first: float = (
        top + pill.height / 2 + BASELINE * shape.label.size
        if shape.column
        else top + shape.label_leading - 0.3 * shape.label.size
    )
    shapes: list[str] = [
        text(
            line=line,
            x=shape.pad,
            y=first + number * shape.label_leading,
            kind=shape.label,
            fill=palette.ink,
            anchor="start",
        )
        for number, line in enumerate(block.label)
    ]
    for number, row in enumerate(block.rows):
        shapes.extend(
            pill_row(
                words=row,
                pill=pill,
                palette=palette,
                x=shape.pad + shape.column,
                y=top + block.pills_top(shape) + number * (pill.height + pill.row_gap),
            )
        )
    return shapes


def render(profile: Profile, entries: dict[str, Any], theme: str, layout: str) -> str:
    """The SVG of one picture."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    blocks: list[Block] = blocks_of(profile=profile, entries=entries, shape=shape)
    height: int = height_of(blocks=blocks, shape=shape)
    body: list[str] = card(
        width=shape.width,
        height=height,
        radius=shape.radius,
        palette=palette,
        glows=shape.glows,
    )
    top: int = shape.pad
    for number, block in enumerate(blocks):
        if number:
            line: float = top - shape.area_gap / 2
            body.append(
                f'<line x1="{shape.pad}" y1="{line:g}" x2="{shape.width - shape.pad}"'
                f' y2="{line:g}" stroke="{palette.hairline}" stroke-opacity="0.7"/>'
            )
        body.extend(area(block=block, shape=shape, palette=palette, top=top))
        top += block.height(shape) + shape.area_gap
    return document(
        width=shape.width,
        height=height,
        label=label_of(profile=profile, entries=entries),
        body=body,
    )
