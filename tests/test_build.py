from pathlib import Path
import re

import pytest

from tools import ROOT, build, content, draw, languages, readme, social
from tools.build import PICTURES, main, outputs, stale
from tools.content import Texts, load_all_texts, load_profile
from tools.draw import LAYOUTS, THEMES
from tools.languages import LANGUAGES

BUTTONS: int = len(load_profile().buttons)
# for each language a README and its pictures by theme and by layout, then the
# buttons by theme, then the social preview by theme
DRAWN: int = len(LANGUAGES) * len(PICTURES) * len(THEMES) * len(
    LAYOUTS
) + BUTTONS * len(THEMES)
GENERATED: int = len(LANGUAGES) + DRAWN + len(social.THEMES)
# a picture of a README, as the page names it
NAMED: re.Pattern[str] = re.compile(r'(?:src|srcset)="(assets/[^"]+)"')
# what a picture would use to load something, or to run something
LOADERS: tuple[str, ...] = ("href", "<image", "<style", "<script", "@import", "url(h")


def test_the_generated_files_of_the_repository_are_up_to_date() -> None:
    files: dict[Path, str] = outputs(profile=load_profile(), texts=load_all_texts())
    assert len(files) == GENERATED
    assert stale(files=files) == []


def test_a_readme_names_the_pictures_the_build_draws() -> None:
    files: dict[Path, str] = outputs(profile=load_profile(), texts=load_all_texts())
    named: set[Path] = {
        ROOT / address
        for language in LANGUAGES
        for address in NAMED.findall(files[language.readme])
    }
    assert named == {path for path in files if path.is_relative_to(build.ASSETS)}


def test_a_picture_loads_nothing() -> None:
    files: dict[Path, str] = outputs(profile=load_profile(), texts=load_all_texts())
    for path, text in files.items():
        if path.suffix == ".svg":
            assert not [loader for loader in LOADERS if loader in text], path.name


