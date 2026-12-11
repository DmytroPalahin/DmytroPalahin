"""The Markdown of a README, written from the content of the profile.

The page opens as a poster does: who I am in a picture, the buttons, one sentence.
Then the figures, the stack, the projects in a table, the experience and the way I
work. GitHub keeps only a few HTML elements of a README, and no style: every shape
of the page is a picture of `assets/`, chosen with <picture> for the theme and the
width of the reader; the tables and the small labels are the ones of GitHub.
"""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

from tools import ROOT, buttons, glance, hero, stack
from tools.draw import LAYOUTS, THEMES, path_of
from tools.languages import LANGUAGES

if TYPE_CHECKING:
    from collections.abc import Iterable

    from tools.content import Button, Group, Profile, Project, Texts
    from tools.languages import Language

SEPARATOR = " · "
# a phone: up to this width of the window, in pixels, the narrow picture is shown
NARROW_WIDTH = 640
NARROW = f"(max-width: {NARROW_WIDTH}px)"
DARK = "(prefers-color-scheme: dark)"
# the pictures of a <picture>, by condition: a browser shows the first one whose
# condition holds, so the narrowest case comes first; the <img> is the light, wide one
SOURCES: tuple[tuple[str, str, str], ...] = (
    (f"{NARROW} and {DARK}", "dark", "narrow"),
    (NARROW, "light", "narrow"),
    (DARK, "dark", "wide"),
)
# the columns of the table of the projects: its name, then what it is
COLUMNS: tuple[str, ...] = ("project", "about")
# the service that draws the badge of a workflow with one label for every project:
# the badge of GitHub itself writes the name of the workflow, which differs
SHIELDS = "https://img.shields.io"
# the workflow a pull request of this repository must pass
CHECKS = "ci.yml"


def address(kind: str, name: str, theme: str, layout: str = LAYOUTS[0]) -> str:
    """A picture, as a README names it: from the root of the repository."""
    return path_of(kind, name, theme, layout).relative_to(ROOT).as_posix()


def picture(kind: str, language: Language, alt: str) -> str:
    """A picture of the page, in the theme and at the width of the reader.

    It is written in a paragraph: GitHub leaves room under a paragraph, and none
    under a picture that stands alone.
    """
    image: str = (
        f'  <img src="{address(kind, language.code, THEMES[0])}" width="100%"'
        f' alt="{html.escape(alt)}">'
    )
    return "\n".join(
        [
            "<p>",
            "<picture>",
            *(
                f'  <source media="{media}"'
                f' srcset="{address(kind, language.code, theme, layout)}">'
                for media, theme, layout in SOURCES
            ),
            image,
            "</picture>",
            "</p>",
        ]
    )


def button(entry: Button, language: Language, profile: Profile) -> str:
    """A button: a link around its picture, in the theme of the reader."""
    return (
        f'<a href="{profile.button_url(entry, language)}"><picture>'
        f'<source media="{DARK}"'
        f' srcset="{address(buttons.KIND, entry.link, THEMES[1])}">'
        f'<img src="{address(buttons.KIND, entry.link, THEMES[0])}"'
        f' height="{buttons.HEIGHT}" alt="{html.escape(entry.label)}">'
        "</picture></a>"
    )


def switcher(current: Language) -> str:
    """The line of languages: the one of the page in bold, a link to every other."""
    names: list[str] = [
        f"**{language.name}**"
        if language == current
        else f"[{language.name}]({language.readme.name})"
        for language in LANGUAGES
    ]
    return SEPARATOR.join(names)


def top(language: Language, profile: Profile, texts: Texts) -> list[str]:
    """The top of the page, in its middle: the languages, the picture, the buttons
    and one sentence."""
    row: str = "\n".join(
        button(entry=entry, language=language, profile=profile)
        for entry in profile.buttons
    )
    return [
        '<div align="center">',
        switcher(current=language),
        picture(
            kind=hero.KIND,
            language=language,
            alt=hero.label_of(profile=profile, entries=texts["hero"]),
        ),
        f"<p>\n{row}\n</p>",
        texts["text"]["intro"],
        "</div>",
    ]


def at_a_glance(language: Language, profile: Profile, texts: Texts) -> list[str]:
    """The figures as a picture, then a table of two columns: a name, what it holds."""
    rows: list[str] = [
        f'<tr><th align="left">{texts["glance"][key]["label"]}</th>'
        f"<td>{texts['glance'][key]['value']}</td></tr>"
        for key in profile.glance
    ]
    return [
        f"## {texts['headings']['glance']}",
        picture(
            kind=glance.KIND,
            language=language,
            alt=glance.label_of(profile=profile, entries=texts["highlights"]),
        ),
        "\n".join(["<table>", *rows, "</table>"]),
    ]


