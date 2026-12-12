from dataclasses import replace
from typing import Any

import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.content import Profile, Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, PALETTES, THEMES
from tools.hero import SHAPES, Plan, label_of, plan_of, problems, render, size_of
from tools.languages import DEFAULT


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture(scope="module")
def texts() -> dict[str, Texts]:
    return load_all_texts()


@pytest.fixture(scope="module")
def english(texts: dict[str, Texts]) -> dict[str, Any]:
    return texts[DEFAULT.code]["hero"]


def test_the_lines_of_the_repository_fit_their_pictures(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, tables in texts.items():
        assert problems(code=code, profile=profile, entries=tables["hero"]) == []


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_a_picture_has_the_size_its_lines_give_it(
    theme: str, layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    for tables in texts.values():
        svg: str = render(
            profile=profile, entries=tables["hero"], theme=theme, layout=layout
        )
        width, height = size_of(profile=profile, entries=tables["hero"], layout=layout)
        assert width == SHAPES[layout].width
        assert parsed(svg=svg).attrib["viewBox"] == f"0 0 {width} {height}"


def test_the_wide_picture_is_twice_as_wide_as_it_is_high(
    profile: Profile, english: dict[str, Any]
) -> None:
    # the shape of a social preview: see tools.social
    assert size_of(profile=profile, entries=english, layout="wide") == (880, 440)


@pytest.mark.parametrize("layout", LAYOUTS)
def test_a_picture_says_who_i_am_from_the_top(
    layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    for tables in texts.values():
        entries: dict[str, Any] = tables["hero"]
        plan: Plan = plan_of(profile=profile, entries=entries, layout=layout)
        svg: str = render(
            profile=profile, entries=entries, theme="light", layout=layout
        )
        assert written(svg=svg) == [
            f"{entries['status']} · {entries['place']}",
            profile.name,
            " · ".join(profile.roles),
            *profile.pills,
            *plan.facts,
        ]
        assert " · ".join(plan.facts) == " · ".join(entries["facts"])


def test_the_facts_share_a_line_where_they_fit(
    profile: Profile, english: dict[str, Any]
) -> None:
    wide: Plan = plan_of(profile=profile, entries=english, layout="wide")
    narrow: Plan = plan_of(profile=profile, entries=english, layout="narrow")
    assert wide.facts == (" · ".join(english["facts"]),)
    assert narrow.facts == tuple(english["facts"])


def test_the_capsules_are_spread_over_their_rows(
    profile: Profile, english: dict[str, Any]
) -> None:
    wide: Plan = plan_of(profile=profile, entries=english, layout="wide")
    narrow: Plan = plan_of(profile=profile, entries=english, layout="narrow")
    assert len(narrow.rows) > len(wide.rows)
    for plan in (wide, narrow):
        assert tuple(word for row in plan.rows for word in row) == profile.pills
        # no capsule is left alone on the last row
        assert min(len(row) for row in plan.rows) > 1


@pytest.mark.parametrize("layout", LAYOUTS)
def test_everything_stays_inside_the_card(
    layout: str, profile: Profile, texts: dict[str, Texts]
) -> None:
    margin: int = SHAPES[layout].margin
    for code, tables in texts.items():
        svg: str = render(
            profile=profile, entries=tables["hero"], theme="dark", layout=layout
        )
        width, height = size_of(profile=profile, entries=tables["hero"], layout=layout)
        for left, right in spans(svg=svg):
            assert margin <= left, code
            assert right <= width - margin, code
        for left, top, right, bottom in boxes(svg=svg):
            assert min(left, top) >= 0, code
            assert right <= width, code
            assert bottom <= height, code


@pytest.mark.parametrize("theme", THEMES)
def test_a_picture_is_drawn_in_the_colours_of_its_theme(
    theme: str, profile: Profile, english: dict[str, Any]
) -> None:
    svg: str = render(profile=profile, entries=english, theme=theme, layout="wide")
    root = parsed(svg=svg)
    background = root.find(f"{SVG}g/{SVG}rect")
    assert background is not None
    assert background.attrib["fill"] == PALETTES[theme].canvas
    fills: dict[str | None, str] = {
        node.text: node.attrib["fill"] for node in root.iter(f"{SVG}text")
    }
    assert fills[profile.name] == PALETTES[theme].ink
    assert fills[f"· {english['place']}"] == PALETTES[theme].muted
    # the dot between two roles is gray, the roles are not
    assert fills["·"] == PALETTES[theme].muted
    assert fills[profile.roles[0]] == PALETTES[theme].ink
    assert f'fill="{PALETTES[theme].live}"' in svg


def test_the_title_says_every_word_of_the_picture(
    profile: Profile, english: dict[str, Any]
) -> None:
    label: str = label_of(profile=profile, entries=english)
    svg: str = render(profile=profile, entries=english, theme="light", layout="narrow")
    assert title(svg=svg) == label
    words: list[str] = [
        profile.name,
        *profile.roles,
        *profile.pills,
        english["status"],
        english["place"],
        *english["facts"],
    ]
    assert all(word in label for word in words)
    assert label.endswith(".")


def test_the_social_preview_is_the_wide_picture_without_its_corners(
    profile: Profile, english: dict[str, Any]
) -> None:
    rounded: str = render(profile=profile, entries=english, theme="dark", layout="wide")
    square: str = render(
        profile=profile,
        entries=english,
        theme="dark",
        layout="wide",
        square=True,
        shown_width=1280,
    )
    root = parsed(svg=square)
    assert root.attrib["viewBox"] == parsed(svg=rounded).attrib["viewBox"]
    assert (root.attrib["width"], root.attrib["height"]) == ("1280", "640")
    assert written(svg=square) == written(svg=rounded)
    assert f'rx="{SHAPES["wide"].radius}" fill="#000000"' in rounded
    assert 'rx="0" fill="#000000"' in square


def test_a_name_too_long_for_its_pictures_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    long: Profile = replace(profile, name="Dmytro Oleksandrovych Palahin-Kovalenko")
    found: list[str] = problems(code="en", profile=long, entries=english)
    assert len(found) == len(LAYOUTS)
    assert found[0].startswith(
        "the name: 'Dmytro Oleksandrovych Palahin-Kovalenko' needs "
    )
    assert found[0].endswith(" pixels, the wide picture has 768")
    assert found[1].endswith(" pixels, the narrow picture has 320")


def test_a_line_of_a_language_too_long_is_reported_with_its_file(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    entries: dict[str, Any] = texts["ua"]["hero"] | {
        "facts": [
            texts["ua"]["hero"]["facts"][0],
            "3 роки дуального навчання в Société Générale Assurances",
        ]
    }
    reported: str = (
        "ua.toml: [hero] facts: '3 роки дуального навчання в Société Générale"
        " Assurances' needs 349 pixels, the narrow picture has 320"
    )
    assert problems(code="ua", profile=profile, entries=entries) == [reported]


def test_a_status_too_long_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    entries: dict[str, Any] = english | {
        "status": "Open to opportunities in data engineering and applied AI"
    }
    found: list[str] = problems(code="en", profile=profile, entries=entries)
    assert found == [
        line for line in found if line.startswith("en.toml: [hero] status and place: '")
    ]
    assert found[-1].endswith(" pixels, the narrow picture has 320")


def test_roles_or_a_capsule_too_wide_are_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    crowded: Profile = replace(
        profile,
        roles=(*profile.roles, "Machine Learning Engineer", "Platform Engineer"),
    )
    found: list[str] = problems(code="en", profile=crowded, entries=english)
    assert len(found) == len(LAYOUTS)
    assert all(line.startswith("the roles: 'Data Engineer · ") for line in found)

    capsule: str = "Everything a modern data platform runs on in production"
    wordy: Profile = replace(profile, pills=(*profile.pills, capsule))
    reported: str = (
        f"the capsule: '{capsule}' needs {SHAPES['narrow'].pill.width_of(capsule)}"
        " pixels, the narrow picture has 320"
    )
    assert problems(code="en", profile=wordy, entries=english) == [reported]
