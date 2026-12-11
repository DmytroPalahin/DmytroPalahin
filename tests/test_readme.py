from copy import deepcopy
import re

import pytest

from tools import readme
from tools.content import Profile, Texts, load_all_texts, load_profile
from tools.languages import DEFAULT, LANGUAGES

SECTIONS: tuple[str, ...] = ("projects", "experience", "stack", "practices", "contact")


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture(scope="module")
def texts() -> dict[str, Texts]:
    return load_all_texts()


@pytest.fixture(scope="module")
def pages(profile: Profile, texts: dict[str, Texts]) -> dict[str, str]:
    """The README of every language, by language code."""
    return {
        language.code: readme.render(
            language=language, profile=profile, texts=texts[language.code]
        )
        for language in LANGUAGES
    }


def skeleton(page: str) -> list[str]:
    """What a page is made of, without its sentences: the kind of each line."""
    kinds: list[str] = []
    for line in page.splitlines():
        first: str = line.strip().split(" ", maxsplit=1)[0]
        marks: bool = first in ("", "##", "###", "-", "|") or first.startswith("<")
        kinds.append(first if marks else "text")
    return kinds


def test_every_language_has_the_same_structure(pages: dict[str, str]) -> None:
    for code, page in pages.items():
        assert skeleton(page=page) == skeleton(page=pages[DEFAULT.code]), code


def test_a_page_has_its_sections_in_order(
    pages: dict[str, str], texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        assert re.findall(r"^## (.+)$", page, flags=re.MULTILINE) == [
            texts[code]["headings"][section] for section in SECTIONS
        ]


def test_the_projects_have_a_title_for_each_group(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        assert re.findall(r"^### (.+)$", page, flags=re.MULTILINE) == [
            *(texts[code]["groups"][group.key] for group in profile.groups),
            texts[code]["headings"]["more"],
        ]


def test_every_repository_is_linked_once_under_its_name(
    pages: dict[str, str], profile: Profile
) -> None:
    for page in pages.values():
        for repo in profile.repos:
            assert page.count(f"[{repo}]({profile.repo_url(repo=repo)})") == 1


def test_a_project_is_followed_by_its_technologies(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        for project in profile.projects:
            assert (
                f"- **[{project.repo}]({profile.repo_url(repo=project.repo)})** — "
                f"{texts[code]['projects'][project.repo]}"
                f"<br><sub>{' · '.join(project.stack)}</sub>\n"
            ) in page


def test_another_repository_takes_one_line(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        for repo in profile.more:
            assert (
                f"\n- [{repo}]({profile.repo_url(repo=repo)}) — "
                f"{texts[code]['more'][repo]}\n"
            ) in page


def test_the_picture_follows_the_theme_and_the_width(pages: dict[str, str]) -> None:
    page: str = pages["fr"]
    block: str = page[: page.index("</picture>")]
    assert page.startswith("<picture>\n")
    assert re.findall(r'<source media="([^"]*)" srcset="([^"]*)">', block) == [
        (
            "(max-width: 640px) and (prefers-color-scheme: dark)",
            "assets/hero/fr-dark-narrow.svg",
        ),
        ("(max-width: 640px)", "assets/hero/fr-light-narrow.svg"),
        ("(prefers-color-scheme: dark)", "assets/hero/fr-dark.svg"),
    ]
    assert '  <img src="assets/hero/fr-light.svg" width="100%" alt="' in block


def test_the_picture_is_the_only_image(pages: dict[str, str]) -> None:
    for page in pages.values():
        assert page.count("<img") == 1
        assert "![" not in page
        assert "shields.io" not in page


def test_the_alternative_text_is_escaped(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    changed: Texts = deepcopy(texts[DEFAULT.code])
    changed["hero"]["alt"] = 'Data "pipelines" & <tools>'
    page: str = readme.render(language=DEFAULT, profile=profile, texts=changed)
    assert 'alt="Data &quot;pipelines&quot; &amp; &lt;tools&gt;">' in page


def test_the_languages_link_one_another(pages: dict[str, str]) -> None:
    for language in LANGUAGES:
        page: str = pages[language.code]
        assert f"<b>{language.name}</b>" in page
        for other in LANGUAGES:
            link: str = f'<a href="{other.readme.name}">{other.name}</a>'
            assert (link in page) == (other != language)


def test_every_proof_has_its_address(pages: dict[str, str], profile: Profile) -> None:
    for page in pages.values():
        assert not re.search(r"\{[a-z_]*\}", page)
        assert "]()" not in page
        for address in profile.evidence.values():
            assert f"]({address})" in page


def test_a_mission_is_followed_by_its_technologies(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        for mission in profile.missions:
            assert (
                f"- {texts[code]['experience'][mission.key]}"
                f"<br><sub>{' · '.join(mission.stack)}</sub>\n"
            ) in page


def test_the_stack_has_a_row_for_each_area(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        rows: list[str] = [line for line in page.splitlines() if line.startswith("|")]
        labels: Texts = texts[code]
        assert rows == [
            f"| {labels['stack']['area']} | {labels['stack']['technologies']} |",
            "| --- | --- |",
            *(
                f"| {labels['stack'][area.key]} | {' · '.join(area.items)} |"
                for area in profile.stack
            ),
        ]


def test_the_cv_is_the_one_of_the_language(
    pages: dict[str, str], profile: Profile
) -> None:
    assert f"({profile.cv['fr']})" in pages["fr"]
    for code in ("en", "ru", "ua"):
        assert f"({profile.cv['en']})" in pages[code]
        assert profile.cv["fr"] not in pages[code]


def test_the_contacts_are_on_the_last_line(
    pages: dict[str, str], profile: Profile
) -> None:
    for page in pages.values():
        last: str = page.splitlines()[-1]
        assert f"(mailto:{profile.links['email']})" in last
        assert f"({profile.links['linkedin']})" in last
        assert f"({profile.links['telegram']})" in last


def test_a_page_is_clean_markdown(pages: dict[str, str]) -> None:
    for page in pages.values():
        lines: list[str] = page.splitlines()
        assert page.endswith("\n")
        assert not page.endswith("\n\n")
        assert "\n\n\n" not in page
        assert "\t" not in page
        assert all(line == line.rstrip() for line in lines)
