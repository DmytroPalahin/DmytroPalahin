from dataclasses import replace
from typing import Any

import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.content import Area, Profile, Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, PALETTES, THEMES
from tools.languages import DEFAULT
from tools.stack import (
    SHAPES,
    Block,
    Shape,
    block_of,
    label_of,
    listed,
    problems,
    render,
    size_of,
)


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture(scope="module")
def texts() -> dict[str, Texts]:
    return load_all_texts()


@pytest.fixture(scope="module")
def english(texts: dict[str, Texts]) -> dict[str, Any]:
    return texts[DEFAULT.code]["stack"]


def test_the_stack_of_the_repository_fits_its_card(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, tables in texts.items():
        assert problems(code=code, profile=profile, entries=tables["stack"]) == []


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_a_picture_writes_each_area_then_its_technologies(
    theme: str, layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    for tables in texts.values():
        entries: dict[str, Any] = tables["stack"]
        svg: str = render(profile=profile, entries=entries, theme=theme, layout=layout)
        width, height = size_of(profile=profile, entries=entries, layout=layout)
        assert parsed(svg=svg).attrib["viewBox"] == f"0 0 {width} {height}"
        # a name, then its technologies as a sentence lists them
        assert " ".join(written(svg=svg)) == " ".join(
            f"{entries[area.key]} {', '.join(area.items)}" for area in profile.stack
        )


@pytest.mark.parametrize("layout", LAYOUTS)
def test_two_areas_are_parted_by_a_hairline(
    layout: str, profile: Profile, english: dict[str, Any]
) -> None:
    shape: Shape = SHAPES[layout]
    svg: str = render(profile=profile, entries=english, theme="light", layout=layout)
    lines = list(parsed(svg=svg).iter(f"{SVG}line"))
    assert len(lines) == len(profile.stack) - 1
    for line in lines:
        assert line.attrib["x1"] == str(shape.pad)
        assert line.attrib["x2"] == str(shape.width - shape.pad)
        assert line.attrib["y1"] == line.attrib["y2"]
    heights: list[float] = [float(line.attrib["y1"]) for line in lines]
    assert heights == sorted(heights)


def test_the_technologies_of_an_area_are_one_list_over_its_lines(
    profile: Profile, english: dict[str, Any]
) -> None:
    first: Area = profile.stack[0]
    assert listed(area=first) == [
        *(f"{item}," for item in first.items[:-1]),
        first.items[-1],
    ]
    assert listed(area=Area(key="one", items=("Python",))) == ["Python"]
    block: Block = block_of(area=first, entries=english, shape=SHAPES["narrow"])
    assert len(block.lines) > 1
    # a line broken after a comma: the next one goes on with the list
    assert all(line.endswith(",") for line in block.lines[:-1])
    assert not block.lines[-1].endswith(",")
    assert " ".join(block.lines) == ", ".join(first.items)


@pytest.mark.parametrize("layout", LAYOUTS)
def test_every_line_stays_inside_the_card(
    layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    shape: Shape = SHAPES[layout]
    for code, tables in texts.items():
        svg: str = render(
            profile=profile, entries=tables["stack"], theme="dark", layout=layout
        )
        width, height = size_of(profile=profile, entries=tables["stack"], layout=layout)
        for left, right in spans(svg=svg):
            assert shape.pad <= left, code
            assert right <= width - shape.pad, code
        # no capsule: the card is the only box
        assert boxes(svg=svg) == [(0, 0, width, height)], code
        for node in parsed(svg=svg).iter(f"{SVG}text"):
            assert shape.pad < float(node.attrib["y"]) < height - shape.pad, code


@pytest.mark.parametrize("theme", THEMES)
def test_a_name_is_bold_and_its_technologies_have_its_ink(
    theme: str, profile: Profile, english: dict[str, Any]
) -> None:
    shape: Shape = SHAPES["wide"]
    root = parsed(
        svg=render(profile=profile, entries=english, theme=theme, layout="wide")
    )
    for node in root.iter(f"{SVG}text"):
        # the names have the column on the left, the technologies the room on the right
        beside: bool = float(node.attrib["x"]) == shape.pad + shape.column
        assert float(node.attrib["x"]) in (shape.pad, shape.pad + shape.column)
        # one ink: in gray, the technologies were the faintest text of the block
        assert node.attrib["fill"] == PALETTES[theme].ink
        # the weight tells a name from what it holds
        weight: int = (shape.items if beside else shape.label).weight
        assert node.attrib["font-weight"] == str(weight)
    assert shape.label.weight > shape.items.weight


def test_a_name_and_its_first_technologies_stand_on_one_line(
    profile: Profile, english: dict[str, Any]
) -> None:
    shape: Shape = SHAPES["wide"]
    root = parsed(
        svg=render(profile=profile, entries=english, theme="light", layout="wide")
    )
    first: Area = profile.stack[0]
    block: Block = block_of(area=first, entries=english, shape=shape)
    baselines: dict[str | None, str] = {
        node.text: node.attrib["y"] for node in root.iter(f"{SVG}text")
    }
    assert baselines[block.label[0]] == baselines[block.lines[0]]


def test_the_name_of_an_area_begins_at_the_edge_of_the_card(
    profile: Profile, english: dict[str, Any]
) -> None:
    for layout, shape in SHAPES.items():
        svg: str = render(
            profile=profile, entries=english, theme="light", layout=layout
        )
        starts: list[float] = [left for left, _ in spans(svg=svg)]
        assert min(starts) == shape.pad
        assert starts.count(shape.pad) >= len(profile.stack)


def test_a_name_beside_its_technologies_adds_no_height() -> None:
    shape: Shape = SHAPES["wide"]
    one_line: Block = Block(label=("AI and machine", "learning"), lines=("LLMs",))
    assert one_line.items_top(shape) == 0
    # a name of two lines is higher than one line of technologies
    assert one_line.height(shape) == 2 * shape.label_leading
    two_lines: Block = Block(label=("Languages",), lines=("Python,", "SQL"))
    assert two_lines.height(shape) == 2 * shape.leading


def test_a_name_above_its_technologies_adds_its_lines() -> None:
    shape: Shape = SHAPES["narrow"]
    block: Block = Block(label=("Languages",), lines=("Python,", "SQL"))
    assert block.items_top(shape) == shape.label_leading + shape.label_gap
    assert block.height(shape) == (
        shape.label_leading + shape.label_gap + 2 * shape.leading
    )


def test_the_title_reads_every_technology(
    profile: Profile, english: dict[str, Any]
) -> None:
    label: str = label_of(profile=profile, entries=english)
    svg: str = render(profile=profile, entries=english, theme="light", layout="wide")
    assert title(svg=svg) == label
    first: Area = profile.stack[0]
    assert label.startswith(f"{english[first.key]}: {', '.join(first.items)}. ")
    assert all(item in label for area in profile.stack for item in area.items)


def test_a_technology_too_long_for_the_card_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    first: Area = profile.stack[0]
    long: str = (
        "A technology whose name is far too long to be written on one line of the"
        " narrow picture, or of the wide one, whatever the size of its type"
    )
    changed: Profile = replace(
        profile, stack=(replace(first, items=(long,)), *profile.stack[1:])
    )
    found: list[str] = problems(code="en", profile=changed, entries=english)
    assert len(found) == len(LAYOUTS)
    assert found[0].startswith(
        f"profile.toml: [[stack]] {first.key}: 'A technology whose name"
    )
    assert found[0].endswith(
        f" pixels, a line of the wide picture has {SHAPES['wide'].room}"
    )
    assert found[1].endswith(
        f" pixels, a line of the narrow picture has {SHAPES['narrow'].room}"
    )


def test_a_word_too_long_for_the_name_of_an_area_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    entries: dict[str, Any] = texts["fr"]["stack"] | {
        "cloud": "Infrastructures-infonuagiques-et-bases-de-données-relationnelles"
    }
    found: list[str] = problems(code="fr", profile=profile, entries=entries)
    assert len(found) == len(LAYOUTS)
    assert found[0].startswith("fr.toml: [stack] cloud: 'Infrastructures-infonuagiques")
    assert found[0].endswith(
        f" the name of an area has {SHAPES['wide'].label_room} in the wide picture"
    )
    assert found[1].endswith(
        f" the name of an area has {SHAPES['narrow'].label_room} in the narrow picture"
    )
