import pytest

from tests.pictures import SVG, parsed, spans, title, written
from tools.buttons import (
    CHEVRON_HEIGHT,
    CHEVRON_WIDTH,
    HEIGHT,
    LINK_PAD,
    PAD,
    render,
    width_of_button,
)
from tools.content import Button, load_profile
from tools.draw import PALETTES, THEMES, Palette

MAIN: Button = Button(link="cv", label="Download CV", primary=True)
OTHER: Button = Button(link="email", label="Email", primary=False)


def test_the_page_has_one_main_button() -> None:
    assert [button.primary for button in load_profile().buttons].count(True) == 1


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("button", [MAIN, OTHER])
def test_a_button_says_its_word_inside_its_picture(button: Button, theme: str) -> None:
    svg: str = render(button=button, theme=theme)
    width: int = width_of_button(button=button)
    # one height for every button: their words share a line
    assert parsed(svg=svg).attrib["viewBox"] == f"0 0 {width} {HEIGHT}"
    assert written(svg=svg) == [button.label]
    assert title(svg=svg) == button.label
    side: int = PAD if button.primary else LINK_PAD
    ((left, right),) = spans(svg=svg)
    assert left >= side - 0.1
    assert right <= width - side + 0.1


@pytest.mark.parametrize("theme", THEMES)
def test_the_main_button_is_a_capsule_of_the_blue(theme: str) -> None:
    palette: Palette = PALETTES[theme]
    svg: str = render(button=MAIN, theme=theme)
    root = parsed(svg=svg)
    (box,) = root.iter(f"{SVG}rect")
    (word,) = root.iter(f"{SVG}text")
    assert box.attrib["fill"] == palette.accent
    assert "stroke" not in box.attrib
    assert box.attrib["rx"] == str(HEIGHT // 2)
    assert word.attrib["fill"] == palette.on_accent
    # its word is in the middle of the capsule
    ((left, right),) = spans(svg=svg)
    assert (left + right) / 2 == pytest.approx(
        width_of_button(button=MAIN) / 2, abs=0.1
    )


@pytest.mark.parametrize("theme", THEMES)
def test_another_button_is_a_link_with_a_chevron(theme: str) -> None:
    palette: Palette = PALETTES[theme]
    svg: str = render(button=OTHER, theme=theme)
    root = parsed(svg=svg)
    # no box: a blue word, then a chevron of the same blue
    assert list(root.iter(f"{SVG}rect")) == []
    (word,) = root.iter(f"{SVG}text")
    (chevron,) = root.iter(f"{SVG}path")
    assert word.attrib["fill"] == palette.link
    assert (chevron.attrib["stroke"], chevron.attrib["fill"]) == (palette.link, "none")
    width: int = width_of_button(button=OTHER)
    left: float = width - LINK_PAD - CHEVRON_WIDTH
    top: float = (HEIGHT - CHEVRON_HEIGHT) / 2
    assert chevron.attrib["d"] == f"M{left:g} {top:g}l5 5-5 5"
    # the chevron follows the word, and is as far from the top as from the bottom
    ((_, right),) = spans(svg=svg)
    assert right < left
    assert top + CHEVRON_HEIGHT / 2 == HEIGHT / 2
