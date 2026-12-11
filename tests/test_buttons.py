import pytest

from tests.pictures import SVG, parsed, spans, title, written
from tools.buttons import HEIGHT, PAD, render, width_of_button
from tools.content import Button, load_profile
from tools.draw import PALETTES, THEMES, Palette

MAIN: Button = Button(link="cv", label="CV · PDF", primary=True)
OTHER: Button = Button(link="email", label="Email", primary=False)


def test_the_page_has_one_main_button() -> None:
    assert [button.primary for button in load_profile().buttons].count(True) == 1


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("button", [MAIN, OTHER])
def test_a_button_is_as_wide_as_its_word_and_its_two_sides(
    button: Button, theme: str
) -> None:
    svg: str = render(button=button, theme=theme)
    width: int = width_of_button(button=button)
    assert parsed(svg=svg).attrib["viewBox"] == f"0 0 {width} {HEIGHT}"
    assert written(svg=svg) == [button.label]
    assert title(svg=svg) == button.label
    ((left, right),) = spans(svg=svg)
    assert left >= PAD - 0.1
    assert right <= width - PAD + 0.1


@pytest.mark.parametrize("theme", THEMES)
def test_the_main_button_is_filled(theme: str) -> None:
    palette: Palette = PALETTES[theme]
    root = parsed(svg=render(button=MAIN, theme=theme))
    (box,) = root.iter(f"{SVG}rect")
    (word,) = root.iter(f"{SVG}tspan")
    # the reverse of the page: ink for the box, the colour of a card for the word
    assert box.attrib["fill"] == palette.ink
    assert "stroke" not in box.attrib
    assert box.attrib["rx"] == str(HEIGHT // 2)
    assert word.attrib["fill"] == palette.canvas


@pytest.mark.parametrize("theme", THEMES)
def test_another_button_is_a_capsule_with_a_hairline(theme: str) -> None:
    palette: Palette = PALETTES[theme]
    root = parsed(svg=render(button=OTHER, theme=theme))
    (box,) = root.iter(f"{SVG}rect")
    (word,) = root.iter(f"{SVG}tspan")
    assert box.attrib["fill"] == palette.capsule
    assert box.attrib["stroke"] == palette.hairline
    assert word.attrib["fill"] == palette.ink
