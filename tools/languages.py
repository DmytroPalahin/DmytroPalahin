"""The languages of the profile, with the README and the sentences of each one."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools import CONTENT, ROOT

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class Language:
    # the code in the names of the files. Ukrainian is `ua`, the code of the country
    # and the one a reader looks for; ISO 639-1 names the language `uk`
    code: str
    # its own name, as the line of languages of each README writes it
    name: str
    # the tag of the language in HTML (BCP 47), which knows Ukrainian as `uk` only
    tag: str

    @property
    def readme(self) -> Path:
        # GitHub shows README.md on the profile: it is the English one
        name: str = "README.md" if self == DEFAULT else f"README.{self.code}.md"
        return ROOT / name

    @property
    def texts(self) -> Path:
        return CONTENT / f"{self.code}.toml"


LANGUAGES: tuple[Language, ...] = (
    Language(code="en", name="English", tag="en"),
    Language(code="fr", name="Français", tag="fr"),
    Language(code="ru", name="Русский", tag="ru"),
    Language(code="ua", name="Українська", tag="uk"),
)
DEFAULT: Language = LANGUAGES[0]


def by_code(code: str) -> Language:
    for language in LANGUAGES:
        if language.code == code:
            return language
    known: str = ", ".join(language.code for language in LANGUAGES)
    raise ValueError(f"unknown language '{code}': the profile has {known}")
