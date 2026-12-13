from dataclasses import replace
from typing import Any

import pytest

from tests.pictures import SVG, boxes, lines, parsed, spans, title, written
from tools.content import Profile, Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, PALETTES, THEMES
from tools.glance import (
    SHAPES,
    Fact,
    Plan,
    facts_of,
    label_of,
    plan_of,
    problems,
    render,
    sentence_of,
    size_of,
)
from tools.languages import DEFAULT

WORD = "Donaudampfschifffahrtsgesellschaftskapitän"


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture(scope="module")
def texts() -> dict[str, Texts]:
    return load_all_texts()


@pytest.fixture
def english() -> dict[str, Any]:
    # read again for each test: some of them change an entry
    return load_all_texts()[DEFAULT.code]["glance"]


def test_the_blocks_of_the_repository_can_be_drawn(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, tables in texts.items():
        assert problems(code=code, profile=profile, entries=tables["glance"]) == []


def test_a_screen_reader_is_given_the_sentence_then_each_fact(
    profile: Profile, english: dict[str, Any]
) -> None:
    # words of the test, not the ones of the page: a change of the page keeps the test
    two: Profile = replace(profile, glance=("place", "degree"))
    entries: dict[str, Any] = {
        "statement": "Builds pipelines",
        "place": {"label": "Based in", "lines": ["Paris,", "France"]},
        "degree": {"label": "Degree", "lines": ["Engineering"]},
    }
    assert label_of(profile=two, entries=entries) == (
        "Builds pipelines. Based in: Paris, France. Degree: Engineering."
    )
    # the picture of the page says what its own words give
    svg: str = render(profile=profile, entries=english, theme="light", layout="wide")
    assert title(svg=svg) == label_of(profile=profile, entries=english)


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_a_picture_writes_the_sentence_then_the_facts(
    theme: str, layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    shape = SHAPES[layout]
    for tables in texts.values():
        entries: dict[str, Any] = tables["glance"]
        svg: str = render(profile=profile, entries=entries, theme=theme, layout=layout)
        facts: list[Fact] = facts_of(profile=profile, entries=entries, shape=shape)
        assert written(svg=svg) == [
            *sentence_of(entries=entries, shape=shape),
            *(line for fact in facts for line in (fact.label, *fact.lines)),
        ]
        width, height = size_of(profile=profile, entries=entries, layout=layout)
        assert parsed(svg=svg).attrib["viewBox"] == f"0 0 {width} {height}"
        # the card is the only box, as large as the picture
        assert boxes(svg=svg) == [(0, 0, width, height)]


def test_the_sentence_has_lines_of_about_one_width(texts: dict[str, Texts]) -> None:
    for code, tables in texts.items():
        wide: list[str] = sentence_of(entries=tables["glance"], shape=SHAPES["wide"])
        narrow: list[str] = sentence_of(
            entries=tables["glance"], shape=SHAPES["narrow"]
        )
        assert len(narrow) >= len(wide) > 1, code
        # no last word alone
        assert min(len(line.split()) for line in (*wide, *narrow)) > 1, code


def test_the_facts_are_the_ones_of_the_profile_in_their_order(
    profile: Profile, english: dict[str, Any]
) -> None:
    facts: list[Fact] = facts_of(profile=profile, entries=english, shape=SHAPES["wide"])
    assert [fact.label for fact in facts] == [
        english[key]["label"] for key in profile.glance
    ]
    # in a row, a fact has the lines its language gives it
    assert [fact.lines for fact in facts] == [
        tuple(english[key]["lines"]) for key in profile.glance
    ]


def test_the_facts_of_a_computer_are_a_row(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    shape = SHAPES["wide"]
    for code, tables in texts.items():
        entries: dict[str, Any] = tables["glance"]
        plan: Plan = plan_of(profile=profile, entries=entries, layout="wide")
        # one baseline for the names
        assert len({name_y for _, name_y in plan.places}) == 1, code
        lefts: list[float] = [left for left, _ in plan.places]
        rights: list[float] = [
            left + fact.width(shape)
            for left, fact in zip(lefts, plan.facts, strict=True)
        ]
        # the first fact begins where the sentence does, the last one ends where the
        # hairline does, and the room between two facts is the same
        assert lefts[0] == shape.pad, code
        assert rights[-1] == pytest.approx(shape.width - shape.pad), code
        rooms: list[float] = [
            after - before for before, after in zip(rights[:-1], lefts[1:], strict=True)
        ]
        assert rooms == pytest.approx([rooms[0]] * len(rooms)), code
        assert rooms[0] >= shape.gap, code


def test_the_facts_of_a_phone_are_one_under_the_other(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    shape = SHAPES["narrow"]
    for code, tables in texts.items():
        entries: dict[str, Any] = tables["glance"]
        plan: Plan = plan_of(profile=profile, entries=entries, layout="narrow")
        assert [left for left, _ in plan.places] == [shape.pad] * len(plan.facts), code
        names: list[int] = [name_y for _, name_y in plan.places]
        assert names == sorted(set(names)), code
        svg: str = render(
            profile=profile, entries=entries, theme="dark", layout="narrow"
        )
        for left, right in spans(svg=svg):
            assert left == shape.pad, code
            assert right <= shape.width - shape.pad, code


def test_a_fact_alone_on_its_row_takes_as_few_lines_as_it_needs(
    profile: Profile, english: dict[str, Any]
) -> None:
    assert english["languages"]["lines"] == ["French, English,", "Ukrainian, Russian"]
    facts: dict[str, Fact] = {
        fact.label: fact
        for fact in facts_of(profile=profile, entries=english, shape=SHAPES["narrow"])
    }
    assert facts["Languages"].lines == ("French, English, Ukrainian, Russian",)


@pytest.mark.parametrize("layout", LAYOUTS)
def test_a_picture_is_as_high_as_its_lines(
    layout: str, profile: Profile, english: dict[str, Any]
) -> None:
    shape = SHAPES[layout]
    svg: str = render(profile=profile, entries=english, theme="dark", layout=layout)
    _, height = size_of(profile=profile, entries=english, layout=layout)
    baselines: list[float] = [float(line[0].attrib["y"]) for line in lines(svg=svg)]
    assert height == max(baselines) + shape.bottom
    assert min(baselines) == shape.top


@pytest.mark.parametrize("theme", THEMES)
def test_a_name_is_gray_and_its_words_are_in_ink(
    theme: str, profile: Profile, english: dict[str, Any]
) -> None:
    shape = SHAPES["wide"]
    palette = PALETTES[theme]
    root = parsed(
        svg=render(profile=profile, entries=english, theme=theme, layout="wide")
    )
    background = root.find(f"{SVG}g/{SVG}rect")
    assert background is not None
    assert background.attrib["fill"] == palette.canvas
    names: set[str] = {english[key]["label"] for key in profile.glance}
    for node in root.iter(f"{SVG}text"):
        assert node.attrib["fill"] == (
            palette.muted if node.text in names else palette.ink
        )
    # one hairline between the sentence and the facts, as wide as the room
    (rule,) = root.iter(f"{SVG}line")
    assert rule.attrib["stroke"] == palette.hairline
    assert (float(rule.attrib["x1"]), float(rule.attrib["x2"])) == (
        shape.pad,
        shape.width - shape.pad,
    )
    assert rule.attrib["y1"] == rule.attrib["y2"]


def test_a_fact_without_its_words_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    english["mode"] = {"label": "Open to", "lines": []}
    english["degree"] = "Engineering"
    assert problems(code="fr", profile=profile, entries=english) == [
        "fr.toml: [glance] mode: a fact is a 'label' and its 'lines', one at least",
        "fr.toml: [glance] degree: a fact is a 'label' and its 'lines', one at least",
    ]


def test_facts_too_wide_for_a_row_are_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    english["languages"]["lines"] = [
        "French, English, Ukrainian, Russian, German, Spanish, Italian, Polish"
    ]
    (reported,) = problems(code="en", profile=profile, entries=english)
    assert reported.startswith("en.toml: [glance]: the facts need ")
    assert reported.endswith(" pixels side by side, the wide picture has 768")


def test_a_word_too_long_for_a_line_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    english["statement"] = f"Builds {WORD} and agents"
    (reported,) = problems(code="en", profile=profile, entries=english)
    assert reported.startswith(f"en.toml: [glance]: '{WORD}' needs ")
    assert reported.endswith(" pixels, a line of the narrow picture has 316")


def test_a_word_of_a_fact_too_long_for_a_phone_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    # twice the word: one under the other, the words of a fact are smaller
    english["place"]["lines"] = [WORD + WORD]
    row, word = problems(code="en", profile=profile, entries=english)
    assert row.startswith("en.toml: [glance]: the facts need ")
    assert word.startswith(f"en.toml: [glance]: '{WORD}{WORD}' needs ")
    assert word.endswith(" pixels, a line of the narrow picture has 316")
