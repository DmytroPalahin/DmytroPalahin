"""The content of the profile: the facts of profile.toml, the sentences of a language.

content/profile.toml says what is shown: the roles, the repositories, the missions,
the stack, the practices. One file per language says it in words, with one entry
for each of them. `problems` lists what these files disagree on: `python -m
tools.build` writes nothing while it finds one.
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
    "hero": frozenset({"status", "place", "facts"}),
    "text": frozenset({"intro", "practices", "footer"}),
    "headings": frozenset(
        {"glance", "stack", "projects", "more", "experience", "practices"}
    ),
    "table": frozenset({"project", "about"}),
    "experience": frozenset({"role", "publication_label", "publication"}),
}
# the tables whose entries are tables themselves, with the fields of each entry
SHAPED: dict[str, frozenset[str]] = {
    "highlights": frozenset({"figure", "caption"}),
    "glance": frozenset({"label", "value"}),
}
# the tables whose sentences name a proof with {name}
LINKED: tuple[str, ...] = ("text", "experience", "practices")
# the button of the CV: its address depends on the language of the page
CV = "cv"
EMAIL = "email"


@dataclass(frozen=True)
class Button:
    # a key of [links] of profile.toml, or CV; the name of the picture of the button
    link: str
    label: str
    primary: bool


@dataclass(frozen=True)
class Project:
    repo: str
    # the workflow a pull request of the repository must pass
    checks: str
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
    roles: tuple[str, ...]
    pills: tuple[str, ...]
    highlights: tuple[str, ...]
    glance: tuple[str, ...]
    links: dict[str, str]
    cv: dict[str, str]
    buttons: tuple[Button, ...]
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

    def checks_url(self, repo: str, workflow: str) -> str:
        """The runs of a workflow of a repository."""
        return f"{self.repo_url(repo)}/actions/workflows/{workflow}"

    def cv_url(self, language: Language) -> str:
        return self.cv.get(language.code, self.cv[DEFAULT.code])

    def button_url(self, button: Button, language: Language) -> str:
        if button.link == CV:
            return self.cv_url(language)
        address: str = self.links[button.link]
        return f"mailto:{address}" if button.link == EMAIL else address

    def expected(self) -> dict[str, frozenset[str]]:
        """The entries a language must have, by table."""
        listed: dict[str, Iterable[str]] = {
            "highlights": self.highlights,
            "glance": self.glance,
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
        roles=tuple(data["roles"]),
        pills=tuple(data["pills"]),
        highlights=tuple(data["highlights"]),
        glance=tuple(data["glance"]),
        links=data["links"],
        cv=data["cv"],
        buttons=tuple(
            Button(
                link=button["link"],
                label=button["label"],
                primary=button.get("primary", False),
            )
            for button in data["buttons"]
        ),
        groups=tuple(
            Group(
                key=group["key"],
                projects=tuple(
                    Project(
                        repo=project["repo"],
                        checks=project["checks"],
                        stack=tuple(project["stack"]),
                    )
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


def profile_problems(profile: Profile) -> list[str]:
    """What profile.toml says twice, and the buttons that lead nowhere."""
    return [
        *(
            f"profile.toml: the repository '{repo}' is listed twice"
            for repo in repeated(profile.repos)
        ),
        *(
            f"profile.toml: the technology '{item}' is in two areas of the stack"
            for item in repeated(item for area in profile.stack for item in area.items)
        ),
        *(
            f"profile.toml: the button '{link}' is listed twice"
            for link in repeated(button.link for button in profile.buttons)
        ),
        *(
            f"profile.toml: the button '{button.link}' has no address in [links]"
            for button in profile.buttons
            if button.link != CV and button.link not in profile.links
        ),
    ]


def problems(profile: Profile, texts: dict[str, Texts]) -> list[str]:
    """What profile.toml and the languages disagree on; empty when they agree."""
    found: list[str] = profile_problems(profile=profile)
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
        for table, fields in SHAPED.items():
            for key, entry in tables.get(table, {}).items():
                given: set[str] = set(entry) if isinstance(entry, dict) else set()
                if given != fields:
                    found.append(
                        f"{name}: [{table}] '{key}' must give"
                        f" {' and '.join(sorted(fields))}"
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
