"""The picture at the top of a README: who I am, as a product page says it.

A status, the name in small type, then the roles as the headline: large, a
sentence each, in the grays of a metal. Under them a line of facts and a line of
skills, and a thin light at the foot of the card. Each language has four
pictures: a light and a dark theme, each in a wide layout and in a narrow one for
a phone. The README chooses between them with <picture>; see `tools.readme`.

The wide picture is twice as wide as it is high: drawn without its rounded
corners, it is the social preview of the repository; see `tools.social`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from tools.draw import PALETTES, Run, card, disc, document, metal, number, rich, text
from tools.typeset import Type, balanced, joined, width_of

if TYPE_CHECKING:
    from collections.abc import Sequence

    from tools.content import Profile
    from tools.draw import Palette

KIND = "hero"
SEPARATOR = " · "
# a role of the headline is a sentence
STOP = "."
# the dot of the status and its halo, as parts of the size of the type; the room
# the dot takes before the words
DOT = 0.28
HALO = 0.54
DOT_ROOM = 1.6
# the names of the gradients of a picture
METAL = "metal"
BEAM = "beam"
BEAM_HALO = "beam-halo"


@dataclass(frozen=True)
class Shape:
    """The measures of a picture, in the pixels of its own width."""

    width: int
    radius: int
    # the room that stays free on each side of the widest line
    margin: int
    # from the top to the baseline of the status
    top: int
    status: Type
    name: Type
    # from one baseline to the next: the name under the status, the first row of
    # the headline under the name, a row under another
    name_drop: int
    headline: Type
    headline_drop: int
    headline_leading: int
    facts: Type
    facts_drop: int
    facts_leading: int
    skills: Type
    skills_drop: int
    skills_leading: int
    bottom: int
    # the light at the foot of the card: how wide, how far above the bottom edge,
    # and the height of its halo
    beam: int
    beam_rise: int
    beam_halo: int


# A README is about 850 pixels wide on a computer and 360 on a phone: at these widths
# a picture is shown at its own size, and its type keeps the sizes written here.
SHAPES: dict[str, Shape] = {
    "wide": Shape(
        width=880,
        radius=28,
        margin=56,
        top=74,
        status=Type(size=13, weight=500),
        # the name is a label: the roles under it are what a reader keeps
        name=Type(size=24, weight=600, tracking=-0.012),
        name_drop=42,
        headline=Type(size=66, weight=600, tracking=-0.028),
        headline_drop=84,
        headline_leading=74,
        facts=Type(size=15, weight=400),
        facts_drop=56,
        facts_leading=22,
        skills=Type(size=14, weight=400),
        skills_drop=28,
        skills_leading=20,
        bottom=82,
        beam=380,
        beam_rise=32,
        beam_halo=44,
    ),
    "narrow": Shape(
        width=360,
        radius=22,
        margin=20,
        top=46,
        status=Type(size=12, weight=500),
        name=Type(size=19, weight=600, tracking=-0.01),
        name_drop=30,
        headline=Type(size=40, weight=600, tracking=-0.028),
        headline_drop=56,
        headline_leading=46,
        facts=Type(size=12.5, weight=400),
        facts_drop=40,
        facts_leading=18,
        skills=Type(size=12.5, weight=400),
        skills_drop=26,
        skills_leading=18,
        bottom=58,
        beam=200,
        beam_rise=26,
        beam_halo=32,
    ),
}


@dataclass(frozen=True)
class Plan:
    """Where the lines of a picture are, once they are broken."""

    headline: tuple[str, ...]
    facts: tuple[str, ...]
    skills: tuple[str, ...]
    name_y: int
    headline_y: int
    facts_y: int
    skills_y: int
    height: int


def sentences_of(profile: Profile) -> list[str]:
    """The roles as the headline writes them: a sentence each."""
    return [role + STOP for role in profile.roles]


def spread(items: Sequence[str], separator: str, kind: Type, room: float) -> list[str]:
    """Items on as few lines as the room allows, the lines of about one width."""
    rows: list[list[int]] = balanced(
        widths=[width_of(line=item, kind=kind) for item in items],
        gap=width_of(line=separator, kind=kind),
        room=room,
    )
    return [separator.join(items[position] for position in row) for row in rows]


def status_width(entries: dict[str, Any], shape: Shape) -> float:
    """The width of the status: a dot, the status, the place."""
    words: str = entries["status"] + SEPARATOR + entries["place"]
    return DOT_ROOM * shape.status.size + width_of(line=words, kind=shape.status)


def plan_of(profile: Profile, entries: dict[str, Any], layout: str) -> Plan:
    shape: Shape = SHAPES[layout]
    room: int = shape.width - 2 * shape.margin
    headline: list[str] = spread(
        items=sentences_of(profile=profile),
        separator=" ",
        kind=shape.headline,
        room=room,
    )
    facts: list[str] = joined(
        items=entries["facts"], separator=SEPARATOR, kind=shape.facts, room=room
    )
    skills: list[str] = spread(
        items=profile.skills, separator=SEPARATOR, kind=shape.skills, room=room
    )
    name_y: int = shape.top + shape.name_drop
    headline_y: int = name_y + shape.headline_drop
    facts_y: int = (
        headline_y + (len(headline) - 1) * shape.headline_leading + shape.facts_drop
    )
    skills_y: int = facts_y + (len(facts) - 1) * shape.facts_leading + shape.skills_drop
    return Plan(
        headline=tuple(headline),
        facts=tuple(facts),
        skills=tuple(skills),
        name_y=name_y,
        headline_y=headline_y,
        facts_y=facts_y,
        skills_y=skills_y,
        height=skills_y + (len(skills) - 1) * shape.skills_leading + shape.bottom,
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
        ", ".join(profile.skills),
    ]
    return ". ".join(sentences) + "."


def problems(code: str, profile: Profile, entries: dict[str, Any]) -> list[str]:
    """The lines too wide for their picture; empty when each one fits."""
    found: list[str] = []
    for layout, shape in SHAPES.items():
        room: int = shape.width - 2 * shape.margin
        lines: list[tuple[str, str, float]] = [
            ("the name", profile.name, width_of(line=profile.name, kind=shape.name)),
            *(
                ("the role", sentence, width_of(line=sentence, kind=shape.headline))
                for sentence in sentences_of(profile=profile)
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
                ("the skill", word, width_of(line=word, kind=shape.skills))
                for word in profile.skills
            ),
        ]
        found.extend(
            f"{name}: '{line}' needs {width:.0f} pixels,"
            f" the {layout} picture has {room}"
            for name, line, width in lines
            if width > room
        )
    return found


def gradients(shape: Shape, plan: Plan, palette: Palette) -> list[str]:
    """What the headline and the light are filled with."""
    top: float = plan.headline_y - shape.headline.size
    bottom: float = plan.headline_y + (len(plan.headline) - 1) * shape.headline_leading
    fading: str = (
        f'<stop offset="0" stop-color="{palette.beam}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{palette.beam}"/>'
        f'<stop offset="1" stop-color="{palette.beam}" stop-opacity="0"/>'
    )
    glowing: str = (
        f'<stop offset="0" stop-color="{palette.beam}"/>'
        f'<stop offset="1" stop-color="{palette.beam}" stop-opacity="0"/>'
    )
    return [
        "<defs>",
        # the light crosses the headline from its top left to its bottom right
        metal(
            key=METAL,
            palette=palette,
            start=(shape.margin, top),
            end=(shape.width - shape.margin, bottom),
        ),
        f'<linearGradient id="{BEAM}">{fading}</linearGradient>',
        f'<radialGradient id="{BEAM_HALO}">{glowing}</radialGradient>',
        "</defs>",
    ]


def beam(shape: Shape, plan: Plan, palette: Palette) -> list[str]:
    """The light at the foot of the card: a hairline that fades at its two ends, in
    a halo."""
    middle: float = shape.width / 2
    y: float = plan.height - shape.beam_rise
    halo: str = (
        f'<ellipse cx="{number(middle)}" cy="{number(y)}" rx="{number(shape.beam / 2)}"'
        f' ry="{number(shape.beam_halo / 2)}" fill="url(#{BEAM_HALO})"'
        f' opacity="{palette.beam_opacity / 5:.2f}"/>'
    )
    hairline: str = (
        f'<rect x="{number(middle - shape.beam / 2)}" y="{number(y - 0.5)}"'
        f' width="{shape.beam}" height="1" fill="url(#{BEAM})"'
        f' opacity="{palette.beam_opacity:.2f}"/>'
    )
    return [halo, hairline]


def status(entries: dict[str, Any], shape: Shape, palette: Palette) -> list[str]:
    """The first line: a green dot, the status, then the place in gray."""
    size: float = shape.status.size
    left: float = (shape.width - status_width(entries=entries, shape=shape)) / 2
    dot: float = left + HALO * size
    middle: float = shape.top - 0.34 * size
    return [
        # the dot of a status that is live, in its halo
        disc(x=dot, y=middle, radius=HALO * size, fill=palette.live, opacity=0.24),
        disc(x=dot, y=middle, radius=DOT * size, fill=palette.live),
        rich(
            runs=[
                Run(words=entries["status"], fill=palette.ink),
                Run(words=SEPARATOR + entries["place"], fill=palette.muted),
            ],
            x=left + DOT_ROOM * size,
            y=shape.top,
            kind=shape.status,
            anchor="start",
        ),
    ]


def lines(
    words: Sequence[str], y: float, leading: float, kind: Type, fill: str, shape: Shape
) -> list[str]:
    """Lines one under the other, each in the middle of the picture."""
    return [
        text(line=line, x=shape.width / 2, y=y + number * leading, kind=kind, fill=fill)
        for number, line in enumerate(words)
    ]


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
    body: list[str] = [
        *gradients(shape=shape, plan=plan, palette=palette),
        *card(
            width=shape.width,
            height=plan.height,
            radius=0 if square else shape.radius,
            palette=palette,
        ),
        *beam(shape=shape, plan=plan, palette=palette),
        *status(entries=entries, shape=shape, palette=palette),
        text(
            line=profile.name,
            x=shape.width / 2,
            y=plan.name_y,
            kind=shape.name,
            fill=palette.ink,
        ),
        *lines(
            words=plan.headline,
            y=plan.headline_y,
            leading=shape.headline_leading,
            kind=shape.headline,
            fill=f"url(#{METAL})",
            shape=shape,
        ),
        *lines(
            words=plan.facts,
            y=plan.facts_y,
            leading=shape.facts_leading,
            kind=shape.facts,
            fill=palette.muted,
            shape=shape,
        ),
        *lines(
            words=plan.skills,
            y=plan.skills_y,
            leading=shape.skills_leading,
            kind=shape.skills,
            fill=palette.faint,
            shape=shape,
        ),
    ]
    return document(
        width=shape.width,
        height=plan.height,
        label=label_of(profile=profile, entries=entries),
        body=body,
        shown_width=shown_width,
    )
