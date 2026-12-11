import base64
from pathlib import Path
import re

import pytest

from tools import ROOT, preview, readme
from tools.content import load_profile
from tools.draw import LAYOUTS, THEMES, path_of
from tools.languages import LANGUAGES, by_code
from tools.preview import chosen, embedded, holds, main, page_of, render

PICTURE: str = """<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="a/dark-narrow.svg">
  <source media="(max-width: 640px)" srcset="a/light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="a/dark.svg">
  <img src="a/light.svg" width="100%" alt="A picture">
</picture>"""


@pytest.fixture(scope="module")
def page() -> str:
    """The page of the French README of the repository."""
    return render(language=by_code(code="fr"))


@pytest.mark.parametrize(
    ("theme", "layout", "file"),
    [
        ("light", "wide", "a/light.svg"),
        ("dark", "wide", "a/dark.svg"),
        ("light", "narrow", "a/light-narrow.svg"),
        ("dark", "narrow", "a/dark-narrow.svg"),
    ],
)
def test_a_picture_is_chosen_as_a_browser_chooses_it(
    theme: str, layout: str, file: str
) -> None:
    assert chosen(picture=PICTURE, theme=theme, layout=layout) == file


def test_the_first_source_whose_condition_holds_wins() -> None:
    # the mistake the order of the sources guards against: the dark, wide picture
    # written first is shown on a phone too
    lines: list[str] = PICTURE.splitlines()
    swapped: str = "\n".join([lines[0], lines[3], lines[1], lines[2], *lines[4:]])
    assert chosen(picture=swapped, theme="dark", layout="narrow") == "a/dark.svg"


def test_the_readme_writes_the_conditions_the_preview_knows() -> None:
    for media, theme, layout in readme.SOURCES:
        assert holds(media=media, theme=theme, layout=layout)
    assert not holds(media=readme.DARK, theme="light", layout="wide")
    assert not holds(media=readme.NARROW, theme="light", layout="wide")


def test_an_unknown_condition_is_refused() -> None:
    with pytest.raises(ValueError, match="does not know the condition"):
        holds(media="(min-width: 900px)", theme="light", layout="wide")


def test_a_picture_without_image_is_refused() -> None:
    with pytest.raises(ValueError, match="has no <img>"):
        chosen(picture="<picture></picture>", theme="light", layout="wide")


def test_a_picture_keeps_what_the_readme_says_of_it() -> None:
    # the same <picture>, with the names of four pictures of the repository
    tags: str = embedded(picture=PICTURE.replace("a/", "assets/hero/fr-"))
    assert tags.count('<img class="shot ') == len(THEMES) * len(LAYOUTS)
    assert tags.count(' width="100%" alt="A picture">') == len(THEMES) * len(LAYOUTS)


def test_a_page_holds_every_picture_of_its_readme(page: str) -> None:
    assert "<picture>" not in page
    pictures: int = 3 + len(load_profile().buttons)
    assert page.count('<img class="shot ') == pictures * len(THEMES) * len(LAYOUTS)
    for kind in ("hero", "glance", "stack"):
        for theme in THEMES:
            for layout in LAYOUTS:
                file: Path = path_of(kind, "fr", theme, layout)
                data: str = base64.b64encode(file.read_bytes()).decode("ascii")
                assert (
                    f'<img class="shot {theme} {layout}"'
                    f' src="data:image/svg+xml;base64,{data}" width="100%" alt="'
                ) in page


def test_a_button_has_one_picture_per_theme_at_every_width(page: str) -> None:
    for theme in THEMES:
        file: Path = path_of("buttons", "email", theme)
        data: str = base64.b64encode(file.read_bytes()).decode("ascii")
        for layout in LAYOUTS:
            assert (
                f'<img class="shot {theme} {layout}"'
                f' src="data:image/svg+xml;base64,{data}" height="40" alt="Email">'
            ) in page


def test_a_page_loads_the_badges_and_nothing_else(page: str) -> None:
    loaded: list[str] = re.findall(r'\ssrc(?:set)?="(?!data:)([^"]*)"', page)
    assert loaded
    assert all(address.startswith(f"{readme.SHIELDS}/") for address in loaded)
    for loader in ("<link", "@import", "url(", "<iframe"):
        assert loader not in page


def test_the_languages_link_the_other_pages(page: str) -> None:
    assert 'href="README' not in page
    for language in LANGUAGES:
        link: str = f'<a href="{language.code}.html" data-readme>{language.name}</a>'
        assert (link in page) == (language.code != "fr")


def test_the_narrow_picture_is_shown_at_the_width_the_readme_gives(page: str) -> None:
    assert f"@media (max-width: {readme.NARROW_WIDTH}px)" in page
    assert f"@media (min-width: {readme.NARROW_WIDTH + 1}px)" in page


def test_the_markdown_of_the_readme_is_rendered(page: str) -> None:
    assert '<html lang="fr" data-theme="light">' in page
    assert "<h2>Projets</h2>" in page
    assert "<table>" in page
    assert "<code>C11</code> <code>CMake</code>" in page
    assert "<strong>Français</strong>" in page
    assert "**" not in page


def test_main_writes_a_page_for_each_language(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder: Path = tmp_path / "preview"
    monkeypatch.setattr(target=preview, name="FOLDER", value=folder)
    assert main() == 0
    assert sorted(path.name for path in folder.iterdir()) == [
        "en.html",
        "fr.html",
        "ru.html",
        "ua.html",
    ]
    assert f"wrote {folder / 'en.html'}\n" in capsys.readouterr().out


def test_a_page_is_named_after_its_language() -> None:
    assert page_of(language=by_code(code="ua")) == ROOT / "dist/preview/ua.html"