def technologies(language: Language, profile: Profile, texts: Texts) -> list[str]:
    return [
        f"## {texts['headings']['stack']}",
        picture(
            kind=stack.KIND,
            language=language,
            alt=stack.label_of(profile=profile, entries=texts["stack"]),
        ),
    ]


def chips(names: Iterable[str]) -> str:
    """Technologies as the small labels of GitHub, one per name. A name of two
    words stays on one line."""
    return " ".join(
        f"<code>{html.escape(name).replace(' ', '&nbsp;')}</code>" for name in names
    )


def checks_badge(repo: str, workflow: str, profile: Profile) -> str:
    """The state of the checks of a repository on its main branch, as a badge that
    opens the runs of its workflow."""
    state: str = (
        f"{SHIELDS}/github/actions/workflow/status/{profile.github}/{repo}/{workflow}"
        "?branch=main&label=CI&logo=githubactions&logoColor=white"
    )
    return (
        f'<a href="{profile.checks_url(repo=repo, workflow=workflow)}">'
        f'<img src="{html.escape(state)}" alt="CI: {repo}"></a>'
    )


def project_row(project: Project, profile: Profile, texts: Texts) -> str:
    """A project: its name and the state of its checks, then what it is, with its
    stack under the sentence. Two columns leave the sentence its room on a phone."""
    badge: str = checks_badge(
        repo=project.repo, workflow=project.checks, profile=profile
    )
    name: str = (
        f'<a href="{profile.repo_url(project.repo)}"><b>{project.repo}</b></a>'
        f"<br>{badge}"
    )
    about: str = f"{texts['projects'][project.repo]}<br>{chips(project.stack)}"
    return f"<tr><td>{name}</td><td>{about}</td></tr>"


def group_rows(group: Group, profile: Profile, texts: Texts) -> list[str]:
    return [
        f'<tr><td colspan="{len(COLUMNS)}"><b>{texts["groups"][group.key]}</b></td></tr>',
        *(
            project_row(project=project, profile=profile, texts=texts)
            for project in group.projects
        ),
    ]


def projects(profile: Profile, texts: Texts) -> list[str]:
    header: str = "".join(
        f'<th align="left">{texts["table"][column]}</th>' for column in COLUMNS
    )
    rows: list[str] = [f"<tr>{header}</tr>"]
    for group in profile.groups:
        rows.extend(group_rows(group=group, profile=profile, texts=texts))
    return [
        f"## {texts['headings']['projects']}",
        "\n".join(["<table>", *rows, "</table>"]),
        f"### {texts['headings']['more']}",
        "\n".join(
            f"- [{repo}]({profile.repo_url(repo)}) — {texts['more'][repo]}"
            for repo in profile.more
        ),
    ]


def experience(profile: Profile, texts: Texts) -> list[str]:
    entries: dict[str, Any] = texts["experience"]
    publication: str = entries["publication"].format_map(profile.evidence)
    return [
        f"## {texts['headings']['experience']}",
        entries["role"],
        "\n".join(
            f"- {entries[mission.key]}<br>{chips(mission.stack)}"
            for mission in profile.missions
        ),
        f"**{entries['publication_label']}** — {publication}",
    ]


def practices(profile: Profile, texts: Texts) -> list[str]:
    return [
        f"## {texts['headings']['practices']}",
        texts["text"]["practices"],
        "\n".join(
            f"- {texts['practices'][key].format_map(profile.evidence)}"
            for key in profile.practices
        ),
    ]


def footer(profile: Profile, texts: Texts) -> list[str]:
    """The last lines, small and in the middle: how the page is made, and the
    state of its own checks."""
    return [
        "---",
        '<div align="center">',
        f"<sub>{texts['text']['footer'].format_map(profile.evidence)}</sub>",
        checks_badge(repo=profile.github, workflow=CHECKS, profile=profile),
        "</div>",
    ]


def render(language: Language, profile: Profile, texts: Texts) -> str:
    """The README of a language, from its sentences."""
    blocks: list[str] = [
        *top(language=language, profile=profile, texts=texts),
        *at_a_glance(language=language, profile=profile, texts=texts),
        *technologies(language=language, profile=profile, texts=texts),
        *projects(profile=profile, texts=texts),
        *experience(profile=profile, texts=texts),
        *practices(profile=profile, texts=texts),
        *footer(profile=profile, texts=texts),
    ]
    return "\n\n".join(blocks) + "\n"