@pytest.fixture
def sandbox(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """An empty folder that the build takes for the repository: it reads the real
    content/ and writes there."""
    for module in (build, languages, readme):
        monkeypatch.setattr(target=module, name="ROOT", value=tmp_path)
    for module in (build, draw):
        monkeypatch.setattr(target=module, name="ASSETS", value=tmp_path / "assets")
    monkeypatch.setattr(target=social, name="FOLDER", value=tmp_path / "social-preview")
    return tmp_path


def without(texts: dict[str, Texts], monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the build read these sentences in place of the ones of content/."""
    monkeypatch.setattr(target=content, name="load_all_texts", value=lambda: texts)


def test_the_build_writes_every_file(
    sandbox: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(argv=[]) == 0
    assert sorted(path.name for path in sandbox.glob("*.md")) == [
        "README.fr.md",
        "README.md",
        "README.ru.md",
        "README.ua.md",
    ]
    assert len(list((sandbox / "assets").rglob("*.svg"))) == DRAWN
    assert sorted(path.name for path in (sandbox / "social-preview").iterdir()) == [
        "social-preview-dark.svg",
        "social-preview-light.svg",
    ]
    assert "wrote README.md\n" in capsys.readouterr().out


def test_the_check_passes_after_a_build(
    sandbox: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(argv=[])
    capsys.readouterr()
    assert main(argv=["--check"]) == 0
    assert capsys.readouterr().out == (
        f"ok: {GENERATED} generated files are up to date\n"
    )


def test_the_check_fails_before_the_first_build(
    sandbox: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(argv=["--check"]) == 1
    error: str = capsys.readouterr().err
    assert error.count("out of date: ") == GENERATED
    assert error.endswith("run: python -m tools.build\n")
    # the check writes nothing
    assert list(sandbox.iterdir()) == []


def test_a_readme_edited_by_hand_fails_the_check(
    sandbox: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(argv=[])
    edited: Path = sandbox / "README.fr.md"
    edited.write_text(
        edited.read_text(encoding="utf-8") + "\nA line.\n", encoding="utf-8"
    )
    capsys.readouterr()
    assert main(argv=["--check"]) == 1
    assert capsys.readouterr().err == (
        "out of date: README.fr.md\nrun: python -m tools.build\n"
    )


def test_a_missing_picture_fails_the_check(
    sandbox: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(argv=[])
    (sandbox / "assets" / "stack" / "ua-dark.svg").unlink()
    capsys.readouterr()
    assert main(argv=["--check"]) == 1
    assert "out of date: assets/stack/ua-dark.svg\n" in capsys.readouterr().err


def test_a_picture_that_is_no_longer_built_is_removed(
    sandbox: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(argv=[])
    # a picture left behind by a language whose code has changed, and another by
    # a kind of picture the page no longer has
    leftovers: list[Path] = [
        sandbox / "assets" / "hero" / "uk-light.svg",
        sandbox / "assets" / "banner" / "en-dark.svg",
    ]
    for leftover in leftovers:
        leftover.parent.mkdir(exist_ok=True)
        leftover.write_text("<svg/>\n", encoding="utf-8")
    capsys.readouterr()
    assert main(argv=["--check"]) == 1
    error: str = capsys.readouterr().err
    assert "out of date: assets/hero/uk-light.svg\n" in error
    assert "out of date: assets/banner/en-dark.svg\n" in error
    assert main(argv=[]) == 0
    assert not any(leftover.exists() for leftover in leftovers)
    assert main(argv=["--check"]) == 0


def test_the_build_gives_the_same_files_twice(sandbox: Path) -> None:
    main(argv=[])
    first: dict[Path, bytes] = {
        path: path.read_bytes() for path in sandbox.rglob("*") if path.is_file()
    }
    main(argv=[])
    assert first == {
        path: path.read_bytes() for path in sandbox.rglob("*") if path.is_file()
    }


def test_a_missing_sentence_stops_the_build(
    sandbox: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    texts: dict[str, Texts] = load_all_texts()
    del texts["ru"]["more"]["uvkit"]
    without(texts=texts, monkeypatch=monkeypatch)
    assert main(argv=[]) == 1
    assert capsys.readouterr().err == "error: ru.toml: [more] has no entry 'uvkit'\n"
    assert list(sandbox.iterdir()) == []


def test_a_sentence_that_cannot_be_drawn_stops_the_build(
    sandbox: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    texts: dict[str, Texts] = load_all_texts()
    texts["fr"]["glance"]["statement"] = "Basé à *Paris. Ouvert aux postes à distance."
    without(texts=texts, monkeypatch=monkeypatch)
    assert main(argv=[]) == 1
    assert capsys.readouterr().err == (
        "error: fr.toml: [glance] statement: a '*' opens bright words that no '*'"
        " closes\n"
    )
    assert list(sandbox.iterdir()) == []


def test_a_language_without_its_picture_is_reported_once(
    sandbox: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    texts: dict[str, Texts] = load_all_texts()
    del texts["fr"]["hero"]
    without(texts=texts, monkeypatch=monkeypatch)
    assert main(argv=[]) == 1
    assert capsys.readouterr().err.splitlines() == [
        f"error: fr.toml: [hero] has no entry '{key}'"
        for key in ("facts", "place", "status")
    ]


def test_a_top_that_is_no_longer_a_social_preview_stops_the_build(
    sandbox: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    texts: dict[str, Texts] = load_all_texts()
    # facts that no longer share a line: the wide picture gets higher
    texts["en"]["hero"]["facts"] = [
        "Engineering degree from Sup Galilée",
        "Three years at Société Générale Assurances",
        "Based in Paris, open to relocation",
    ]
    without(texts=texts, monkeypatch=monkeypatch)
    assert main(argv=[]) == 1
    assert capsys.readouterr().err == (
        "error: social preview: the wide picture of the top is 880 x 462 pixels,"
        " the image must be 2 times as wide as it is high\n"
    )
    assert list(sandbox.iterdir()) == []
