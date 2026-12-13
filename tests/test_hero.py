from dataclasses import replace
from typing import Any

import pytest

from tests.pictures import SVG, boxes, parsed, spans, title, written
from tools.content import Profile, Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, PALETTES, THEMES
from tools.hero import (
    BEAM,
    SHAPES,
    Plan,
    label_of,
    plan_of,
    problems,
    render,
    size_of,
)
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
            *plan.headline,
            *plan.facts,
            *plan.skills,
        ]
        assert " · ".join(plan.facts) == " · ".join(entries["facts"])
        assert " · ".join(plan.skills) == " · ".join(profile.skills)


@pytest.mark.parametrize("layout", LAYOUTS)
def test_the_roles_are_the_headline_one_to_a_row(
    layout: str, profile: Profile, english: dict[str, Any]
) -> None:
    plan: Plan = plan_of(profile=profile, entries=english, layout=layout)
    assert plan.headline == profile.roles
    # as profile.toml writes them: a role is not a sentence, it has no period
    assert not [role for role in plan.headline if role.endswith(".")]


def test_a_role_more_is_a_row_more(profile: Profile, english: dict[str, Any]) -> None:
    longer: Profile = replace(profile, roles=(*profile.roles, "ML Engineer"))
    shape = SHAPES["narrow"]
    before: Plan = plan_of(profile=profile, entries=english, layout="narrow")
    after: Plan = plan_of(profile=longer, entries=english, layout="narrow")
    assert after.headline == longer.roles
    assert after.height - before.height == shape.headline_leading


def test_the_facts_share_a_line_where_they_fit(
    profile: Profile, english: dict[str, Any]
) -> None:
    # facts of the test, not the ones of the page: short ones, then three that a
    # computer writes on one line and a phone one under the other
    short: dict[str, Any] = {**english, "facts": ["One", "Two", "Three"]}
    long: dict[str, Any] = {
        **english,
        "facts": [
            "Computer Science Engineer",
            "A School of Engineering in Paris",
            "Three years in an insurance company",
        ],
    }
    for layout in LAYOUTS:
        plan: Plan = plan_of(profile=profile, entries=short, layout=layout)
        assert plan.facts == ("One · Two · Three",)
    wide: Plan = plan_of(profile=profile, entries=long, layout="wide")
    narrow: Plan = plan_of(profile=profile, entries=long, layout="narrow")
    assert wide.facts == (" · ".join(long["facts"]),)
    assert narrow.facts == tuple(long["facts"])


def test_the_skills_are_spread_over_their_lines(
    profile: Profile, english: dict[str, Any]
) -> None:
    wide: Plan = plan_of(profile=profile, entries=english, layout="wide")
    narrow: Plan = plan_of(profile=profile, entries=english, layout="narrow")
    assert wide.skills == (" · ".join(profile.skills),)
    assert len(narrow.skills) > 1
    # no skill is left alone on the last line
    assert min(line.count(" · ") for line in narrow.skills) > 0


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
    assert fills[english["status"]] == PALETTES[theme].ink
    assert fills[f"· {english['place']}"] == PALETTES[theme].muted
    assert fills[" · ".join(english["facts"])] == PALETTES[theme].muted
    assert fills[" · ".join(profile.skills)] == PALETTES[theme].faint
    assert f'fill="{PALETTES[theme].live}"' in svg


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("theme", THEMES)
def test_the_roles_are_written_in_one_ink(
    theme: str, layout: str, profile: Profile, english: dict[str, Any]
) -> None:
    svg: str = render(profile=profile, entries=english, theme=theme, layout=layout)
    root = parsed(svg=svg)
    plan: Plan = plan_of(profile=profile, entries=english, layout=layout)
    fills: dict[str | None, str] = {
        node.text: node.attrib["fill"] for node in root.iter(f"{SVG}text")
    }
    # no role is brighter than another: the three have the ink of the name
    assert {fills[line] for line in plan.headline} == {PALETTES[theme].ink}
    # the only gradient left along a line is the light at the foot of the card
    assert [node.attrib["id"] for node in root.iter(f"{SVG}linearGradient")] == [BEAM]


@pytest.mark.parametrize("layout", LAYOUTS)
def test_a_light_fades_at_the_foot_of_the_card(
    layout: str, profile: Profile, english: dict[str, Any]
) -> None:
    svg: str = render(profile=profile, entries=english, theme="dark", layout=layout)
    shape = SHAPES[layout]
    width, height = size_of(profile=profile, entries=english, layout=layout)
    _, hairline = boxes(svg=svg)
    left, top, right, bottom = hairline
    assert (right - left, bottom - top) == (shape.beam, 1)
    # in the middle of the card, under the last line
    assert (left + right) / 2 == width / 2
    assert (top + bottom) / 2 == height - shape.beam_rise
    halo = parsed(svg=svg).find(f".//{SVG}ellipse")
    assert halo is not None
    assert float(halo.attrib["cy"]) + float(halo.attrib["ry"]) <= height


def test_the_title_says_every_word_of_the_picture(
    profile: Profile, english: dict[str, Any]
) -> None:
    label: str = label_of(profile=profile, entries=english)
    svg: str = render(profile=profile, entries=english, theme="light", layout="narrow")
    assert title(svg=svg) == label
    words: list[str] = [
        profile.name,
        *profile.roles,
        *profile.skills,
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
    canvas: str = PALETTES["dark"].canvas
    assert f'rx="{SHAPES["wide"].radius}" fill="{canvas}"' in rounded
    assert f'rx="0" fill="{canvas}"' in square


def test_a_name_too_long_for_its_pictures_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    long: Profile = replace(profile, name="Dmytro Oleksandrovych Palahin-Kovalenko")
    found: list[str] = problems(code="en", profile=long, entries=english)
    # the name is small type: it is the narrow picture that it leaves first
    (reported,) = found
    assert reported.startswith(
        "the name: 'Dmytro Oleksandrovych Palahin-Kovalenko' needs "
    )
    assert reported.endswith(" pixels, the narrow picture has 320")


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


def test_a_role_or_a_skill_too_wide_is_reported(
    profile: Profile, english: dict[str, Any]
) -> None:
    crowded: Profile = replace(
        profile,
        roles=(*profile.roles, "ML Engineer", "Platform Engineer"),
    )
    found: list[str] = problems(code="en", profile=crowded, entries=english)
    # a role more is a row more, not a line too wide
    assert found == []

    role: str = "Machine Learning Platform Engineer"
    long: Profile = replace(profile, roles=(*profile.roles, role))
    found = problems(code="en", profile=long, entries=english)
    assert len(found) == len(LAYOUTS)
    assert all(line.startswith(f"the role: '{role}' needs ") for line in found)

    skill: str = "Everything a modern data platform runs on in production"
    wordy: Profile = replace(profile, skills=(*profile.skills, skill))
    found = problems(code="en", profile=wordy, entries=english)
    assert len(found) == 1
    assert found[0].startswith(f"the skill: '{skill}' needs ")
    assert found[0].endswith(" pixels, the narrow picture has 320")
