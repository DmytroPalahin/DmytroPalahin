import re
from typing import Any
from xml.etree import ElementTree as ET

import pytest

from tools.content import load_all_texts
from tools.hero import (
    LAYOUTS,
    PALETTES,
    SHAPES,
    THEMES,
    Layout,
    Type,
    lines_of,
    path_of,
    problems,
    render,
    width_of,
)
from tools.languages import LANGUAGES, by_code

SVG = "{http://www.w3.org/2000/svg}"
# what WCAG asks between a text and its background, level AA
READABLE = 4.5
HERO: dict[str, Any] = {
    "eyebrow": "Role · City",
    "headline": ["A title written", "on two lines."],
    "headline_mobile": ["A title", "written on", "three lines."],
    "subline": ["One fact.", "Another fact."],
    "alt": "Role in City. A title written on two lines.",
}


def parsed(svg: str) -> ET.Element:
    # the picture is the one this repository has just built
    return ET.fromstring(svg)  # noqa: S314


def written(svg: str) -> list[str]:
    """The lines of a picture, from the top."""
    return [node.text or "" for node in parsed(svg=svg).iter(f"{SVG}text")]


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


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_a_picture_is_an_svg_of_the_width_of_its_layout(
    theme: str, layout: str
) -> None:
    root: ET.Element = parsed(svg=render(hero=HERO, theme=theme, layout=layout))
    width: int = int(root.attrib["width"])
    height: int = int(root.attrib["height"])
    assert root.tag == f"{SVG}svg"
    assert width == SHAPES[layout].width
    assert root.attrib["viewBox"] == f"0 0 {width} {height}"


@pytest.mark.parametrize("layout", LAYOUTS)
def test_the_background_covers_the_picture(layout: str) -> None:
    root: ET.Element = parsed(svg=render(hero=HERO, theme="dark", layout=layout))
    frame: ET.Element | None = root.find(f"{SVG}rect")
    assert frame is not None
    assert float(frame.attrib["width"]) == int(root.attrib["width"]) - 1
    assert float(frame.attrib["height"]) == int(root.attrib["height"]) - 1
    assert frame.attrib["fill"] == PALETTES["dark"].surface


def test_the_wide_picture_writes_the_facts_on_one_line() -> None:
    assert written(svg=render(hero=HERO, theme="light", layout="wide")) == [
        "Role · City",
        "A title written",
        "on two lines.",
        "One fact. Another fact.",
    ]


def test_the_narrow_picture_breaks_the_title_and_the_facts() -> None:
    assert written(svg=render(hero=HERO, theme="light", layout="narrow")) == [
        "Role · City",
        "A title",
        "written on",
        "three lines.",
        "One fact.",
        "Another fact.",
    ]


def test_a_picture_grows_by_one_leading_for_each_line() -> None:
    longer: dict[str, Any] = {
        **HERO,
        "headline_mobile": [*HERO["headline_mobile"], "And one more."],
    }
    heights: list[int] = [
        int(
            parsed(svg=render(hero=hero, theme="light", layout="narrow")).attrib[
                "height"
            ]
        )
        for hero in (HERO, longer)
    ]
    assert heights[1] - heights[0] == SHAPES["narrow"].title.leading


