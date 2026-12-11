from dataclasses import replace
from typing import Any

import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.content import Area, Profile, Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, THEMES
from tools.languages import DEFAULT
from tools.stack import SHAPES, Block, Shape, label_of, problems, render, size_of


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
        assert " ".join(written(svg=svg)) == " ".join(
            f"{entries[area.key]} {' '.join(area.items)}" for area in profile.stack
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


@pytest.mark.parametrize("layout", LAYOUTS)
def test_every_technology_has_its_capsule_inside_the_card(
    layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    shape: Shape = SHAPES[layout]
    for code, tables in texts.items():
        svg: str = render(
            profile=profile, entries=tables["stack"], theme="dark", layout=layout
        )
        width, height = size_of(profile=profile, entries=tables["stack"], layout=layout)
        # the card itself is as wide as the picture
        capsules: list[tuple[float, float, float, float]] = [
            box for box in boxes(svg=svg) if box[2] - box[0] < width
        ]
        assert len(capsules) == sum(len(area.items) for area in profile.stack), code
        for left, top, right, bottom in capsules:
            # in the wide picture the names have the column on the left
            assert shape.pad + shape.column <= left, code
            assert right <= width - shape.pad, code
            assert shape.pad <= top, code
            assert bottom <= height - shape.pad, code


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


def test_a_name_beside_its_capsules_adds_no_height() -> None:
    shape: Shape = SHAPES["wide"]
    one_row: Block = Block(label=("AI and machine", "learning"), rows=(("LLMs",),))
    assert one_row.pills_top(shape) == 0
    # a name of two lines is higher than one row of capsules
    assert one_row.height(shape) == 2 * shape.label_leading
    two_rows: Block = Block(label=("Languages",), rows=(("Python",), ("SQL",)))
    assert two_rows.height(shape) == shape.pill.height_of(rows=2)


def test_a_name_above_its_capsules_adds_its_lines() -> None:
    shape: Shape = SHAPES["narrow"]
    block: Block = Block(label=("Languages",), rows=(("Python",), ("SQL",)))
    assert block.pills_top(shape) == shape.label_leading + shape.label_gap
    assert block.height(shape) == (
        shape.label_leading + shape.label_gap + shape.pill.height_of(rows=2)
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
        "A technology whose name is far too long to be written in one capsule of"
        " the narrow picture, or of the wide one, whatever the size of its type"
    )
    changed: Profile = replace(
        profile, stack=(replace(first, items=(long,)), *profile.stack[1:])
    )
    found: list[str] = problems(code="en", profile=changed, entries=english)
    assert len(found) == len(LAYOUTS)
    assert found[0].startswith(
        f"profile.toml: [[stack]] {first.key}: the capsule 'A technology whose name"
    )
    assert found[0].endswith(" pixels, the wide picture has 612")
    assert found[1].endswith(" pixels, the narrow picture has 320")


def test_a_word_too_long_for_the_name_of_an_area_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    entries: dict[str, Any] = texts["fr"]["stack"] | {
        "cloud": "Infrastructures-infonuagiques-et-bases-de-données-relationnelles"
    }
    found: list[str] = problems(code="fr", profile=profile, entries=entries)
    assert len(found) == len(LAYOUTS)
    assert found[0].startswith("fr.toml: [stack] cloud: 'Infrastructures-infonuagiques")
    assert found[0].endswith(" the name of an area has 160 in the wide picture")
    assert found[1].endswith(" the name of an area has 320 in the narrow picture")
