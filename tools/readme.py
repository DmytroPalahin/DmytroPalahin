"""The Markdown of a README, written from the content of the profile.

The page has no badge and no colour of its own: a picture at the top, then text.
GitHub keeps only a few HTML elements of a README, and no style: <picture> chooses
the picture, <sub> writes the small lines, and the rest is plain Markdown.
"""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

from tools import ROOT, hero
from tools.languages import LANGUAGES

if TYPE_CHECKING:
    from collections.abc import Iterable

    from tools.content import Profile, Project, Texts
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


def small(line: str) -> str:
    return f"<sub>{line}</sub>"


def picture(language: Language, alt: str) -> str:
    """The picture of the top, in the theme and at the width of the reader."""

    def address(theme: str, layout: str) -> str:
        return hero.path_of(language, theme, layout).relative_to(ROOT).as_posix()

    image: str = (
        f'  <img src="{address(hero.THEMES[0], hero.LAYOUTS[0])}" width="100%"'
        f' alt="{html.escape(alt)}">'
    )
    return "\n".join(
        [
            "<picture>",
            *(
                f'  <source media="{media}" srcset="{address(theme, layout)}">'
                for media, theme, layout in SOURCES
            ),
            image,
            "</picture>",
        ]
    )


def switcher(current: Language) -> str:
    """The line of languages: the one of the page in bold, a link to every other."""
    names: list[str] = [
        f"<b>{language.name}</b>"
        if language == current
        else f'<a href="{language.readme.name}">{language.name}</a>'
        for language in LANGUAGES
    ]
    return f'<p align="center">{small(SEPARATOR.join(names))}</p>'


def with_stack(sentence: str, stack: Iterable[str]) -> str:
    """An item of a list: its sentence, then its technologies on a small line."""
    return f"- {sentence}<br>{small(SEPARATOR.join(stack))}"


def project_item(project: Project, profile: Profile, texts: Texts) -> str:
    link: str = f"**[{project.repo}]({profile.repo_url(project.repo)})**"
    return with_stack(
        sentence=f"{link} — {texts['projects'][project.repo]}", stack=project.stack
    )


def projects(profile: Profile, texts: Texts) -> list[str]:
    blocks: list[str] = [f"## {texts['headings']['projects']}"]
    for group in profile.groups:
        blocks.append(f"### {texts['groups'][group.key]}")
        blocks.append(
            "\n".join(
                project_item(project=project, profile=profile, texts=texts)
                for project in group.projects
            )
        )
    blocks.append(f"### {texts['headings']['more']}")
    blocks.append(
        "\n".join(
            f"- [{repo}]({profile.repo_url(repo)}) — {texts['more'][repo]}"
            for repo in profile.more
        )
    )
    return blocks


def experience(profile: Profile, texts: Texts) -> list[str]:
    entries: dict[str, Any] = texts["experience"]
    publication: str = entries["publication"].format_map(profile.evidence)
    return [
        f"## {texts['headings']['experience']}",
        entries["role"],
        "\n".join(
            with_stack(sentence=entries[mission.key], stack=mission.stack)
            for mission in profile.missions
        ),
        f"**{entries['education_label']}** — {entries['education']}",
        f"**{entries['publication_label']}** — {publication}",
    ]


def stack(profile: Profile, texts: Texts) -> list[str]:
    labels: dict[str, Any] = texts["stack"]
    rows: list[str] = [
        f"| {labels['area']} | {labels['technologies']} |",
        "| --- | --- |",
        *(
            f"| {labels[area.key]} | {SEPARATOR.join(area.items)} |"
            for area in profile.stack
        ),
    ]
    return [f"## {texts['headings']['stack']}", "\n".join(rows)]


def practices(profile: Profile, texts: Texts) -> list[str]:
    return [
        f"## {texts['headings']['practices']}",
        texts["text"]["practices"],
        "\n".join(
            f"- {texts['practices'][key].format_map(profile.evidence)}"
            for key in profile.practices
        ),
    ]


def contact(language: Language, profile: Profile, texts: Texts) -> list[str]:
    labels: dict[str, Any] = texts["contact"]
    links: list[str] = [
        f"[{labels['email']}](mailto:{profile.links['email']})",
        f"[{labels['linkedin']}]({profile.links['linkedin']})",
        f"[{labels['telegram']}]({profile.links['telegram']})",
        f"[{labels['cv']}]({profile.cv_url(language)})",
    ]
    return [f"## {texts['headings']['contact']}", SEPARATOR.join(links)]


def render(language: Language, profile: Profile, texts: Texts) -> str:
    """The README of a language, from its sentences."""
    blocks: list[str] = [
        picture(language=language, alt=texts["hero"]["alt"]),
        switcher(current=language),
        texts["text"]["intro"],
        *projects(profile=profile, texts=texts),
        *experience(profile=profile, texts=texts),
        *stack(profile=profile, texts=texts),
        *practices(profile=profile, texts=texts),
        *contact(language=language, profile=profile, texts=texts),
    ]
    return "\n\n".join(blocks) + "\n"
