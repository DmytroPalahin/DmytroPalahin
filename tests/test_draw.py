import math

import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools import ASSETS
from tools.draw import (
    FONTS,
    PALETTES,
    THEMES,
    Glow,
    Palette,
    Pill,
    Run,
    capsule,
    card,
    disc,
    document,
    metal,
    number,
    path_of,
    pill_row,
    rich,
    text,
)
from tools.typeset import Type, width_of

# what WCAG asks between a text and its background, level AA
READABLE = 4.5
KIND: Type = Type(size=14, weight=500)
PILL: Pill = Pill(kind=KIND, height=30, pad=12, gap=8, row_gap=6)


def luminance(colour: str) -> float:
    """The relative luminance of a colour written #rrggbb, as WCAG defines it."""
    parts: list[float] = [int(colour[at : at + 2], 16) / 255 for at in (1, 3, 5)]
    red, green, blue = (
        part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4
        for part in parts
    )
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one: str, other: str) -> float:
    light, dark = sorted((luminance(colour=one), luminance(colour=other)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def drawn(*shapes: str) -> str:
    """A picture around a few shapes: what a browser, or a test, can read."""
    return document(width=400, height=120, label="A picture", body=shapes)


def test_each_theme_has_its_palette() -> None:
    assert tuple(PALETTES) == THEMES


@pytest.mark.parametrize("theme", THEMES)
def test_the_text_of_a_theme_is_readable(theme: str) -> None:
    palette: Palette = PALETTES[theme]
    assert contrast(one=palette.ink, other=palette.canvas) >= READABLE
    assert contrast(one=palette.muted, other=palette.canvas) >= READABLE
    assert contrast(one=palette.faint, other=palette.canvas) >= READABLE
    # the word of a capsule is written in ink on the capsule
    assert contrast(one=palette.ink, other=palette.capsule) >= READABLE
    assert contrast(one=palette.on_accent, other=palette.accent) >= READABLE
    # a link has no card: it is read on the page of GitHub
    assert contrast(one=palette.link, other=palette.page) >= READABLE
    # a headline in the grays of a metal is readable from its first gray to its last
    for _, gray in palette.metal:
        assert contrast(one=gray, other=palette.canvas) >= READABLE


def test_the_grays_of_a_metal_cross_a_headline() -> None:
    palette: Palette = PALETTES["dark"]
    gradient: str = metal(key="m", palette=palette, start=(56, 134.5), end=(824, 274))
    (node,) = parsed(svg=drawn(gradient)).iter(f"{SVG}linearGradient")
    # in the pixels of the picture: the lines of a headline share one light
    assert node.attrib == {
        "id": "m",
        "gradientUnits": "userSpaceOnUse",
        "x1": "56",
        "y1": "134.5",
        "x2": "824",
        "y2": "274",
    }
    assert [(stop.attrib["offset"], stop.attrib["stop-color"]) for stop in node] == [
        (f"{offset:g}", colour) for offset, colour in palette.metal
    ]
    offsets: list[float] = [offset for offset, _ in palette.metal]
    assert offsets == sorted(offsets)
    assert (offsets[0], offsets[-1]) == (0, 1)


@pytest.mark.parametrize(
    ("value", "expected"),
    [(12, "12"), (12.0, "12"), (0.5, "0.5"), (383.96, "384"), (14.5, "14.5")],
)
def test_a_measure_is_written_without_useless_digits(
    value: float, expected: str
) -> None:
    assert number(value=value) == expected


def test_a_picture_is_named_after_its_theme_and_its_layout() -> None:
    assert path_of("hero", "fr", "light") == ASSETS / "hero" / "fr-light.svg"
    assert path_of("stack", "ua", "dark", "narrow") == (
        ASSETS / "stack" / "ua-dark-narrow.svg"
    )


def test_a_line_is_written_from_its_left_end_at_its_computed_width() -> None:
    width: float = width_of(line="Data Engineer", kind=KIND)
    line: str = text(line="Data Engineer", x=200, y=40, kind=KIND, fill="#111111")
    (node,) = parsed(svg=drawn(line)).iter(f"{SVG}text")
    # placed by its middle: half of its width is on each side of 200
    assert node.attrib == {
        "x": number(200 - width / 2),
        "y": "40",
        "font-size": "14",
        "font-weight": "500",
        "fill": "#111111",
        "textLength": number(width),
    }
    left: str = text(
        line="Data Engineer", x=200, y=40, kind=KIND, fill="#111111", anchor="start"
    )
    assert 'x="200"' in left


def test_a_line_is_escaped() -> None:
    line: str = text(line="R&D <team>", x=0, y=0, kind=KIND, fill="#111111")
    assert "R&amp;D &lt;team&gt;" in line
    assert written(svg=drawn(line)) == ["R&D <team>"]


def test_a_line_of_two_colours_is_one_text_per_colour() -> None:
    # Safari gives the `textLength` of a line to each <tspan> inside it
    line: str = rich(
        runs=[Run(words="Open", fill="#111111"), Run(words=" · Paris", fill="#777777")],
        x=20,
        y=40,
        kind=KIND,
        anchor="start",
    )
    svg: str = drawn(line)
    assert "<tspan" not in svg
    assert written(svg=svg) == ["Open · Paris"]
    first, second = parsed(svg=svg).iter(f"{SVG}text")
    assert (first.text, first.attrib["fill"]) == ("Open", "#111111")
    assert (second.text, second.attrib["fill"]) == ("· Paris", "#777777")
    assert first.attrib["textLength"] == number(width_of(line="Open", kind=KIND))
    assert second.attrib["textLength"] == number(width_of(line="· Paris", kind=KIND))
    # the space before the second colour is room, not a character of its <text>
    assert float(second.attrib["x"]) == pytest.approx(
        20 + width_of(line="Open ", kind=KIND), abs=0.1
    )
    ((left, right),) = spans(svg=svg)
    assert left == 20
    assert right == pytest.approx(
        20 + width_of(line="Open · Paris", kind=KIND), abs=0.2
    )


def test_a_colour_of_spaces_alone_only_moves_what_follows() -> None:
    line: str = rich(
        runs=[
            Run(words="Open", fill="#111111"),
            Run(words="  ", fill="#777777"),
            Run(words="Paris", fill="#111111"),
        ],
        x=0,
        y=40,
        kind=KIND,
        anchor="start",
    )
    first, second = parsed(svg=drawn(line)).iter(f"{SVG}text")
    assert (first.text, second.text) == ("Open", "Paris")
    assert float(second.attrib["x"]) == pytest.approx(
        width_of(line="Open  ", kind=KIND), abs=0.1
    )


def test_the_hairline_of_a_capsule_stays_inside_its_box() -> None:
    palette: Palette = PALETTES["light"]
    shape: str = capsule(x=10, y=20, width=80, height=30, palette=palette)
    (box,) = parsed(svg=drawn(shape)).iter(f"{SVG}rect")
    assert box.attrib == {
        "x": "10.5",
        "y": "20.5",
        "width": "79",
        "height": "29",
        "rx": "14.5",
        "fill": palette.capsule,
        "fill-opacity": "0.65",
        "stroke": palette.hairline,
    }


def test_a_disc_is_a_circle_of_one_colour() -> None:
    assert disc(x=5, y=6.25, radius=2.5, fill="#34c759", opacity=0.28) == (
        '<circle cx="5" cy="6.2" r="2.5" fill="#34c759" opacity="0.28"/>'
    )
    assert 'opacity="1.00"' in disc(x=5, y=6, radius=2, fill="#34c759")


def test_a_capsule_is_as_wide_as_its_word_and_its_two_sides() -> None:
    assert PILL.width_of("dbt") == math.ceil(width_of(line="dbt", kind=KIND)) + 24
    assert PILL.row_width(["dbt", "Git"]) == (
        PILL.width_of("dbt") + 8 + PILL.width_of("Git")
    )
    assert PILL.height_of(rows=1) == 30
    assert PILL.height_of(rows=3) == 3 * 30 + 2 * 6


def test_the_capsules_of_a_row_follow_one_another() -> None:
    words: list[str] = ["Python", "SQL", "AWS S3"]
    svg: str = drawn(
        *pill_row(words=words, pill=PILL, palette=PALETTES["dark"], x=20, y=10)
    )
    assert written(svg=svg) == words
    found: list[tuple[float, float, float, float]] = boxes(svg=svg)
    left: float = 20
    for word, box in zip(words, found, strict=True):
        # the hairline is half a pixel inside the capsule
        assert box == (left + 0.5, 10.5, left + PILL.width_of(word) - 0.5, 39.5)
        left += PILL.width_of(word) + PILL.gap
    for (start, end), box in zip(spans(svg=svg), found, strict=True):
        # a word is in the middle of its capsule
        assert (start + end) / 2 == pytest.approx((box[0] + box[2]) / 2, abs=0.1)


def test_a_card_without_light_is_one_box() -> None:
    assert card(width=200, height=100, radius=20, palette=PALETTES["light"]) == [
        '<rect x="0" y="0" width="200" height="100" rx="20" fill="#f5f5f7"/>'
    ]


def test_the_lights_of_a_card_are_cut_at_its_edge() -> None:
    palette: Palette = PALETTES["dark"]
    glows: tuple[Glow, ...] = (
        Glow(left=30, below=10, radius=90, colour=0),
        Glow(left=120, below=40, radius=80, colour=0, strength=0.5),
        Glow(left=60, below=0, radius=50, colour=1),
    )
    shapes: list[str] = card(
        width=300,
        height=90,
        radius=16,
        palette=palette,
        glows=glows,
        x=10,
        y=5,
        key="t",
    )
    root = parsed(svg=drawn(*shapes))
    # one gradient per colour, whatever the number of lights
    assert [node.attrib["id"] for node in root.iter(f"{SVG}radialGradient")] == [
        "t-glow-0",
        "t-glow-1",
    ]
    (clip,) = root.iter(f"{SVG}clipPath")
    assert clip.attrib["id"] == "t"
    group = root.find(f".//{SVG}g[@clip-path='url(#t)']")
    assert group is not None
    # a light is placed from the bottom right corner of the card
    assert [
        (node.attrib["cx"], node.attrib["cy"], node.attrib["r"]) for node in group
    ] == [
        ("280", "105", "90"),
        ("190", "135", "80"),
        ("250", "95", "50"),
    ]
    assert [node.attrib["opacity"] for node in group] == ["0.42", "0.21", "0.42"]
    assert [node.attrib["fill"] for node in group] == [
        "url(#t-glow-0)",
        "url(#t-glow-0)",
        "url(#t-glow-1)",
    ]


def test_a_picture_is_an_svg_of_its_own_size() -> None:
    svg: str = document(
        width=880, height=440, label="Who I am & what I do", body=["<rect/>"]
    )
    root = parsed(svg=svg)
    assert root.tag == f"{SVG}svg"
    assert root.attrib == {
        "viewBox": "0 0 880 440",
        "width": "880",
        "height": "440",
        "role": "img",
    }
    assert title(svg=svg) == "Who I am & what I do"
    group = root.find(f"{SVG}g")
    assert group is not None
    assert group.attrib["font-family"] == FONTS
    assert svg.endswith("</svg>\n")


def test_a_picture_shown_larger_keeps_its_proportions() -> None:
    svg: str = document(width=880, height=440, label="", body=[], shown_width=1280)
    assert parsed(svg=svg).attrib == {
        "viewBox": "0 0 880 440",
        "width": "1280",
        "height": "640",
        "role": "img",
    }
