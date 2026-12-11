"""The content of the profile: the facts of profile.toml, the sentences of a language.

content/profile.toml says what is shown: the repositories, the missions, the stack,
the practices. One file per language says it in words, with one entry for each of
them. `problems` lists what these files disagree on: `python -m tools.build` writes
nothing while it finds one.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from string import Formatter
import tomllib
from typing import TYPE_CHECKING, Any

from tools import CONTENT, GITHUB_URL
from tools.languages import DEFAULT, LANGUAGES

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from tools.languages import Language

# the sentences of one language: a table of content/<code>.toml by name, an entry by key
type Texts = dict[str, dict[str, Any]]

PROFILE: Path = CONTENT / "profile.toml"
# the entries every language has, whatever profile.toml lists
FIXED: dict[str, frozenset[str]] = {
    "hero": frozenset({"eyebrow", "headline", "headline_mobile", "subline", "alt"}),
    "text": frozenset({"intro", "practices"}),
    "headings": frozenset(
        {"projects", "more", "experience", "stack", "practices", "contact"}
    ),
    "experience": frozenset(
        {"role", "education_label", "education", "publication_label", "publication"}
    ),
    "stack": frozenset({"area", "technologies"}),
    "contact": frozenset({"email", "linkedin", "telegram", "cv"}),
}
# the tables whose sentences name a proof with {name}
LINKED: tuple[str, ...] = ("experience", "practices")


@dataclass(frozen=True)
class Project:
    repo: str
    stack: tuple[str, ...]


@dataclass(frozen=True)
class Group:
    key: str
    projects: tuple[Project, ...]


@dataclass(frozen=True)
class Mission:
    key: str
    stack: tuple[str, ...]


@dataclass(frozen=True)
class Area:
    key: str
    items: tuple[str, ...]


@dataclass(frozen=True)
class Profile:
    github: str
    name: str
    links: dict[str, str]
    cv: dict[str, str]
    groups: tuple[Group, ...]
    more: tuple[str, ...]
    missions: tuple[Mission, ...]
    stack: tuple[Area, ...]
    practices: tuple[str, ...]
    evidence: dict[str, str]

    @property
    def projects(self) -> tuple[Project, ...]:
        return tuple(project for group in self.groups for project in group.projects)

    @property
    def repos(self) -> tuple[str, ...]:
        """Every repository of the page, in its order."""
        return (*(project.repo for project in self.projects), *self.more)

    def repo_url(self, repo: str) -> str:
        return f"{GITHUB_URL}/{self.github}/{repo}"

    def cv_url(self, language: Language) -> str:
        return self.cv.get(language.code, self.cv[DEFAULT.code])

    def expected(self) -> dict[str, frozenset[str]]:
        """The entries a language must have, by table."""
        listed: dict[str, Iterable[str]] = {
            "groups": (group.key for group in self.groups),
            "projects": (project.repo for project in self.projects),
            "more": self.more,
            "experience": (mission.key for mission in self.missions),
            "stack": (area.key for area in self.stack),
            "practices": self.practices,
        }
        tables: dict[str, frozenset[str]] = dict(FIXED)
        for table, keys in listed.items():
            tables[table] = tables.get(table, frozenset()) | frozenset(keys)
        return tables


def load_profile(path: Path = PROFILE) -> Profile:
    with path.open("rb") as file:
        data: dict[str, Any] = tomllib.load(file)
    return Profile(
        github=data["github"],
        name=data["name"],
        links=data["links"],
        cv=data["cv"],
        groups=tuple(
            Group(
                key=group["key"],
                projects=tuple(
                    Project(repo=project["repo"], stack=tuple(project["stack"]))
                    for project in group["projects"]
                ),
            )
            for group in data["groups"]
        ),
        more=tuple(data["more"]),
        missions=tuple(
            Mission(key=mission["key"], stack=tuple(mission["stack"]))
            for mission in data["missions"]
        ),
        stack=tuple(
            Area(key=area["key"], items=tuple(area["items"])) for area in data["stack"]
        ),
        practices=tuple(data["practices"]),
        evidence=data["evidence"],
    )


def load_texts(language: Language) -> Texts:
    with language.texts.open("rb") as file:
        return tomllib.load(file)


def load_all_texts() -> dict[str, Texts]:
    """The sentences of every language, by language code."""
    return {language.code: load_texts(language) for language in LANGUAGES}


def fields_of(sentence: str) -> frozenset[str]:
    """The names a sentence writes between braces."""
    return frozenset(name for _, name, _, _ in Formatter().parse(sentence) if name)


def repeated(values: Iterable[str]) -> list[str]:
    return sorted(value for value, count in Counter(values).items() if count > 1)


def problems(profile: Profile, texts: dict[str, Texts]) -> list[str]:
    """What profile.toml and the languages disagree on; empty when they agree."""
    found: list[str] = [
        *(
            f"profile.toml: the repository '{repo}' is listed twice"
            for repo in repeated(profile.repos)
        ),
        *(
            f"profile.toml: the technology '{item}' is in two areas of the stack"
            for item in repeated(item for area in profile.stack for item in area.items)
        ),
    ]
    expected: dict[str, frozenset[str]] = profile.expected()
    reference: Texts = texts[DEFAULT.code]
    for code, tables in texts.items():
        name: str = f"{code}.toml"
        found.extend(
            f"{name}: unknown table [{table}]"
            for table in sorted(set(tables) - set(expected))
        )
        for table, keys in expected.items():
            entries: dict[str, Any] = tables.get(table, {})
            found.extend(
                f"{name}: [{table}] has no entry '{key}'"
                for key in sorted(keys - set(entries))
            )
            found.extend(
                f"{name}: [{table}] has an entry '{key}' profile.toml does not list"
                for key in sorted(set(entries) - keys)
            )
        for table in LINKED:
            for key, sentence in tables.get(table, {}).items():
                names: frozenset[str] = fields_of(sentence=sentence)
                found.extend(
                    f"{name}: [{table}] '{key}' names {{{field}}}, not in [evidence]"
                    for field in sorted(names - set(profile.evidence))
                )
                if names != fields_of(sentence=reference.get(table, {}).get(key, "")):
                    found.append(
                        f"{name}: [{table}] '{key}' does not link the same proofs"
                        f" as {DEFAULT.code}.toml"
                    )
    return found
