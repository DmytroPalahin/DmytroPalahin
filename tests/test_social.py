"""The social preview: the pictures and the images kept in the repository.

Chrome draws the images, so no test builds them: the tests read what is committed.
The pictures are written by the build from content/, and its check fails when a
committed one is no longer the one content/ gives; see test_build.py.
"""

from copy import deepcopy
from pathlib import Path
import struct

import pytest

from tests.pictures import parsed, written
from tools import hero, social
from tools.content import Profile, Texts, load_profile, load_texts
from tools.languages import DEFAULT
from tools.social import (
    HEIGHT,
    LAYOUT,
    MAX_BYTES,
    PNG_SIGNATURE,
    SCALE,
    THEMES,
    WIDTH,
    image_of,
    main,
    png_size,
    problems,
    render,
    shape_problems,
    source_of,
)


@pytest.fixture(scope="module")
def profile() -> Profile:
    return load_profile()


@pytest.fixture
def texts() -> Texts:
    # read again for each test: a test changes them to see what is reported
    return load_texts(language=DEFAULT)


def fake_png(path: Path, width: int, height: int, padding: int = 0) -> Path:
    """A file with the header of a PNG of that size: all png_size and problems read."""
    header: bytes = PNG_SIGNATURE + struct.pack(">I4sII", 13, b"IHDR", width, height)
    path.write_bytes(header + bytes(padding))
    return path


def test_the_committed_images_fit_github() -> None:
    for theme in THEMES:
        assert problems(image=image_of(theme=theme)) == []


def test_the_dark_image_is_the_first_one() -> None:
    # the one to upload: see CONTRIBUTING.md
    assert THEMES[0] == "dark"
    assert image_of(theme="dark").name == "social-preview-dark.png"
    assert source_of(theme="light").name == "social-preview-light.svg"


@pytest.mark.parametrize("theme", THEMES)
def test_the_picture_is_the_top_of_the_english_readme(
    theme: str, profile: Profile, texts: Texts
) -> None:
    svg: str = render(profile=profile, entries=texts["hero"], theme=theme)
    top: str = hero.render(
        profile=profile, entries=texts["hero"], theme=theme, layout=LAYOUT
    )
    assert written(svg=svg) == written(svg=top)
    root = parsed(svg=svg)
    # drawn at the size of the image, in the proportions of the top
    assert (root.attrib["width"], root.attrib["height"]) == (str(WIDTH), str(HEIGHT))
    assert root.attrib["viewBox"] == parsed(svg=top).attrib["viewBox"]
    # the image fills its frame: no rounded corner
    assert ' rx="0" ' in svg
    assert f' rx="{hero.SHAPES[LAYOUT].radius}" ' not in svg


def test_the_top_of_the_repository_has_the_shape_of_the_image(
    profile: Profile, texts: Texts
) -> None:
    assert shape_problems(profile=profile, entries=texts) == []


def test_a_top_of_another_shape_is_a_problem(profile: Profile, texts: Texts) -> None:
    changed: Texts = deepcopy(texts)
    # facts that no longer share a line: the wide picture gets higher
    changed["hero"]["facts"] = [
        "Engineering degree from Sup Galilée",
        "Three years at Société Générale Assurances",
        "Based in Paris, open to relocation",
    ]
    reported: str = (
        "social preview: the wide picture of the top is 880 x 462 pixels,"
        " the image must be 2 times as wide as it is high"
    )
    assert shape_problems(profile=profile, entries=changed) == [reported]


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
    """An empty folder for the pictures and their images, and a browser that draws a
    PNG of the right size without looking at the picture. Returns the addresses it
    was given."""
    monkeypatch.setattr(target=social, name="ROOT", value=tmp_path)
    monkeypatch.setattr(target=social, name="FOLDER", value=tmp_path / "social-preview")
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


def test_the_tool_writes_each_picture_then_draws_it(
    studio: list[str],
    tmp_path: Path,
    profile: Profile,
    texts: Texts,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(argv=[]) == 0
    folder: Path = tmp_path / "social-preview"
    assert [address.rpartition("/")[2] for address in studio] == [
        "social-preview-dark.svg",
        "social-preview-light.svg",
    ]
    for theme in THEMES:
        picture: Path = folder / f"social-preview-{theme}.svg"
        assert picture.read_text(encoding="utf-8") == render(
            profile=profile, entries=texts["hero"], theme=theme
        )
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


def test_a_top_of_another_shape_stops_the_tool_before_the_browser(
    studio: list[str],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # an image that would be less than twice as wide as it is high
    monkeypatch.setattr(target=social, name="HEIGHT", value=HEIGHT + 80)
    assert main(argv=[]) == 1
    assert capsys.readouterr().err.startswith(
        "error: social preview: the wide picture of the top is 880 x 440 pixels"
    )
    assert studio == []
    assert not (tmp_path / "social-preview").exists()
