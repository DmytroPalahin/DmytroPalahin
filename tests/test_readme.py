import html
import re

import pytest

from tools import ROOT, glance, hero, readme, stack
from tools.content import Profile, Texts, load_all_texts, load_profile
from tools.languages import DEFAULT, LANGUAGES

SECTIONS: tuple[str, ...] = ("glance", "stack", "projects", "experience", "practices")
PICTURES: tuple[str, ...] = (hero.KIND, glance.KIND, stack.KIND)
PICTURE: re.Pattern[str] = re.compile(
    r"<p>\n<picture>\n(.*?)</picture>\n</p>", re.DOTALL
)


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
        if first.startswith("<"):
            # an element: its name, without the sentence that may follow it
            kinds.append(first.partition(">")[0])
        else:
            kinds.append(first if first in ("", "##", "###", "-", "---") else "text")
    return kinds


def badge(repo: str, workflow: str, profile: Profile) -> str:
    """The badge of the checks of a repository, as a page writes it."""
    return (
        f'<a href="{profile.repo_url(repo=repo)}/actions/workflows/{workflow}">'
        f'<img src="{readme.SHIELDS}/github/actions/workflow/status/{profile.github}'
        f"/{repo}/{workflow}?branch=main&amp;label=CI&amp;logo=githubactions"
        f'&amp;logoColor=white" alt="CI: {repo}"></a>'
    )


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
        assert re.findall(r"^### (.+)$", page, flags=re.MULTILINE) == [
            texts[code]["headings"]["more"]
        ]


def test_a_page_opens_in_its_middle_with_the_languages(pages: dict[str, str]) -> None:
    for language in LANGUAGES:
        page: str = pages[language.code]
        assert page.startswith('<div align="center">\n\n')
        assert page.splitlines()[2] == " · ".join(
            f"**{other.name}**"
            if other == language
            else f"[{other.name}]({other.readme.name})"
            for other in LANGUAGES
        )


