"""The picture at a glance: what I build in one sentence, then a few facts.

The sentence is the large type of the block. Under a hairline, the facts a reader
looks for: where I am, how I work, the degree, the languages. Each one has a place
of its own, a name in small gray type above its words in ink: a reader finds one
without reading the others. profile.toml lists the facts, a language words them.

On a computer the facts are a row: a column per fact, as wide as its words, and
the same room between two columns. A language gives the words of a fact line by
line, as that row shows them. On a phone the facts are one under the other, and
each one takes as few lines as its words need.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from tools.draw import PALETTES, card, document, text
from tools.typeset import Type, balanced, width_of, wrapped

if TYPE_CHECKING:
    from tools.content import Profile
    from tools.draw import Palette

KIND = "glance"
# the entries of [glance] in the file of a language: the sentence, and in the table
# of a fact its name and its words
STATEMENT = "statement"
LABEL = "label"
LINES = "lines"


@dataclass(frozen=True)
class Shape:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    radius: int
    # inside the card, on each side
    pad: int
    statement: Type
    # from the top of the card to the first baseline of the sentence, and between
    # two of its baselines
    top: int
    leading: int
    # from the last baseline of the sentence to the hairline, and from the hairline
    # to the baseline of the name of a fact
    rule_drop: int
    label_drop: int
    label: Type
    value: Type
    # from the baseline of a name to the first line of its words, and between two
    # of these lines
    value_drop: int
    value_leading: int
    # the facts side by side, or one under the other
    row: bool
    # in a row, the least room between two facts
    gap: int
    # one under the other, from the last line of a fact to the name of the next
    fact_drop: int
    # under the last line of the card
    bottom: int

    @property
    def room(self) -> int:
        return self.width - 2 * self.pad


SHAPES: dict[str, Shape] = {
    "wide": Shape(
        width=880,
        radius=28,
        pad=56,
        statement=Type(size=32, weight=600, tracking=-0.02),
        top=94,
        leading=40,
        rule_drop=38,
        label_drop=36,
        label=Type(size=13, weight=500),
        value=Type(size=16, weight=500, tracking=-0.005),
        value_drop=26,
        value_leading=22,
        row=True,
        gap=40,
        fact_drop=0,
        bottom=50,
    ),
    "narrow": Shape(
        width=360,
        radius=22,
        pad=22,
        statement=Type(size=22, weight=600, tracking=-0.015),
        top=56,
        leading=28,
        rule_drop=28,
        label_drop=32,
        label=Type(size=12.5, weight=500),
        value=Type(size=14.5, weight=500, tracking=-0.005),
        value_drop=22,
        value_leading=20,
        row=False,
        gap=0,
        fact_drop=32,
        bottom=38,
    ),
}


@dataclass(frozen=True)
class Fact:
    """A fact as a picture draws it: its name, and its words in lines."""

    label: str
    lines: tuple[str, ...]

    def width(self, shape: Shape) -> float:
        """The width of its column: the one of its widest line, or of its name."""
        return max(
            width_of(line=self.label, kind=shape.label),
            *(width_of(line=line, kind=shape.value) for line in self.lines),
        )


@dataclass(frozen=True)
class Plan:
    """Where the lines of a picture are, once they are broken."""

    sentence: tuple[str, ...]
    rule_y: int
    facts: tuple[Fact, ...]
    # for each fact, its left edge and the baseline of its name
    places: tuple[tuple[float, int], ...]
    height: int


def sentence_of(entries: dict[str, Any], shape: Shape) -> list[str]:
    """The sentence broken into lines of about one width: no last word alone."""
    words: list[str] = entries[STATEMENT].split()
    rows: list[list[int]] = balanced(
        widths=[width_of(line=word, kind=shape.statement) for word in words],
        gap=width_of(line=" ", kind=shape.statement),
        room=shape.room,
    )
    return [" ".join(words[position] for position in row) for row in rows]


def facts_of(profile: Profile, entries: dict[str, Any], shape: Shape) -> list[Fact]:
    """The facts, in the order of profile.toml. In a row a fact has the lines its
    language gives it; alone on its row, as few lines as its words need."""
    facts: list[Fact] = []
    for key in profile.glance:
        lines: list[str] = entries[key][LINES]
        if not shape.row:
            lines = wrapped(sentence=" ".join(lines), kind=shape.value, room=shape.room)
        facts.append(Fact(label=entries[key][LABEL], lines=tuple(lines)))
    return facts


def plan_of(profile: Profile, entries: dict[str, Any], layout: str) -> Plan:
    shape: Shape = SHAPES[layout]
    sentence: list[str] = sentence_of(entries=entries, shape=shape)
    facts: list[Fact] = facts_of(profile=profile, entries=entries, shape=shape)
    rule_y: int = shape.top + (len(sentence) - 1) * shape.leading + shape.rule_drop
    name_y: int = rule_y + shape.label_drop
    places: list[tuple[float, int]] = []
    if shape.row:
        # the room the words leave is shared between the columns: the first fact
        # begins where the sentence does, the last one ends where the hairline does
        widths: list[float] = [fact.width(shape) for fact in facts]
        between: float = (shape.room - sum(widths)) / max(len(facts) - 1, 1)
        left: float = shape.pad
        for width in widths:
            places.append((left, name_y))
            left += width + between
        rows: int = max(len(fact.lines) for fact in facts)
        last: int = name_y + shape.value_drop + (rows - 1) * shape.value_leading
    else:
        last = name_y
        for fact in facts:
            places.append((shape.pad, name_y))
            last = name_y + shape.value_drop
            last += (len(fact.lines) - 1) * shape.value_leading
            name_y = last + shape.fact_drop
    return Plan(
        sentence=tuple(sentence),
        rule_y=rule_y,
        facts=tuple(facts),
        places=tuple(places),
        height=last + shape.bottom,
    )


def size_of(profile: Profile, entries: dict[str, Any], layout: str) -> tuple[int, int]:
    """The width and the height of a picture, in pixels."""
    plan: Plan = plan_of(profile=profile, entries=entries, layout=layout)
    return SHAPES[layout].width, plan.height


def label_of(profile: Profile, entries: dict[str, Any]) -> str:
    """What a screen reader says in place of the picture: the sentence, then each
    fact after its name."""
    sentences: list[str] = [
        entries[STATEMENT],
        *(
            f"{entries[key][LABEL]}: {' '.join(entries[key][LINES])}"
            for key in profile.glance
        ),
    ]
    return ". ".join(sentences) + "."


def shape_problems(name: str, profile: Profile, entries: dict[str, Any]) -> list[str]:
    """The facts that are not a name and its lines."""
    return [
        f"{name} {key}: a fact is a '{LABEL}' and its '{LINES}', one at least"
        for key in profile.glance
        if not (
            isinstance(entries[key], dict)
            and isinstance(entries[key].get(LABEL), str)
            and isinstance(entries[key].get(LINES), list)
            and entries[key][LINES]
        )
    ]


def problems(code: str, profile: Profile, entries: dict[str, Any]) -> list[str]:
    """A fact without its words, and what is too wide for its picture; empty when
    the block can be drawn."""
    name: str = f"{code}.toml: [glance]"
    found: list[str] = shape_problems(name=name, profile=profile, entries=entries)
    if found:
        # a picture is measured from facts that are all there
        return found
    for layout, shape in SHAPES.items():
        facts: list[Fact] = facts_of(profile=profile, entries=entries, shape=shape)
        words: list[tuple[str, Type]] = [
            *((word, shape.statement) for word in entries[STATEMENT].split()),
            *((fact.label, shape.label) for fact in facts),
        ]
        if shape.row:
            needed: float = sum(fact.width(shape) for fact in facts)
            needed += shape.gap * (len(facts) - 1)
            if needed > shape.room:
                found.append(
                    f"{name}: the facts need {needed:.0f} pixels side by side,"
                    f" the {layout} picture has {shape.room}"
                )
        else:
            # one under the other, a fact is broken between its words
            words.extend(
                (word, shape.value)
                for key in profile.glance
                for line in entries[key][LINES]
                for word in line.split()
            )
        found.extend(
            f"{name}: '{word}' needs {width_of(line=word, kind=kind):.0f} pixels,"
            f" a line of the {layout} picture has {shape.room}"
            for word, kind in words
            if width_of(line=word, kind=kind) > shape.room
        )
    return found


def fact(
    entry: Fact, place: tuple[float, int], shape: Shape, palette: Palette
) -> list[str]:
    """A fact: its name in gray, then its words in ink under it."""
    left, name_y = place
    return [
        text(
            line=entry.label,
            x=left,
            y=name_y,
            kind=shape.label,
            fill=palette.muted,
            anchor="start",
        ),
        *(
            text(
                line=line,
                x=left,
                y=name_y + shape.value_drop + number * shape.value_leading,
                kind=shape.value,
                fill=palette.ink,
                anchor="start",
            )
            for number, line in enumerate(entry.lines)
        ),
    ]


def render(profile: Profile, entries: dict[str, Any], theme: str, layout: str) -> str:
    """The SVG of one picture."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    plan: Plan = plan_of(profile=profile, entries=entries, layout=layout)
    # the hairline between the sentence and the facts, as wide as the room
    rule: str = (
        f'<line x1="{shape.pad}" y1="{plan.rule_y}" x2="{shape.width - shape.pad}"'
        f' y2="{plan.rule_y}" stroke="{palette.hairline}"/>'
    )
    body: list[str] = [
        card(
            width=shape.width, height=plan.height, radius=shape.radius, palette=palette
        ),
        *(
            text(
                line=line,
                x=shape.pad,
                y=shape.top + number * shape.leading,
                kind=shape.statement,
                fill=palette.ink,
                anchor="start",
            )
            for number, line in enumerate(plan.sentence)
        ),
        rule,
    ]
    for entry, place in zip(plan.facts, plan.places, strict=True):
        body.extend(fact(entry=entry, place=place, shape=shape, palette=palette))
    return document(
        width=shape.width,
        height=plan.height,
        label=label_of(profile=profile, entries=entries),
        body=body,
    )
