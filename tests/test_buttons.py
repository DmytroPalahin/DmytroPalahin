import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.buttons import LINE, SHAPES, Shape, render, width_of_button
from tools.content import Button, load_profile
from tools.draw import LAYOUTS, PALETTES, THEMES, Palette

MAIN: Button = Button(link="cv", label="View CV", primary=True)
OTHER: Button = Button(link="email", label="Email", primary=False)
# what the page of GitHub leaves the buttons on a phone 360 pixels wide, and the
# space a README puts between two pictures
PHONE = 278
SPACE = 5


def test_the_page_has_one_main_button() -> None:
    assert [button.primary for button in load_profile().buttons].count(True) == 1


def test_the_buttons_of_a_phone_stay_on_one_row() -> None:
    buttons: tuple[Button, ...] = load_profile().buttons
    narrow: int = sum(
        width_of_button(button=button, layout="narrow") for button in buttons
    )
    wide: int = sum(width_of_button(button=button) for button in buttons)
    spaces: int = SPACE * (len(buttons) - 1)
    # the smaller pictures are what makes the row fit: the wide ones would not
    assert narrow + spaces <= PHONE < wide + spaces


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("button", [MAIN, OTHER])
def test_a_button_says_its_word_in_the_middle_of_its_picture(
    button: Button, theme: str, layout: str
) -> None:
    shape: Shape = SHAPES[layout]
    svg: str = render(button=button, theme=theme, layout=layout)
    width: int = width_of_button(button=button, layout=layout)
    # one height for the buttons of a layout: their words share a line
    assert parsed(svg=svg).attrib["viewBox"] == f"0 0 {width} {shape.height}"
    assert written(svg=svg) == [button.label]
    assert title(svg=svg) == button.label
    side: int = shape.pad if button.primary else shape.quiet_pad
    ((left, right),) = spans(svg=svg)
    assert left >= side - 0.1
    assert right <= width - side + 0.1
    assert (left + right) / 2 == pytest.approx(width / 2, abs=0.1)


def test_a_button_is_drawn_wide_unless_asked() -> None:
    assert render(button=MAIN, theme="dark") == render(
        button=MAIN, theme="dark", layout="wide"
    )
    assert width_of_button(button=OTHER, layout="narrow") < width_of_button(
        button=OTHER
    )


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_the_main_button_is_a_box_full_of_ink(theme: str, layout: str) -> None:
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    svg: str = render(button=MAIN, theme=theme, layout=layout)
    root = parsed(svg=svg)
    (box,) = root.iter(f"{SVG}rect")
    (word,) = root.iter(f"{SVG}text")
    assert box.attrib["fill"] == palette.ink
    assert "stroke" not in box.attrib
    assert box.attrib["rx"] == str(shape.radius)
    # its word has the colour of a card: the two the page reads best together
    assert word.attrib["fill"] == palette.canvas
    assert boxes(svg=svg) == [
        (0, 0, width_of_button(button=MAIN, layout=layout), shape.height)
    ]


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_another_button_is_a_small_card_with_a_hairline(
    theme: str, layout: str
) -> None:
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    svg: str = render(button=OTHER, theme=theme, layout=layout)
    root = parsed(svg=svg)
    (box,) = root.iter(f"{SVG}rect")
    (word,) = root.iter(f"{SVG}text")
    # its own background, as a card has: it is read on a page of either theme
    assert box.attrib["fill"] == palette.canvas
    assert (box.attrib["stroke"], box.attrib["stroke-width"]) == (
        palette.hairline,
        str(LINE),
    )
    assert word.attrib["fill"] == palette.ink
    # no arrow and no chevron: a word in a box
    assert list(root.iter(f"{SVG}path")) == []
    # the line is whole inside the picture
    width: int = width_of_button(button=OTHER, layout=layout)
    ((left, top, right, bottom),) = boxes(svg=svg)
    assert (left, top) == (LINE / 2, LINE / 2)
    assert (right, bottom) == (width - LINE / 2, shape.height - LINE / 2)


@pytest.mark.parametrize("layout", LAYOUTS)
def test_no_button_is_a_capsule(layout: str) -> None:
    shape: Shape = SHAPES[layout]
    assert 0 < shape.radius < shape.height / 4 + 2
