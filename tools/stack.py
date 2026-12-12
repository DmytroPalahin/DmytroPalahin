"""The picture of the stack: one card, an area per row, its technologies as text.

The page of a product gives its specifications this way: the name of an area on
the left, what it holds on the right as plain words, a hairline between two
areas. The narrow picture writes the name of an area above its technologies.

A name and its technologies have one ink: the technologies are what the block is
read for, and no gray makes them faint. A name is bold, what it holds is not.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from tools.draw import PALETTES, card, document, text
from tools.typeset import Type, joined, width_of, wrapped

if TYPE_CHECKING:
    from tools.content import Area, Profile
    from tools.draw import Palette

KIND = "stack"
# after each technology of an area but the last
COMMA = ","
# how far above the foot of its line a baseline is, as a part of the size of the type
DESCENT = 0.3


@dataclass(frozen=True)
class Shape:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    radius: int
    # inside the card, on each side and above the first area
    pad: int
    label: Type
    label_leading: int
    # the width of the column of the names; 0 writes a name above its technologies
    column: int
    # under a name written above its technologies
    label_gap: int
    items: Type
    leading: int
    # between two areas, with the hairline in the middle
    area_gap: int

    @property
    def room(self) -> int:
        """The width the technologies of an area have."""
        return self.width - 2 * self.pad - self.column

    @property
    def label_room(self) -> int:
        """The width the name of an area has."""
        return self.column - self.pad // 2 if self.column else self.room


SHAPES: dict[str, Shape] = {
    "wide": Shape(
        width=880,
        radius=28,
        pad=56,
        label=Type(size=17, weight=600, tracking=-0.01),
        # a name and the first technologies of its area stand on one baseline
        label_leading=24,
        column=264,
        label_gap=0,
        items=Type(size=16, weight=400),
        leading=24,
        area_gap=44,
    ),
    "narrow": Shape(
        width=360,
        radius=22,
        pad=22,
        label=Type(size=15, weight=600, tracking=-0.01),
        label_leading=20,
        column=0,
        label_gap=4,
        items=Type(size=14.5, weight=400),
        leading=22,
        area_gap=36,
    ),
}


@dataclass(frozen=True)
class Block:
    """An area as a picture draws it: its name and its technologies, in lines."""

    label: tuple[str, ...]
    lines: tuple[str, ...]

    def label_height(self, shape: Shape) -> int:
        return len(self.label) * shape.label_leading

    def items_top(self, shape: Shape) -> int:
        """From the top of the area to the top of its first line of technologies."""
        return 0 if shape.column else self.label_height(shape) + shape.label_gap

    def height(self, shape: Shape) -> int:
        items: int = self.items_top(shape) + len(self.lines) * shape.leading
        return max(items, self.label_height(shape) if shape.column else 0)


def listed(area: Area) -> list[str]:
    """The technologies of an area as a sentence lists them: a comma after each
    one but the last, so that a line broken after a comma is still one list."""
    return [*(item + COMMA for item in area.items[:-1]), *area.items[-1:]]


def block_of(area: Area, entries: dict[str, Any], shape: Shape) -> Block:
    return Block(
        label=tuple(
            wrapped(sentence=entries[area.key], kind=shape.label, room=shape.label_room)
        ),
        lines=tuple(
            joined(
                items=listed(area=area),
                separator=" ",
                kind=shape.items,
                room=shape.room,
            )
        ),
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
    """The technologies and the names too wide for the card; empty when each one
    fits."""
    found: list[str] = []
    for layout, shape in SHAPES.items():
        for area in profile.stack:
            found.extend(
                f"profile.toml: [[stack]] {area.key}: '{item}' needs"
                f" {width_of(line=item + COMMA, kind=shape.items):.0f} pixels, a line"
                f" of the {layout} picture has {shape.room}"
                for item in area.items
                if width_of(line=item + COMMA, kind=shape.items) > shape.room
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
    """An area: its name in bold, then its technologies in the same ink."""
    name: float = top + shape.label_leading - DESCENT * shape.label.size
    # beside its name, the first line of an area stands on the baseline of the name
    first: float = (
        name
        if shape.column
        else top + block.items_top(shape) + shape.leading - DESCENT * shape.items.size
    )
    return [
        *(
            text(
                line=line,
                x=shape.pad,
                y=name + number * shape.label_leading,
                kind=shape.label,
                fill=palette.ink,
                anchor="start",
            )
            for number, line in enumerate(block.label)
        ),
        *(
            text(
                line=line,
                x=shape.pad + shape.column,
                y=first + number * shape.leading,
                kind=shape.items,
                fill=palette.ink,
                anchor="start",
            )
            for number, line in enumerate(block.lines)
        ),
    ]


def render(profile: Profile, entries: dict[str, Any], theme: str, layout: str) -> str:
    """The SVG of one picture."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    blocks: list[Block] = blocks_of(profile=profile, entries=entries, shape=shape)
    height: int = height_of(blocks=blocks, shape=shape)
    body: list[str] = [
        card(width=shape.width, height=height, radius=shape.radius, palette=palette)
    ]
    top: int = shape.pad
    for number, block in enumerate(blocks):
        if number:
            line: float = top - shape.area_gap / 2
            body.append(
                f'<line x1="{shape.pad}" y1="{line:g}" x2="{shape.width - shape.pad}"'
                f' y2="{line:g}" stroke="{palette.hairline}"/>'
            )
        body.extend(area(block=block, shape=shape, palette=palette, top=top))
        top += block.height(shape) + shape.area_gap
    return document(
        width=shape.width,
        height=height,
        label=label_of(profile=profile, entries=entries),
        body=body,
    )
