import pytest

from tools import CONTENT
from tools.languages import DEFAULT, LANGUAGES, by_code


def test_github_shows_the_english_readme_on_the_profile() -> None:
    assert DEFAULT.code == "en"
    assert DEFAULT.readme.name == "README.md"


def test_another_language_has_its_code_in_the_name_of_its_readme() -> None:
    assert [language.readme.name for language in LANGUAGES[1:]] == [
        "README.fr.md",
        "README.ru.md",
        "README.ua.md",
    ]


def test_a_language_is_listed_once() -> None:
    codes: list[str] = [language.code for language in LANGUAGES]
    assert len(set(codes)) == len(codes)
    assert len({language.name for language in LANGUAGES}) == len(codes)


def test_every_language_has_its_sentences_and_no_other_file_is_there() -> None:
    files: list[str] = sorted(path.name for path in CONTENT.glob("*.toml"))
    assert files == sorted(
        ["profile.toml", *(language.texts.name for language in LANGUAGES)]
    )


def test_a_language_is_found_by_its_code() -> None:
    assert by_code(code="ua").name == "Українська"


def test_html_names_ukrainian_by_the_code_of_the_language() -> None:
    assert by_code(code="ua").tag == "uk"
    assert all(
        language.tag == language.code for language in LANGUAGES if language.code != "ua"
    )


def test_an_unknown_code_is_refused() -> None:
    # the files of Ukrainian are named `ua` here, not after the code of ISO 639-1
    with pytest.raises(ValueError, match="unknown language 'uk'"):
        by_code(code="uk")
