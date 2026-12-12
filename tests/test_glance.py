from copy import deepcopy
import math
from typing import Any

import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.content import Profile, Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, THEMES
from tools.glance import (
    SHAPES,
    Shape,
    captions_of,
    label_of,
    problems,
    render,
    size_of,
    tile_height,
)
from tools.languages import DEFAULT


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture(scope="module")
def texts() -> dict[str, Texts]:
    return load_all_texts()


@pytest.fixture
def english(texts: dict[str, Texts]) -> dict[str, Any]:
    # copied for each test: a test changes a figure to see what is reported
    return deepcopy(texts[DEFAULT.code]["highlights"])


def test_the_figures_of_the_repository_fit_their_tiles(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, tables in texts.items():
        assert problems(code=code, profile=profile, entries=tables["highlights"]) == []


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_a_picture_has_a_tile_for_each_figure(
    theme: str, layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    for tables in texts.values():
        entries: dict[str, Any] = tables["highlights"]
        svg: str = render(profile=profile, entries=entries, theme=theme, layout=layout)
        root = parsed(svg=svg)
        width, height = size_of(profile=profile, entries=entries, layout=layout)
        assert root.attrib["viewBox"] == f"0 0 {width} {height}"
        # each tile cuts its own light: a name per tile
        assert [node.attrib["id"] for node in root.iter(f"{SVG}clipPath")] == [
            f"tile-{position}" for position in range(len(profile.highlights))
        ]


@pytest.mark.parametrize("layout", LAYOUTS)
def test_the_tiles_have_one_size_and_fill_the_width(
    layout: str, profile: Profile, english: dict[str, Any]
) -> None:
    shape: Shape = SHAPES[layout]
    svg: str = render(profile=profile, entries=english, theme="light", layout=layout)
    # a tile is drawn twice: its background, and the edge its light is cut at
    tiles: list[tuple[float, float, float, float]] = list(dict.fromkeys(boxes(svg=svg)))
    assert len(tiles) == len(profile.highlights)
    assert (
        len({(right - left, bottom - top) for left, top, right, bottom in tiles}) == 1
    )
    assert len({left for left, _, _, _ in tiles}) == shape.columns
    assert min(left for left, _, _, _ in tiles) == 0
    assert max(right for _, _, right, _ in tiles) == shape.width


def test_the_narrow_picture_has_two_tiles_per_row(
    profile: Profile, english: dict[str, Any]
) -> None:
    shape: Shape = SHAPES["narrow"]
    tile: int = tile_height(
        captions=captions_of(profile=profile, entries=english, shape=shape), shape=shape
    )
    rows: int = math.ceil(len(profile.highlights) / 2)
    assert size_of(profile=profile, entries=english, layout="narrow") == (
        shape.width,
        rows * tile + (rows - 1) * shape.gap,
    )
    wide: Shape = SHAPES["wide"]
    assert size_of(profile=profile, entries=english, layout="wide") == (
        wide.width,
        tile_height(
            captions=captions_of(profile=profile, entries=english, shape=wide),
            shape=wide,
        ),
    )


@pytest.mark.parametrize("layout", LAYOUTS)
def test_a_tile_writes_its_figure_then_its_line(
    layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    for tables in texts.values():
        entries: dict[str, Any] = tables["highlights"]
        svg: str = render(profile=profile, entries=entries, theme="dark", layout=layout)
        assert " ".join(written(svg=svg)) == " ".join(
            f"{entries[key]['figure']} {entries[key]['caption']}"
            for key in profile.highlights
        )


@pytest.mark.parametrize("layout", LAYOUTS)
def test_the_lines_stay_inside_their_tile(
    layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    shape: Shape = SHAPES[layout]
    for code, tables in texts.items():
        svg: str = render(
            profile=profile, entries=tables["highlights"], theme="light", layout=layout
        )
        for left, right in spans(svg=svg):
            # a line begins at the inner edge of its tile
            assert left % (shape.tile + shape.gap) == pytest.approx(shape.pad), code
            assert right - left <= shape.room + 0.1, code


def test_the_title_reads_the_figures(profile: Profile, english: dict[str, Any]) -> None:
    label: str = label_of(profile=profile, entries=english)
    svg: str = render(profile=profile, entries=english, theme="light", layout="wide")
    assert title(svg=svg) == label
    first: dict[str, str] = english[profile.highlights[0]]
    assert label.startswith(f"{first['figure']}: {first['caption']}. ")
    assert label.count(": ") == len(profile.highlights)


def test_a_figure_too_wide_for_a_tile_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    english["projects"]["figure"] = "10 repositories"
    found: list[str] = problems(code="en", profile=profile, entries=english)
    assert len(found) == len(LAYOUTS)
    assert found[0].startswith(
        "en.toml: [highlights] projects: '10 repositories' needs "
    )
    assert found[0].endswith(" pixels, a tile of the wide picture has 164")
    assert found[1].endswith(" pixels, a tile of the narrow picture has 142")


def test_a_word_too_long_for_a_tile_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    english["studies"]["caption"] = "at a_place_whose_name_cannot_be_broken_in_two"
    found: list[str] = problems(code="en", profile=profile, entries=english)
    assert len(found) == len(LAYOUTS)
    assert all(
        line.startswith(
            "en.toml: [highlights] studies: 'a_place_whose_name_cannot_be_broken_in_two'"
        )
        for line in found
    )
