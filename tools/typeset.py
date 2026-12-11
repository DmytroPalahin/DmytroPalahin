"""The width of a text and the breaking of a line, known without a browser.

A picture of the profile draws a capsule around a word and breaks a row where the
next capsule no longer fits: it needs the width of a text before a browser draws
it. advances.json holds the width of each character, measured once in the system
font of a Mac (SF Pro, medium, 100 pixels), and `width_of` adds them up.

The fonts of a reader differ from the measured one. A picture therefore gives each
line the width computed here (`textLength`, as the badges of shields.io do): the
browser spreads the letters over it, and the layout is the same on every system.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

TABLE: Path = Path(__file__).with_name("advances.json")
# a character the table does not have counts as a capital: on the wide side
UNKNOWN = 650
# the system font is drawn wider at a small size and at a heavy weight than the
# table says: these two figures bring the sum within 3 % of the width measured from
# 13 to 66 pixels, from regular to semibold
OPTICAL = 1.2
HEAVIER = 0.0002
MEASURED_WEIGHT = 500


@dataclass(frozen=True)
class Type:
    """A kind of line: the size and the weight of its letters."""

    size: float
    weight: int
    # between two letters, as a part of the size: negative for a tight title
    tracking: float = 0


def load_advances(path: Path = TABLE) -> dict[str, int]:
    """The width of each character, in thousandths of the size of the type."""
    with path.open(encoding="utf-8") as file:
        groups: dict[str, str] = json.load(file)
    return {
        character: int(width)
        for width, characters in groups.items()
        for character in characters
    }


ADVANCES: dict[str, int] = load_advances()


def width_of(line: str, kind: Type) -> float:
    """The width of a line in pixels, as the system font of a Mac draws it."""
    units: int = sum(ADVANCES.get(character, UNKNOWN) for character in line)
    weight: float = 1 + (kind.weight - MEASURED_WEIGHT) * HEAVIER
    drawn: float = units / 1000 * (kind.size + OPTICAL) * weight
    return drawn + kind.tracking * kind.size * len(line)


def rows_of(widths: Sequence[float], gap: float, room: float) -> list[list[int]]:
    """The positions of the items of each row: a row takes items while they fit.

    An item wider than the room has a row of its own, and overflows it.
    """
    rows: list[list[int]] = []
    used: float = 0
    for position, width in enumerate(widths):
        if rows and used + gap + width <= room:
            rows[-1].append(position)
            used += gap + width
        else:
            rows.append([position])
            used = width
    return rows


def balanced(widths: Sequence[float], gap: float, room: float) -> list[list[int]]:
    """As `rows_of`, with rows of about one width: no last row of a single item.

    The rows are the ones of the narrowest room that needs no more of them.
    """
    count: int = len(rows_of(widths=widths, gap=gap, room=room))
    low: float = max(widths, default=0)
    high: float = max(room, low)
    for _ in range(24):
        middle: float = (low + high) / 2
        if len(rows_of(widths=widths, gap=gap, room=middle)) > count:
            low = middle
        else:
            high = middle
    return rows_of(widths=widths, gap=gap, room=high)


def joined(items: Sequence[str], separator: str, kind: Type, room: float) -> list[str]:
    """Items written on as few lines as the room allows, with a separator between."""
    rows: list[list[int]] = rows_of(
        widths=[width_of(line=item, kind=kind) for item in items],
        gap=width_of(line=separator, kind=kind),
        room=room,
    )
    return [separator.join(items[position] for position in row) for row in rows]


def wrapped(sentence: str, kind: Type, room: float) -> list[str]:
    """A sentence broken between words into lines that fit the room."""
    return joined(items=sentence.split(), separator=" ", kind=kind, room=room)
