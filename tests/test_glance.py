from typing import Any

import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.content import Profile, Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, PALETTES, THEMES
from tools.glance import (
    SHAPES,
    Word,
    label_of,
    lines_of,
    problems,
    render,
    size_of,
    words_of,
)
from tools.languages import DEFAULT

STATEMENT = "Based in *Paris.* Open to *on-site or remote* roles."


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture(scope="module")
def texts() -> dict[str, Texts]:
    return load_all_texts()


@pytest.fixture(scope="module")
def english(texts: dict[str, Texts]) -> dict[str, Any]:
    return texts[DEFAULT.code]["glance"]


def test_the_statements_of_the_repository_can_be_drawn(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, tables in texts.items():
        assert problems(code=code, profile=profile, entries=tables["glance"]) == []


def test_the_words_between_two_marks_are_bright() -> None:
    words: list[Word] = words_of(statement=STATEMENT)
    assert [word.letters for word in words if word.bright] == [
        "Paris.",
        "on-site",
        "or",
        "remote",
    ]
    assert [word.letters for word in words if not word.bright] == [
        "Based",
        "in",
        "Open",
        "to",
        "roles.",
    ]


def test_a_screen_reader_is_given_the_statement_without_its_marks(
    english: dict[str, Any],
) -> None:
    assert label_of(entries={"statement": STATEMENT}) == (
        "Based in Paris. Open to on-site or remote roles."
    )
    svg: str = render(
        profile=load_profile(), entries=english, theme="light", layout="wide"
    )
    assert title(svg=svg) == label_of(entries=english)
    assert "*" not in label_of(entries=english)


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_a_picture_writes_the_statement_line_by_line(
    theme: str, layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    for tables in texts.values():
        entries: dict[str, Any] = tables["glance"]
        svg: str = render(profile=profile, entries=entries, theme=theme, layout=layout)
        lines: list[list[Word]] = lines_of(entries=entries, shape=SHAPES[layout])
        assert written(svg=svg) == [
            " ".join(word.letters for word in line) for line in lines
        ]
        assert " ".join(written(svg=svg)) == label_of(entries=entries)
        width, height = size_of(entries=entries, layout=layout)
        assert parsed(svg=svg).attrib["viewBox"] == f"0 0 {width} {height}"
        assert height == (
            SHAPES[layout].top
            + (len(lines) - 1) * SHAPES[layout].leading
            + SHAPES[layout].bottom
        )


def test_the_lines_have_about_one_width(english: dict[str, Any]) -> None:
    wide: list[list[Word]] = lines_of(entries=english, shape=SHAPES["wide"])
    narrow: list[list[Word]] = lines_of(entries=english, shape=SHAPES["narrow"])
    assert len(narrow) > len(wide) > 1
    # no last word alone
    assert min(len(line) for line in (*wide, *narrow)) > 1


@pytest.mark.parametrize("layout", LAYOUTS)
def test_every_line_is_in_the_middle_of_the_card(
    layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    shape = SHAPES[layout]
    for code, tables in texts.items():
        svg: str = render(
            profile=profile, entries=tables["glance"], theme="dark", layout=layout
        )
        for left, right in spans(svg=svg):
            assert left >= shape.margin, code
            assert right <= shape.width - shape.margin, code
            assert (left + right) / 2 == pytest.approx(shape.width / 2, abs=0.3), code
        ((left, top, right, bottom),) = boxes(svg=svg)
        assert (left, top) == (0, 0)
        assert (right, bottom) == size_of(entries=tables["glance"], layout=layout)


@pytest.mark.parametrize("theme", THEMES)
def test_the_bright_words_are_in_ink_the_others_in_gray(
    theme: str, profile: Profile
) -> None:
    svg: str = render(
        profile=profile, entries={"statement": STATEMENT}, theme=theme, layout="wide"
    )
    root = parsed(svg=svg)
    background = root.find(f"{SVG}g/{SVG}rect")
    assert background is not None
    assert background.attrib["fill"] == PALETTES[theme].canvas
    # the words that follow one another in one light are one <text>
    assert [(node.text, node.attrib["fill"]) for node in root.iter(f"{SVG}text")] == [
        ("Based in", PALETTES[theme].faint),
        ("Paris.", PALETTES[theme].ink),
        ("Open to", PALETTES[theme].faint),
        ("on-site or remote", PALETTES[theme].ink),
        ("roles.", PALETTES[theme].faint),
    ]
    assert "<tspan" not in svg


def test_a_mark_that_nothing_closes_is_reported(profile: Profile) -> None:
    entries: dict[str, Any] = {"statement": "Based in *Paris. Open to roles."}
    assert problems(code="fr", profile=profile, entries=entries) == [
        "fr.toml: [glance] statement: a '*' opens bright words that no '*' closes"
    ]


def test_a_mark_inside_a_word_is_reported(profile: Profile) -> None:
    # the picture would write the two halves of the word apart
    entries: dict[str, Any] = {"statement": "Builds data *pipe*lines and agents."}
    assert problems(code="fr", profile=profile, entries=entries) == [
        "fr.toml: [glance] statement: a '*' is inside a word, put it before or after"
    ]


def test_a_word_too_long_for_a_line_is_reported(profile: Profile) -> None:
    word: str = "Donaudampfschifffahrtsgesellschaftskapitän"
    found: list[str] = problems(
        code="en", profile=profile, entries={"statement": f"Based in *{word}* today."}
    )
    (reported,) = found
    assert reported.startswith(f"en.toml: [glance] statement: '{word}' needs ")
    assert reported.endswith(" pixels, a line of the narrow picture has 316")
