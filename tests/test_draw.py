import pytest

from tests.pictures import SVG, parsed, spans, title, written
from tools import ASSETS
from tools.draw import (
    FONTS,
    PALETTES,
    THEMES,
    Palette,
    Run,
    card,
    disc,
    document,
    metal,
    number,
    path_of,
    rich,
    text,
)
from tools.typeset import Type, width_of

# what WCAG asks between a text and its background, level AA
READABLE = 4.5
KIND: Type = Type(size=14, weight=500)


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
    assert contrast(one=palette.on_accent, other=palette.accent) >= READABLE
    # a link has no card: it is read on the page of GitHub
    assert contrast(one=palette.link, other=palette.page) >= READABLE
    # a headline in the grays of a metal is readable from its first gray to its last
    for _, gray in palette.metal:
        assert contrast(one=gray, other=palette.canvas) >= READABLE


@pytest.mark.parametrize("theme", THEMES)
def test_the_light_of_a_headline_falls_from_above(theme: str) -> None:
    palette: Palette = PALETTES[theme]
    strengths: list[float] = [
        contrast(one=gray, other=palette.canvas) for _, gray in palette.metal
    ]
    # the first gray stands out the most against the card, the last one the least
    assert strengths == sorted(strengths, reverse=True)
    assert len(set(strengths)) == len(strengths)


def test_the_grays_of_a_metal_go_from_one_point_to_another() -> None:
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


def test_a_disc_is_a_circle_of_one_colour() -> None:
    assert disc(x=5, y=6.25, radius=2.5, fill="#1f883d", opacity=0.28) == (
        '<circle cx="5" cy="6.2" r="2.5" fill="#1f883d" opacity="0.28"/>'
    )
    assert 'opacity="1.00"' in disc(x=5, y=6, radius=2, fill="#1f883d")


def test_a_card_is_one_box_of_the_colour_of_its_theme() -> None:
    assert card(width=200, height=100, radius=20, palette=PALETTES["light"]) == (
        '<rect x="0" y="0" width="200" height="100" rx="20" fill="#f6f8fa"/>'
    )
    assert 'rx="0" fill="#010409"' in card(
        width=880, height=440, radius=0, palette=PALETTES["dark"]
    )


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
