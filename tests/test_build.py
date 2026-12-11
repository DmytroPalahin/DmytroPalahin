from pathlib import Path

import pytest

from tools import build, content, hero, languages, readme
from tools.build import main, outputs, stale
from tools.content import Texts, load_all_texts, load_profile
from tools.languages import LANGUAGES

# four READMEs, and for each language a picture by theme and by layout
GENERATED: int = len(LANGUAGES) * (1 + len(hero.THEMES) * len(hero.LAYOUTS))


def test_the_generated_files_of_the_repository_are_up_to_date() -> None:
    files: dict[Path, str] = outputs(profile=load_profile(), texts=load_all_texts())
    assert len(files) == GENERATED
    assert stale(files=files) == []


@pytest.fixture
def sandbox(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """An empty folder that the build takes for the repository: it reads the real
    content/ and writes there."""
    for module in (build, languages, readme):
        monkeypatch.setattr(target=module, name="ROOT", value=tmp_path)
    monkeypatch.setattr(target=hero, name="FOLDER", value=tmp_path / "assets" / "hero")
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
    assert len(list((sandbox / "assets" / "hero").glob("*.svg"))) == GENERATED - 4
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
    (sandbox / "assets" / "hero" / "ua-dark.svg").unlink()
    capsys.readouterr()
    assert main(argv=["--check"]) == 1
    assert "out of date: assets/hero/ua-dark.svg\n" in capsys.readouterr().err


def test_a_picture_that_is_no_longer_built_is_removed(
    sandbox: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(argv=[])
    # a picture left behind by a language whose code has changed
    leftover: Path = sandbox / "assets" / "hero" / "uk-light.svg"
    leftover.write_text("<svg/>\n", encoding="utf-8")
    capsys.readouterr()
    assert main(argv=["--check"]) == 1
    assert "out of date: assets/hero/uk-light.svg\n" in capsys.readouterr().err
    assert main(argv=[]) == 0
    assert not leftover.exists()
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


def test_a_line_too_long_for_its_picture_stops_the_build(
    sandbox: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    texts: dict[str, Texts] = load_all_texts()
    texts["en"]["hero"]["headline"] = [
        "A title far too long to be written on one single line of the wide picture"
    ]
    without(texts=texts, monkeypatch=monkeypatch)
    assert main(argv=[]) == 1
    assert "error: en.toml: [hero] headline: 'A title far too long" in (
        capsys.readouterr().err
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
        for key in ("alt", "eyebrow", "headline", "headline_mobile", "subline")
    ]
