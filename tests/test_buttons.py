import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.buttons import LINE, SHAPES, Shape, render, width_of_button
from tools.content import Button, load_profile
from tools.draw import LAYOUTS, PALETTES, THEMES, Palette

FIRST: Button = Button(link="cv", label="View CV")
OTHER: Button = Button(link="email", label="Email")
# what the page of GitHub leaves the buttons on a phone 320 pixels wide, and the
# space a README puts between two pictures
PHONE = 238
SPACE = 5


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
@pytest.mark.parametrize("button", [FIRST, OTHER])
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
    ((left, right),) = spans(svg=svg)
    assert left >= shape.pad - 0.1
    assert right <= width - shape.pad + 0.1
    assert (left + right) / 2 == pytest.approx(width / 2, abs=0.1)


def test_a_button_is_drawn_wide_unless_asked() -> None:
    assert render(button=FIRST, theme="dark") == render(
        button=FIRST, theme="dark", layout="wide"
    )
    assert width_of_button(button=OTHER, layout="narrow") < width_of_button(
        button=OTHER
    )


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("button", [FIRST, OTHER])
def test_a_button_is_a_small_card_with_a_hairline(
    button: Button, theme: str, layout: str
) -> None:
    palette: Palette = PALETTES[theme]
    shape: Shape = SHAPES[layout]
    svg: str = render(button=button, theme=theme, layout=layout)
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
    width: int = width_of_button(button=button, layout=layout)
    ((left, top, right, bottom),) = boxes(svg=svg)
    assert (left, top) == (LINE / 2, LINE / 2)
    assert (right, bottom) == (width - LINE / 2, shape.height - LINE / 2)


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_the_buttons_of_the_page_are_alike(theme: str, layout: str) -> None:
    looks: set[tuple[str, ...]] = set()
    for button in load_profile().buttons:
        root = parsed(svg=render(button=button, theme=theme, layout=layout))
        (box,) = root.iter(f"{SVG}rect")
        (word,) = root.iter(f"{SVG}text")
        looks.add(
            (
                box.attrib["fill"],
                box.attrib["stroke"],
                box.attrib["rx"],
                box.attrib["height"],
                word.attrib["fill"],
                word.attrib["font-size"],
                word.attrib["font-weight"],
            )
        )
    # none is a box of another colour: their order says which comes first
    assert len(looks) == 1


@pytest.mark.parametrize("layout", LAYOUTS)
def test_no_button_is_a_capsule(layout: str) -> None:
    shape: Shape = SHAPES[layout]
    assert 0 < shape.radius < shape.height / 4 + 2
