import pytest

from tools.slug import Slugger, slugify


@pytest.mark.parametrize(
    argnames=("heading", "anchor"),
    argvalues=[
        ("🔒 Branch rules", "-branch-rules"),
        ("🚀 CI/CD", "-cicd"),
        ("🎯 Goals and non-goals", "-goals-and-non-goals"),
        ("Pre-commit hooks", "pre-commit-hooks"),
        ("Experience & education", "experience--education"),
        ("Expérience et formation", "expérience-et-formation"),
        ("Досвід та освіта", "досвід-та-освіта"),
        ("uv_lock and Python 3.13", "uv_lock-and-python-313"),
    ],
)
def test_slugify_matches_github(heading: str, anchor: str) -> None:
    assert slugify(text=heading) == anchor


def test_duplicates_get_a_suffix_like_on_github() -> None:
    slugger = Slugger()
    assert [slugger.slug(text="Usage") for _ in range(3)] == [
        "usage",
        "usage-1",
        "usage-2",
    ]


def test_a_suffixed_name_that_exists_is_skipped() -> None:
    slugger = Slugger()
    assert slugger.slug(text="a-1") == "a-1"
    assert slugger.slug(text="a") == "a"
    assert slugger.slug(text="a") == "a-2"
