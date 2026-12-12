"""The picture at the top of a README: who I am, as my banner says it.

A status in a capsule, the name, the roles, the skills as capsules, a line of
facts: the composition of the social preview of cv-latex. Each language has four
pictures: a light and a dark theme, each in a wide layout and in a narrow one for
a phone. The README chooses between them with <picture>; see `tools.readme`.

The wide picture is twice as wide as it is high: drawn without its rounded
corners, it is the social preview of the repository; see `tools.social`.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import TYPE_CHECKING, Any

from tools.draw import (
    BASELINE,
    PALETTES,
    Glow,
    Pill,
    Run,
    capsule,
    card,
    disc,
    document,
    pill_row,
    rich,
    text,
)
from tools.typeset import Type, balanced, joined, width_of

if TYPE_CHECKING:
    from tools.content import Profile
    from tools.draw import Palette

KIND = "hero"
SEPARATOR = " · "


@dataclass(frozen=True)
class Shape:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    radius: int
    # the room that stays free on each side of the widest line
    margin: int
    # from the top to the capsule of the status
    top: int
    status: Type
    status_height: int
    name: Type
    # from the capsule of the status to the baseline of the name, then from one
    # baseline to the next
    name_drop: int
    roles: Type
    roles_drop: int
    pill: Pill
    # from the baseline of the roles to the first row of capsules
    pills_drop: int
    facts: Type
    # from the last row to the first baseline of the facts, then between two of them
    facts_drop: int
    facts_leading: int
    bottom: int
    glows: tuple[Glow, ...]


# A README is about 850 pixels wide on a computer and 360 on a phone: at these widths
# a picture is shown at its own size, and its type keeps the sizes written here.
SHAPES: dict[str, Shape] = {
    "wide": Shape(
        width=880,
        radius=28,
        margin=56,
        top=58,
        status=Type(size=14.5, weight=500),
        status_height=30,
        # the name is a title, not a poster: the roles under it say what to remember
        name=Type(size=48, weight=600, tracking=-0.02),
        name_drop=72,
        roles=Type(size=28, weight=600, tracking=-0.01),
        roles_drop=46,
        pill=Pill(
            kind=Type(size=15.5, weight=500), height=32, pad=15, gap=9, row_gap=8
        ),
        pills_drop=48,
        facts=Type(size=15, weight=400),
        facts_drop=50,
        facts_leading=22,
        bottom=64,
        glows=(
            Glow(left=30, below=30, radius=330, colour=0),
            Glow(left=250, below=110, radius=300, colour=1, strength=0.8),
        ),
    ),
    "narrow": Shape(
        width=360,
        radius=22,
        margin=20,
        top=34,
        status=Type(size=12.5, weight=500),
        status_height=26,
        name=Type(size=30, weight=600, tracking=-0.02),
        name_drop=46,
        roles=Type(size=16, weight=600),
        roles_drop=29,
        pill=Pill(kind=Type(size=13, weight=500), height=27, pad=12, gap=7, row_gap=7),
        pills_drop=28,
        facts=Type(size=12.5, weight=400),
        facts_drop=38,
        facts_leading=18,
        bottom=36,
        glows=(
            Glow(left=10, below=20, radius=230, colour=0),
            Glow(left=150, below=80, radius=210, colour=1, strength=0.8),
        ),
    ),
}


@dataclass(frozen=True)
class Plan:
    """Where the blocks of a picture are, once the rows are known."""

    rows: tuple[tuple[str, ...], ...]
    facts: tuple[str, ...]
    name_y: int
    roles_y: int
    pills_y: int
    facts_y: int
    height: int


def status_width(entries: dict[str, Any], shape: Shape) -> int:
    """The width of the capsule of the status: a dot, the status, the place."""
    words: str = entries["status"] + SEPARATOR + entries["place"]
    # the room of the dot and the two ends of the capsule follow its height
    return math.ceil(
        width_of(line=words, kind=shape.status) + 1.7 * shape.status_height
    )


def plan_of(profile: Profile, entries: dict[str, Any], layout: str) -> Plan:
    shape: Shape = SHAPES[layout]
    room: int = shape.width - 2 * shape.margin
    rows: list[list[int]] = balanced(
        widths=[shape.pill.width_of(word) for word in profile.pills],
        gap=shape.pill.gap,
        room=room,
    )
    facts: list[str] = joined(
        items=entries["facts"], separator=SEPARATOR, kind=shape.facts, room=room
    )
    name_y: int = shape.top + shape.status_height + shape.name_drop
    roles_y: int = name_y + shape.roles_drop
    pills_y: int = roles_y + shape.pills_drop
    facts_y: int = pills_y + shape.pill.height_of(rows=len(rows)) + shape.facts_drop
    return Plan(
        rows=tuple(tuple(profile.pills[position] for position in row) for row in rows),
        facts=tuple(facts),
        name_y=name_y,
        roles_y=roles_y,
        pills_y=pills_y,
        facts_y=facts_y,
        height=facts_y + (len(facts) - 1) * shape.facts_leading + shape.bottom,
    )


def size_of(profile: Profile, entries: dict[str, Any], layout: str) -> tuple[int, int]:
    """The width and the height of a picture, in pixels."""
    plan: Plan = plan_of(profile=profile, entries=entries, layout=layout)
    return SHAPES[layout].width, plan.height


def label_of(profile: Profile, entries: dict[str, Any]) -> str:
    """What a screen reader says in place of the picture: every word it shows."""
    sentences: list[str] = [
        profile.name,
        ", ".join(profile.roles),
        f"{entries['status']}, {entries['place']}",
        "; ".join(entries["facts"]),
        ", ".join(profile.pills),
    ]
    return ". ".join(sentences) + "."


def problems(code: str, profile: Profile, entries: dict[str, Any]) -> list[str]:
    """The lines too wide for their picture; empty when each one fits."""
    found: list[str] = []
    for layout, shape in SHAPES.items():
        room: int = shape.width - 2 * shape.margin
        lines: list[tuple[str, str, float]] = [
            ("the name", profile.name, width_of(line=profile.name, kind=shape.name)),
            (
                "the roles",
                SEPARATOR.join(profile.roles),
                width_of(line=SEPARATOR.join(profile.roles), kind=shape.roles),
            ),
            (
                f"{code}.toml: [hero] status and place",
                entries["status"] + SEPARATOR + entries["place"],
                status_width(entries=entries, shape=shape),
            ),
            *(
                (
                    f"{code}.toml: [hero] facts",
                    fact,
                    width_of(line=fact, kind=shape.facts),
                )
                for fact in entries["facts"]
            ),
            *(
                ("the capsule", word, shape.pill.width_of(word))
                for word in profile.pills
            ),
        ]
        found.extend(
            f"{name}: '{line}' needs {width:.0f} pixels,"
            f" the {layout} picture has {room}"
            for name, line, width in lines
            if width > room
        )
    return found


def status(entries: dict[str, Any], shape: Shape, palette: Palette) -> list[str]:
    """The capsule at the top: a green dot, the status, then the place in gray."""
    height: int = shape.status_height
    width: int = status_width(entries=entries, shape=shape)
    left: float = (shape.width - width) / 2
    middle: float = shape.top + height / 2
    dot: float = left + 0.6 * height
    return [
        capsule(x=left, y=shape.top, width=width, height=height, palette=palette),
        # the dot of a status that is live, in its halo
        disc(x=dot, y=middle, radius=0.27 * height, fill=palette.live, opacity=0.28),
        disc(x=dot, y=middle, radius=0.15 * height, fill=palette.live),
        rich(
            runs=[
                Run(words=entries["status"], fill=palette.ink),
                Run(words=SEPARATOR + entries["place"], fill=palette.muted),
            ],
            x=left + 1.1 * height,
            y=middle + BASELINE * shape.status.size,
            kind=shape.status,
            anchor="start",
        ),
    ]


def roles(profile: Profile, shape: Shape, palette: Palette, y: float) -> str:
    """The roles on one line, with a gray dot between two of them."""
    runs: list[Run] = []
    for role in profile.roles:
        if runs:
            runs.append(Run(words=SEPARATOR, fill=palette.muted))
        runs.append(Run(words=role, fill=palette.ink))
    return rich(runs=runs, x=shape.width / 2, y=y, kind=shape.roles, anchor="middle")


def pills(plan: Plan, shape: Shape, palette: Palette) -> list[str]:
    """The rows of capsules, each row in the middle of the picture."""
    pill: Pill = shape.pill
    shapes: list[str] = []
    for number, row in enumerate(plan.rows):
        shapes.extend(
            pill_row(
                words=row,
                pill=pill,
                palette=palette,
                x=(shape.width - pill.row_width(row)) // 2,
                y=plan.pills_y + number * (pill.height + pill.row_gap),
            )
        )
    return shapes


def render(
    profile: Profile,
    entries: dict[str, Any],
    theme: str,
    layout: str,
    *,
    square: bool = False,
    shown_width: int | None = None,
) -> str:
    """The SVG of one picture. The social preview fills a frame of its own size:
    `square` draws the picture without its rounded corners, `shown_width` at
    another width than its own."""
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    plan: Plan = plan_of(profile=profile, entries=entries, layout=layout)
    middle: float = shape.width / 2
    body: list[str] = [
        *card(
            width=shape.width,
            height=plan.height,
            radius=0 if square else shape.radius,
            palette=palette,
            glows=shape.glows,
        ),
        *status(entries=entries, shape=shape, palette=palette),
        text(
            line=profile.name,
            x=middle,
            y=plan.name_y,
            kind=shape.name,
            fill=palette.ink,
        ),
        roles(profile=profile, shape=shape, palette=palette, y=plan.roles_y),
        *pills(plan=plan, shape=shape, palette=palette),
        *(
            text(
                line=line,
                x=middle,
                y=plan.facts_y + number * shape.facts_leading,
                kind=shape.facts,
                fill=palette.muted,
            )
            for number, line in enumerate(plan.facts)
        ),
    ]
    return document(
        width=shape.width,
        height=plan.height,
        label=label_of(profile=profile, entries=entries),
        body=body,
        shown_width=shown_width,
    )
