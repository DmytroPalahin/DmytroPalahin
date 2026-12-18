from dataclasses import replace

import pytest

from tools.content import (
    LINKED,
    Area,
    Button,
    Profile,
    Texts,
    fields_of,
    load_all_texts,
    load_profile,
    problems,
)
from tools.languages import DEFAULT, LANGUAGES, by_code


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture
def texts() -> dict[str, Texts]:
    # read again for each test: a test changes them to see what is reported
    return load_all_texts()


def test_the_files_of_the_repository_agree(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    assert problems(profile=profile, texts=texts) == []


def test_the_sentences_of_every_language_are_read(texts: dict[str, Texts]) -> None:
    assert list(texts) == [language.code for language in LANGUAGES]


def test_a_missing_sentence_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    del texts["fr"]["projects"]["aco-tsp"]
    assert problems(profile=profile, texts=texts) == [
        "fr.toml: [projects] has no entry 'aco-tsp'"
    ]


def test_a_sentence_for_nothing_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    texts["ru"]["more"]["another-repository"] = "a sentence"
    assert problems(profile=profile, texts=texts) == [
        "ru.toml: [more] has an entry 'another-repository' profile.toml does not list"
    ]


def test_an_unknown_table_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    texts["ua"]["extras"] = {}
    assert problems(profile=profile, texts=texts) == ["ua.toml: unknown table [extras]"]


def test_a_missing_table_is_reported_entry_by_entry(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    del texts["fr"]["table"]
    assert problems(profile=profile, texts=texts) == [
        f"fr.toml: [table] has no entry '{key}'" for key in ("about", "project")
    ]


def test_a_language_says_its_statement_each_fact_and_each_area(
    profile: Profile,
) -> None:
    expected: dict[str, frozenset[str]] = profile.expected()
    assert expected["glance"] == frozenset({"statement", *profile.glance})
    assert profile.glance == ("place", "mode", "degree", "languages")
    assert expected["stack"] == frozenset(area.key for area in profile.stack)


def test_a_language_without_its_statement_or_a_fact_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    del texts["ru"]["glance"]["statement"]
    del texts["ru"]["glance"]["degree"]
    texts["ua"]["glance"]["age"] = {"label": "Вік", "lines": ["25"]}
    assert problems(profile=profile, texts=texts) == [
        "ru.toml: [glance] has no entry 'degree'",
        "ru.toml: [glance] has no entry 'statement'",
        "ua.toml: [glance] has an entry 'age' profile.toml does not list",
    ]


def test_a_table_of_the_former_page_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    texts["ua"]["highlights"] = {"studies": "5 років"}
    assert problems(profile=profile, texts=texts) == [
        "ua.toml: unknown table [highlights]"
    ]


def test_a_repository_listed_twice_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    twice: Profile = replace(profile, more=(*profile.more, "aco-tsp"))
    assert "profile.toml: the repository 'aco-tsp' is listed twice" in problems(
        profile=twice, texts=texts
    )


def test_a_technology_in_two_areas_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    last: Area = profile.stack[-1]
    doubled: Profile = replace(
        profile,
        stack=(*profile.stack[:-1], replace(last, items=(*last.items, "Python"))),
    )
    assert problems(profile=doubled, texts=texts) == [
        "profile.toml: the technology 'Python' is in two areas of the stack"
    ]


def test_a_button_listed_twice_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    twice: Profile = replace(profile, buttons=(*profile.buttons, profile.buttons[0]))
    assert problems(profile=twice, texts=texts) == [
        f"profile.toml: the button '{profile.buttons[0].link}' is listed twice"
    ]


def test_a_button_without_address_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    other: Button = Button(link="mastodon", label="Mastodon")
    lost: Profile = replace(profile, buttons=(*profile.buttons, other))
    assert problems(profile=lost, texts=texts) == [
        "profile.toml: the button 'mastodon' has no address in [links]"
    ]


def test_a_proof_without_address_is_reported(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    for tables in texts.values():
        tables["experience"]["platform"] += " [More]({nowhere})."
    assert problems(profile=profile, texts=texts) == [
        f"{language.code}.toml: [experience] 'platform' names {{nowhere}},"
        " not in [evidence]"
        for language in LANGUAGES
    ]


def test_a_translation_links_the_same_proofs_as_english(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    # a proof of the test, linked by every language but one
    shown: Profile = replace(profile, evidence={**profile.evidence, "proof": "docs"})
    for tables in texts.values():
        tables["experience"]["summary"] += " [More]({proof})."
    texts["fr"]["experience"]["summary"] = "Une phrase sans preuve."
    assert problems(profile=shown, texts=texts) == [
        "fr.toml: [experience] 'summary' does not link the same proofs as en.toml"
    ]


def test_every_address_of_evidence_is_used(
    profile: Profile, texts: dict[str, Texts]
) -> None:
    used: set[str] = set()
    for table in LINKED:
        for sentence in texts[DEFAULT.code][table].values():
            used |= fields_of(sentence=sentence)
    assert used == set(profile.evidence)


def test_fields_of_reads_the_names_between_braces() -> None:
    assert fields_of(sentence="[kept]({rulesets}), [tested]({rulesets_test})") == {
        "rulesets",
        "rulesets_test",
    }
    assert fields_of(sentence="a sentence without proof") == frozenset()


def test_the_page_lists_the_projects_then_the_other_repositories(
    profile: Profile,
) -> None:
    assert profile.repos[: len(profile.projects)] == tuple(
        project.repo for project in profile.projects
    )
    assert profile.repos[len(profile.projects) :] == profile.more


def test_a_repository_has_its_address(profile: Profile) -> None:
    assert profile.repo_url(repo="aco-tsp") == (
        f"https://github.com/{profile.github}/aco-tsp"
    )


def test_a_language_without_its_page_of_the_cv_links_the_english_one(
    profile: Profile,
) -> None:
    assert profile.cv_url(language=by_code(code="fr")) == profile.cv["fr"]
    assert profile.cv_url(language=by_code(code="ru")) == profile.cv["en"]
    assert profile.cv_url(language=by_code(code="ua")) == profile.cv["en"]


def test_a_button_leads_to_its_address(profile: Profile) -> None:
    buttons: dict[str, Button] = {button.link: button for button in profile.buttons}
    french = by_code(code="fr")
    assert profile.button_url(button=buttons["cv"], language=french) == profile.cv["fr"]
    assert (
        profile.button_url(button=buttons["cv"], language=DEFAULT) == profile.cv["en"]
    )
    assert profile.button_url(button=buttons["email"], language=french) == (
        f"mailto:{profile.links['email']}"
    )
    assert (
        profile.button_url(button=buttons["linkedin"], language=french)
        == (profile.links["linkedin"])
    )
