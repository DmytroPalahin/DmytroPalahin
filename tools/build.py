"""Write the READMEs and their pictures from the files of content/.

    python -m tools.build            write the READMEs and the pictures of assets/hero/
    python -m tools.build --check    write nothing: say which files are out of date

The READMEs and the pictures are generated and committed: GitHub shows the files of
the repository, it runs nothing. Edit content/, run the build, commit both. `--check`
is what CI runs: a README edited by hand, or a change of content/ committed without
its build, fails it.
"""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING

from tools import ROOT, content, hero, readme
from tools.languages import LANGUAGES

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from tools.content import Profile, Texts


def outputs(profile: Profile, texts: dict[str, Texts]) -> dict[Path, str]:
    """Every generated file, with what it must contain."""
    files: dict[Path, str] = {}
    for language in LANGUAGES:
        entries: Texts = texts[language.code]
        files[language.readme] = readme.render(
            language=language, profile=profile, texts=entries
        )
        for theme in hero.THEMES:
            for layout in hero.LAYOUTS:
                files[hero.path_of(language, theme, layout)] = hero.render(
                    hero=entries["hero"], theme=theme, layout=layout
                )
    return files


def problems(profile: Profile, texts: dict[str, Texts]) -> list[str]:
    """What stops the build: entries that disagree, lines too long for their picture."""
    found: list[str] = content.problems(profile=profile, texts=texts)
    for code, entries in texts.items():
        if "hero" in entries:
            found.extend(hero.problems(code=code, hero=entries["hero"]))
    return found


def stale(files: dict[Path, str]) -> list[Path]:
    """The generated files that are missing, out of date, or no longer built."""
    outdated: list[Path] = [
        path
        for path, text in files.items()
        if not path.is_file() or path.read_text(encoding="utf-8") != text
    ]
    leftovers: list[Path] = [
        path for path in sorted(hero.FOLDER.glob("*.svg")) if path not in files
    ]
    return [*outdated, *leftovers]


def write(files: dict[Path, str]) -> None:
    for path in sorted(hero.FOLDER.glob("*.svg")):
        if path not in files:
            path.unlink()
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.build",
        description=(__doc__ or "").split("\n", maxsplit=1)[0],
    )
    parser.add_argument(
        "--check", action="store_true", help="write nothing, list the files out of date"
    )
    arguments: argparse.Namespace = parser.parse_args(argv)

    profile: Profile = content.load_profile()
    texts: dict[str, Texts] = content.load_all_texts()
    found: list[str] = problems(profile=profile, texts=texts)
    if found:
        print("\n".join(f"error: {problem}" for problem in found), file=sys.stderr)
        return 1

    files: dict[Path, str] = outputs(profile=profile, texts=texts)
    if arguments.check:
        outdated: list[Path] = stale(files=files)
        for path in outdated:
            print(f"out of date: {path.relative_to(ROOT)}", file=sys.stderr)
        if outdated:
            print("run: python -m tools.build", file=sys.stderr)
            return 1
        print(f"ok: {len(files)} generated files are up to date")
        return 0

    write(files=files)
    for path in files:
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
