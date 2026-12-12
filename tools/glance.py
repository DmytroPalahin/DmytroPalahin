"""The picture at a glance: who I am, in one paragraph of large type.

A product page says what a product is in a paragraph whose words that matter are
bright, the others gray: it is read in two seconds by its bright words, in ten in
full. The sentence of a language marks its bright words between two asterisks.
The lines have about one width, and each one is in the middle of the card.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby
import re
from typing import TYPE_CHECKING, Any

from tools.draw import PALETTES, Run, card, document, rich
from tools.typeset import Type, balanced, width_of

if TYPE_CHECKING:
    from tools.content import Profile
    from tools.draw import Palette

KIND = "glance"
# what a sentence writes before and after its bright words
MARK = "*"
# a mark inside a word: a letter on each of its sides
GLUED: re.Pattern[str] = re.compile(r"[^\s*]\*[^\s*]")


@dataclass(frozen=True)
class Shape:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    radius: int
    # the room that stays free on each side of the widest line
    margin: int
    kind: Type
    # from the top of the card to the first baseline, between two baselines, and
    # under the last one
    top: int
    leading: int
    bottom: int

    @property
    def room(self) -> int:
        return self.width - 2 * self.margin


SHAPES: dict[str, Shape] = {
    "wide": Shape(
        width=880,
        radius=28,
        margin=56,
        kind=Type(size=27, weight=600, tracking=-0.012),
        top=78,
        leading=37,
        bottom=58,
    ),
    "narrow": Shape(
        width=360,
        radius=22,
        margin=22,
        kind=Type(size=19, weight=600, tracking=-0.01),
        top=52,
        leading=27,
        bottom=38,
    ),
}


@dataclass(frozen=True)
class Word:
    letters: str
    bright: bool


def words_of(statement: str) -> list[Word]:
    """The words of a statement, in their order: the ones between two marks are
    bright."""
    return [
        Word(letters=letters, bright=position % 2 == 1)
        for position, part in enumerate(statement.split(MARK))
        for letters in part.split()
    ]


def label_of(entries: dict[str, Any]) -> str:
    """What a screen reader says in place of the picture: the statement, without
    its marks."""
    return " ".join(word.letters for word in words_of(statement=entries["statement"]))


def lines_of(entries: dict[str, Any], shape: Shape) -> list[list[Word]]:
    """The statement broken into lines of about one width: no last word alone."""
    words: list[Word] = words_of(statement=entries["statement"])
    rows: list[list[int]] = balanced(
        widths=[width_of(line=word.letters, kind=shape.kind) for word in words],
        gap=width_of(line=" ", kind=shape.kind),
        room=shape.room,
    )
    return [[words[position] for position in row] for row in rows]


def size_of(entries: dict[str, Any], layout: str) -> tuple[int, int]:
    """The width and the height of a picture, in pixels."""
    shape: Shape = SHAPES[layout]
    lines: int = len(lines_of(entries=entries, shape=shape))
    return shape.width, shape.top + (lines - 1) * shape.leading + shape.bottom


def problems(code: str, profile: Profile, entries: dict[str, Any]) -> list[str]:  # noqa: ARG001
    """A mark that nothing closes, and the words too wide for a line; empty when
    the statement can be drawn. The build gives every picture the profile: this
    one reads its sentence alone."""
    name: str = f"{code}.toml: [glance] statement"
    statement: str = entries["statement"]
    if statement.count(MARK) % 2:
        return [f"{name}: a '{MARK}' opens bright words that no '{MARK}' closes"]
    if GLUED.search(statement):
        # the picture would write the two halves of the word apart
        return [f"{name}: a '{MARK}' is inside a word, put it before or after"]
    return [
        f"{name}: '{word.letters}' needs"
        f" {width_of(line=word.letters, kind=shape.kind):.0f} pixels,"
        f" a line of the {layout} picture has {shape.room}"
        for layout, shape in SHAPES.items()
        for word in words_of(statement=statement)
        if width_of(line=word.letters, kind=shape.kind) > shape.room
    ]


def runs_of(line: list[Word], palette: Palette) -> list[Run]:
    """A line as its colours: the words that follow one another in one light are
    written together."""
    runs: list[Run] = []
    for bright, words in groupby(line, key=lambda word: word.bright):
        together: str = " ".join(word.letters for word in words)
        runs.append(
            Run(
                # the space between two colours is the room before the second one
                words=f" {together}" if runs else together,
                fill=palette.ink if bright else palette.faint,
            )
        )
    return runs


def render(profile: Profile, entries: dict[str, Any], theme: str, layout: str) -> str:  # noqa: ARG001
    """The SVG of one picture."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    width, height = size_of(entries=entries, layout=layout)
    body: list[str] = [
        card(width=width, height=height, radius=shape.radius, palette=palette)
    ]
    body.extend(
        rich(
            runs=runs_of(line=line, palette=palette),
            x=width / 2,
            y=shape.top + number * shape.leading,
            kind=shape.kind,
            anchor="middle",
        )
        for number, line in enumerate(lines_of(entries=entries, shape=shape))
    )
    return document(width=width, height=height, label=label_of(entries), body=body)
