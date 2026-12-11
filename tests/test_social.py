"""The social preview: the images kept in the repository, and the page they come from.

Chrome draws the images, so no test builds them: the tests read what is committed. The
page is written from content/ in the colours of the pictures of the READMEs; a test
fails when the committed page is no longer the one content/ gives.
"""

from dataclasses import replace
from pathlib import Path
import re
import struct
from typing import Any

import pytest

from tools import hero, social
from tools.content import Profile, load_profile, load_texts
from tools.languages import DEFAULT
from tools.social import (
    HEIGHT,
    MAX_BYTES,
    PNG_SIGNATURE,
    SCALE,
    SOURCE,
    THEMES,
    WIDTH,
    address_of,
    image_of,
    main,
    page,
    png_size,
    problems,
    render,
    text_problems,
)

# a custom property of a style sheet: its name, and its value up to the semicolon
PROPERTY: re.Pattern[str] = re.compile(pattern=r"(--[\w-]+):\s*([^;]+);")
# a colour written in a rule, and not taken from a property
COLOUR: re.Pattern[str] = re.compile(pattern=r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(")
BLOCK = r"(?ms)^ *{selector} \{{$(.*?)^ *\}}$"


def words() -> dict[str, Any]:
    return load_texts(language=DEFAULT)["hero"]


def properties(css: str, selector: str) -> dict[str, str]:
    """The custom properties of a block of a style sheet."""
    block: re.Match[str] | None = re.search(
        pattern=BLOCK.format(selector=re.escape(pattern=selector)), string=css
    )
    assert block, f"no block {selector}"
    return dict(PROPERTY.findall(string=block[1]))


def fake_png(path: Path, width: int, height: int, padding: int = 0) -> Path:
    """A file with the header of a PNG of that size: all png_size and problems read."""
    header: bytes = PNG_SIGNATURE + struct.pack(">I4sII", 13, b"IHDR", width, height)
    path.write_bytes(header + bytes(padding))
    return path


@pytest.mark.parametrize(argnames="theme", argvalues=THEMES)
def test_the_committed_image_fits_github(theme: str) -> None:
    image: Path = image_of(theme=theme)
    assert image.is_file(), f"{image.name} is missing: run `make social`"
    assert problems(image=image) == []


def test_the_committed_page_is_the_one_content_gives() -> None:
    assert SOURCE.is_file(), f"{SOURCE.name} is missing: run `make social`"
    assert SOURCE.read_text(encoding="utf-8") == page(), (
        "content/ changed: run `make social`, then upload the image again"
    )


def test_the_page_writes_the_name_the_title_the_role_and_the_address() -> None:
    profile: Profile = load_profile()
    drawn: str = render(profile=profile, words=words())
    assert f'<p class="name">{profile.name}</p>' in drawn
    assert "<h1>" + "<br />".join(words()["headline_mobile"]) + "</h1>" in drawn
    assert f'<p class="role">{words()["eyebrow"]}</p>' in drawn
    assert f'<p class="address">github.com/{profile.github}</p>' in drawn


def test_a_sign_of_html_is_written_as_text() -> None:
    profile: Profile = replace(load_profile(), name="R&D <team>")
    assert '<p class="name">R&amp;D &lt;team&gt;</p>' in render(
        profile=profile, words=words()
    )


@pytest.mark.parametrize(
    argnames=("theme", "selector"),
    argvalues=[("dark", ":root"), ("light", ":root:target")],
)
def test_the_page_has_the_colours_of_the_pictures(theme: str, selector: str) -> None:
    palette: hero.Palette = hero.PALETTES[theme]
    drawn: dict[str, str] = properties(css=page(), selector=selector)
    assert (drawn["--surface"], drawn["--ink"], drawn["--muted"]) == (
        palette.surface,
        palette.ink,
        palette.muted,
    )


def test_the_page_has_the_fonts_of_the_pictures() -> None:
    fonts: str = properties(css=page(), selector=":root")["--font-sans"]
    assert fonts.replace('"', "'") == hero.FONTS


def test_the_page_has_no_colour_of_its_own() -> None:
    """Outside the two blocks compared above, a rule names a property, not a colour."""
    rest: str = re.sub(
        pattern=BLOCK.format(selector=r":root(?::target)?"), repl="", string=page()
    )
    assert ":root" not in rest
    assert COLOUR.findall(string=rest) == []


def test_the_light_theme_is_the_page_with_a_fragment() -> None:
    assert address_of(theme="dark").endswith("/social-preview.html")
    assert address_of(theme="light").endswith("/social-preview.html#light")
    assert f'<html lang="{DEFAULT.tag}" id="light">' in page()
    assert ":root:target" in page()


def test_the_lines_of_the_repository_fit_in_the_image() -> None:
    assert text_problems(profile=load_profile(), words=words()) == []


def test_a_line_too_long_for_the_image_is_a_problem() -> None:
    long: dict[str, Any] = words() | {
        "headline_mobile": ["A title far too long for one line of the image"]
    }
    found: list[str] = text_problems(profile=load_profile(), words=long)
    assert len(found) == 1
    assert found[0].startswith("social preview: 'A title far too long")
    assert found[0].endswith(f"the image has {WIDTH - 2 * social.MARGIN}")


def test_png_size_reads_the_header(tmp_path: Path) -> None:
    image: Path = fake_png(path=tmp_path / "image.png", width=2560, height=1280)
    assert png_size(path=image) == (2560, 1280)


def test_png_size_refuses_another_file(tmp_path: Path) -> None:
    other: Path = tmp_path / "image.png"
    other.write_text(data="<svg/>", encoding="utf-8")
    with pytest.raises(expected_exception=ValueError, match="not a PNG"):
        png_size(path=other)


def test_an_image_of_another_size_is_a_problem(tmp_path: Path) -> None:
    image: Path = fake_png(path=tmp_path / "small.png", width=WIDTH, height=HEIGHT)
    found: list[str] = problems(image=image)
    assert len(found) == 1
    assert f"not {WIDTH * SCALE} x {HEIGHT * SCALE}" in found[0]


def test_an_image_github_refuses_is_a_problem(tmp_path: Path) -> None:
    image: Path = fake_png(
        path=tmp_path / "heavy.png",
        width=WIDTH * SCALE,
        height=HEIGHT * SCALE,
        padding=MAX_BYTES,
    )
    found: list[str] = problems(image=image)
    assert len(found) == 1
    assert f"the limit is {MAX_BYTES}" in found[0]


@pytest.fixture
def studio(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[str]:
    """An empty folder for the page and its images, and a browser that draws a PNG of
    the right size without looking at the page. Returns the addresses it was given."""
    folder: Path = tmp_path / "social-preview"
    monkeypatch.setattr(target=social, name="ROOT", value=tmp_path)
    monkeypatch.setattr(target=social, name="FOLDER", value=folder)
    monkeypatch.setattr(
        target=social, name="SOURCE", value=folder / "social-preview.html"
    )
    monkeypatch.setattr(target=social, name="find_chrome", value=lambda: "browser")
    drawn: list[str] = []

    def capture(
        chrome: str, address: str, image: Path, width: int, height: int, scale: int
    ) -> None:
        assert chrome == "browser"
        drawn.append(address)
        fake_png(path=image, width=width * scale, height=height * scale)

    monkeypatch.setattr(target=social, name="capture", value=capture)
    return drawn


def test_the_tool_writes_the_page_then_draws_each_theme(
    studio: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(argv=[]) == 0
    folder: Path = tmp_path / "social-preview"
    assert (folder / "social-preview.html").read_text(encoding="utf-8") == page()
    assert [address.rpartition("/")[2] for address in studio] == [
        "social-preview.html",
        "social-preview.html#light",
    ]
    assert capsys.readouterr().out.splitlines() == [
        "✓ social-preview/social-preview-dark.png (0 kB)",
        "✓ social-preview/social-preview-light.png (0 kB)",
    ]


def test_one_theme_can_be_drawn_alone(studio: list[str], tmp_path: Path) -> None:
    assert main(argv=["--theme", "light"]) == 0
    assert len(studio) == 1
    assert not (tmp_path / "social-preview" / "social-preview-dark.png").exists()


@pytest.mark.usefixtures("studio")
def test_an_unfit_image_fails_the_tool(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        target=social,
        name="problems",
        value=lambda image: problems(image=image, limit=1),
    )
    assert main(argv=["--theme", "dark"]) == 1
    assert capsys.readouterr().err == (
        "error: social-preview-dark.png weighs 24 bytes, the limit is 1\n"
    )


def test_a_line_too_long_stops_the_tool_before_the_browser(
    studio: list[str],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(target=social, name="MARGIN", value=WIDTH // 2)
    assert main(argv=[]) == 1
    assert capsys.readouterr().err.startswith("error: social preview: '")
    assert studio == []
    assert not (tmp_path / "social-preview").exists()