def test_the_lines_are_centred_and_go_down() -> None:
    root: ET.Element = parsed(svg=render(hero=HERO, theme="light", layout="wide"))
    lines: list[ET.Element] = list(root.iter(f"{SVG}text"))
    heights: list[int] = [int(line.attrib["y"]) for line in lines]
    assert {line.attrib["x"] for line in lines} == {str(SHAPES["wide"].width // 2)}
    assert heights == sorted(set(heights))
    assert heights[-1] < int(root.attrib["height"])


def test_the_text_is_escaped() -> None:
    risky: dict[str, Any] = {
        **HERO,
        "eyebrow": "R&D <team>",
        "alt": 'A "quoted" & <tagged> text',
    }
    svg: str = render(hero=risky, theme="light", layout="wide")
    title: ET.Element | None = parsed(svg=svg).find(f"{SVG}title")
    assert "R&amp;D &lt;team&gt;" in svg
    assert written(svg=svg)[0] == "R&D <team>"
    assert title is not None
    assert title.text == risky["alt"]


@pytest.mark.parametrize("language", LANGUAGES, ids=lambda language: language.code)
def test_a_picture_loads_nothing(language: Any) -> None:
    hero: dict[str, Any] = load_all_texts()[language.code]["hero"]
    for theme in THEMES:
        for layout in LAYOUTS:
            svg: str = render(hero=hero, theme=theme, layout=layout)
            # the only address is the name of the format
            assert svg.count("http") == 1
            for loader in ("href", "url(", "@import", "<image", "<style", "<script"):
                assert loader not in svg


def test_the_two_themes_differ_by_their_colours_only() -> None:
    light: str = render(hero=HERO, theme="light", layout="wide")
    dark: str = render(hero=HERO, theme="dark", layout="wide")
    assert light != dark
    assert re.sub(r"#[0-9a-f]{6}", "#", light) == re.sub(r"#[0-9a-f]{6}", "#", dark)


@pytest.mark.parametrize("theme", THEMES)
def test_the_text_is_readable_on_its_background(theme: str) -> None:
    palette = PALETTES[theme]
    assert contrast(one=palette.ink, other=palette.surface) >= READABLE
    assert contrast(one=palette.muted, other=palette.surface) >= READABLE


def test_the_title_is_the_largest_line() -> None:
    for shape in SHAPES.values():
        assert shape.title.size > shape.facts.size > shape.eyebrow.size


def test_a_wide_letter_takes_more_room_than_a_thin_one() -> None:
    kind: Type = SHAPES["wide"].title
    assert (
        width_of(line="mmm", kind=kind)
        > width_of(line="ddd", kind=kind)
        > width_of(line="iii", kind=kind)
    )
    assert width_of(line="жжж", kind=kind) > width_of(line="ддд", kind=kind)
    assert width_of(line="ддд", kind=kind) > width_of(line="ddd", kind=kind)
    assert width_of(line="DDD", kind=kind) > width_of(line="ddd", kind=kind)
    assert width_of(line="", kind=kind) == 0


def test_open_spacing_adds_to_the_width_of_a_line() -> None:
    shape: Layout = SHAPES["wide"]
    tight: Type = Type(size=shape.eyebrow.size, leading=20, weight=500, spacing=0)
    assert width_of(line="Role", kind=shape.eyebrow) == pytest.approx(
        width_of(line="Role", kind=tight) + 4 * shape.eyebrow.spacing
    )


def test_the_pictures_of_the_repository_fit() -> None:
    for code, texts in load_all_texts().items():
        assert problems(code=code, hero=texts["hero"]) == []


def test_a_line_too_long_for_its_picture_is_reported() -> None:
    long: dict[str, Any] = {
        **HERO,
        "headline_mobile": ["A title that no phone shows on one line"],
    }
    found: list[str] = problems(code="en", hero=long)
    assert len(found) == 1
    assert found[0].startswith(
        "en.toml: [hero] headline: 'A title that no phone shows on one line' needs"
    )
    assert found[0].endswith("the narrow picture has 320")


def test_the_narrow_layout_has_its_own_lines() -> None:
    assert lines_of(hero=HERO, layout="wide") == (
        HERO["headline"],
        ["One fact. Another fact."],
    )
    assert lines_of(hero=HERO, layout="narrow") == (
        HERO["headline_mobile"],
        HERO["subline"],
    )


def test_the_name_of_a_picture_says_its_language_theme_and_layout() -> None:
    french = by_code(code="fr")
    assert path_of(french, "light", "wide").name == "fr-light.svg"
    assert path_of(french, "dark", "wide").name == "fr-dark.svg"
    assert path_of(french, "dark", "narrow").name == "fr-dark-narrow.svg"