def test_the_top_closes_with_one_sentence(
    pages: dict[str, str], texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        assert (
            f"</picture></a>\n</p>\n\n{texts[code]['text']['intro']}\n\n</div>\n\n"
            f"## {texts[code]['headings']['glance']}\n"
        ) in page


@pytest.mark.parametrize("kind", PICTURES)
def test_a_picture_follows_the_theme_and_the_width(
    kind: str, pages: dict[str, str]
) -> None:
    (block,) = [
        found for found in PICTURE.findall(pages["fr"]) if f"assets/{kind}/" in found
    ]
    assert re.findall(r'<source media="([^"]*)" srcset="([^"]*)">', block) == [
        (
            "(max-width: 640px) and (prefers-color-scheme: dark)",
            f"assets/{kind}/fr-dark-narrow.svg",
        ),
        ("(max-width: 640px)", f"assets/{kind}/fr-light-narrow.svg"),
        ("(prefers-color-scheme: dark)", f"assets/{kind}/fr-dark.svg"),
    ]
    assert f'  <img src="assets/{kind}/fr-light.svg" width="100%" alt="' in block


def test_a_page_has_its_three_pictures_in_order(pages: dict[str, str]) -> None:
    for page in pages.values():
        blocks: list[str] = PICTURE.findall(page)
        assert len(blocks) == len(PICTURES)
        for kind, block in zip(PICTURES, blocks, strict=True):
            assert f"assets/{kind}/" in block


def test_a_picture_says_in_words_what_it_shows(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        labels: list[str] = [
            hero.label_of(profile=profile, entries=texts[code]["hero"]),
            glance.label_of(profile=profile, entries=texts[code]["highlights"]),
            stack.label_of(profile=profile, entries=texts[code]["stack"]),
        ]
        for label in labels:
            assert f'alt="{html.escape(label)}">' in page


def test_the_alternative_text_of_a_picture_is_escaped() -> None:
    block: str = readme.picture(
        kind=hero.KIND, language=DEFAULT, alt='Data "pipelines" & <tools>'
    )
    assert 'alt="Data &quot;pipelines&quot; &amp; &lt;tools&gt;">' in block


def test_a_button_is_a_link_around_its_picture(
    pages: dict[str, str], profile: Profile
) -> None:
    for language in LANGUAGES:
        for button in profile.buttons:
            assert (
                f'<a href="{profile.button_url(button=button, language=language)}">'
                '<picture><source media="(prefers-color-scheme: dark)"'
                f' srcset="assets/buttons/{button.link}-dark.svg">'
                f'<img src="assets/buttons/{button.link}-light.svg" height="40"'
                f' alt="{button.label}"></picture></a>\n'
            ) in pages[language.code]


def test_the_cv_is_the_one_of_the_language(
    pages: dict[str, str], profile: Profile
) -> None:
    assert f'<a href="{profile.cv["fr"]}">' in pages["fr"]
    for code in ("en", "ru", "ua"):
        assert f'<a href="{profile.cv["en"]}">' in pages[code]
        assert profile.cv["fr"] not in pages[code]


def test_the_table_at_a_glance_has_a_row_for_each_entry(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        rows: list[str] = [
            f'<tr><th align="left">{texts[code]["glance"][key]["label"]}</th>'
            f"<td>{texts[code]['glance'][key]['value']}</td></tr>"
            for key in profile.glance
        ]
        table: str = "\n".join(["<table>", *rows, "</table>"])
        assert f"</p>\n\n{table}\n\n## " in page


def test_the_projects_are_one_table_with_a_row_for_each_group(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        assert page.count("<table>") == 2
        assert (
            f'<table>\n<tr><th align="left">{texts[code]["table"]["project"]}</th>'
            f'<th align="left">{texts[code]["table"]["about"]}</th></tr>\n'
        ) in page
        assert re.findall(
            r'^<tr><td colspan="2"><b>(.+)</b></td></tr>$', page, flags=re.MULTILINE
        ) == [texts[code]["groups"][group.key] for group in profile.groups]


def test_a_project_has_its_checks_its_sentence_and_its_stack(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        for project in profile.projects:
            address: str = profile.repo_url(repo=project.repo)
            state: str = badge(
                repo=project.repo, workflow=project.checks, profile=profile
            )
            assert (
                f'<tr><td><a href="{address}"><b>{project.repo}</b></a><br>{state}</td>'
                f"<td>{texts[code]['projects'][project.repo]}<br>"
                f"{readme.chips(names=project.stack)}</td></tr>\n"
            ) in page


def test_a_technology_is_a_label_that_stays_on_one_line() -> None:
    assert readme.chips(names=["Apache Airflow 3", "S3"]) == (
        "<code>Apache&nbsp;Airflow&nbsp;3</code> <code>S3</code>"
    )
    assert readme.chips(names=["R&D"]) == "<code>R&amp;D</code>"


def test_every_repository_is_linked_once_under_its_name(
    pages: dict[str, str], profile: Profile
) -> None:
    for page in pages.values():
        for project in profile.projects:
            address: str = profile.repo_url(repo=project.repo)
            assert page.count(f'<a href="{address}"><b>{project.repo}</b></a>') == 1
        for repo in profile.more:
            assert page.count(f"[{repo}]({profile.repo_url(repo=repo)})") == 1


def test_another_repository_takes_one_line(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        for repo in profile.more:
            assert (
                f"\n- [{repo}]({profile.repo_url(repo=repo)}) — "
                f"{texts[code]['more'][repo]}\n"
            ) in page


def test_the_badges_are_the_only_pictures_from_elsewhere(
    pages: dict[str, str], profile: Profile
) -> None:
    service: str = f"{readme.SHIELDS}/github/actions/workflow/status/{profile.github}/"
    for page in pages.values():
        remote: list[str] = re.findall(r'<img src="(https?://[^"]*)"', page)
        # one per project, and the one of this repository
        assert len(remote) == len(profile.projects) + 1
        assert all(address.startswith(service) for address in remote)
        assert "![" not in page


def test_a_mission_is_followed_by_its_technologies(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    for code, page in pages.items():
        for mission in profile.missions:
            assert (
                f"- {texts[code]['experience'][mission.key]}"
                f"<br>{readme.chips(names=mission.stack)}\n"
            ) in page


def test_every_proof_has_its_address(pages: dict[str, str], profile: Profile) -> None:
    for page in pages.values():
        assert not re.search(r"\{[a-z_]*\}", page)
        assert "]()" not in page
        for address in profile.evidence.values():
            assert f"]({address})" in page


def test_a_page_ends_with_how_it_is_made_and_its_own_checks(
    pages: dict[str, str], profile: Profile, texts: dict[str, Texts]
) -> None:
    assert (ROOT / ".github" / "workflows" / readme.CHECKS).is_file()
    state: str = badge(repo=profile.github, workflow=readme.CHECKS, profile=profile)
    for code, page in pages.items():
        made: str = texts[code]["text"]["footer"].format_map(profile.evidence)
        assert page.endswith(
            f'\n\n---\n\n<div align="center">\n\n<sub>{made}</sub>\n\n{state}\n\n</div>\n'
        )


def test_a_page_is_clean_markdown(pages: dict[str, str]) -> None:
    for page in pages.values():
        lines: list[str] = page.splitlines()
        assert page.endswith("\n")
        assert not page.endswith("\n\n")
        assert "\n\n\n" not in page
        assert "\t" not in page
        assert all(line == line.rstrip() for line in lines)
