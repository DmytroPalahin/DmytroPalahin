"""The social preview of the repository: the image a shared link to it shows.

    python -m tools.social [--theme dark] [--theme light]

The social preview is the picture of the top of the English README, without its
rounded corners: `python -m tools.build` writes it as social-preview-<theme>.svg,
1280 x 640 pixels. This module has Chrome draw each one into a PNG next to it, at
twice the density, so 2560 x 1280 px, twice the size GitHub recommends. GitHub
has no API for this image: it is uploaded by hand, in the settings of the
repository (see CONTRIBUTING.md).
"""

from __future__ import annotations

import argparse
import struct
import sys
from typing import TYPE_CHECKING, Any

from tools import ROOT, content, hero
from tools.chrome import capture, find_chrome
from tools.languages import DEFAULT

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from tools.content import Profile, Texts

FOLDER: Path = ROOT / "social-preview"
# dark is the one to upload: it is the banner of my other pages
THEMES: tuple[str, ...] = ("dark", "light")
# the layout of the picture of the top that has the shape of a social preview
LAYOUT = "wide"
# CSS pixels of the image, and device pixels per CSS pixel
WIDTH = 1280
HEIGHT = 640
SCALE = 2
# GitHub accepts an image of less than 1 MB
MAX_BYTES = 1_000_000
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# signature, then the first chunk: length, "IHDR", width, height
PNG_HEADER_BYTES = 24


def source_of(theme: str) -> Path:
    return FOLDER / f"social-preview-{theme}.svg"


def image_of(theme: str) -> Path:
    return FOLDER / f"social-preview-{theme}.png"


def render(profile: Profile, entries: dict[str, Any], theme: str) -> str:
    """The SVG of the social preview, from the facts and the [hero] of a language."""
    return hero.render(
        profile=profile,
        entries=entries,
        theme=theme,
        layout=LAYOUT,
        square=True,
        shown_width=WIDTH,
    )


def shape_problems(profile: Profile, entries: Texts) -> list[str]:
    """Why the picture of the top cannot be the social preview; empty when it can."""
    width, height = hero.size_of(
        profile=profile, entries=entries["hero"], layout=LAYOUT
    )
    if width * HEIGHT == height * WIDTH:
        return []
    problem: str = (
        f"social preview: the {LAYOUT} picture of the top is {width} x {height}"
        f" pixels, the image must be {WIDTH // HEIGHT} times as wide as it is high"
    )
    return [problem]


def png_size(path: Path) -> tuple[int, int]:
    """Width and height of a PNG in pixels, read from its header."""
    with path.open(mode="rb") as file:
        header: bytes = file.read(PNG_HEADER_BYTES)
    if (
        len(header) < PNG_HEADER_BYTES
        or not header.startswith(PNG_SIGNATURE)
        or header[12:16] != b"IHDR"
    ):
        raise ValueError(f"{path.name} is not a PNG image")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def problems(
    image: Path, width: int = WIDTH, height: int = HEIGHT, limit: int = MAX_BYTES
) -> list[str]:
    """What makes an image unfit for GitHub: its size in pixels, its weight."""
    found: list[str] = []
    expected: tuple[int, int] = (width * SCALE, height * SCALE)
    size: tuple[int, int] = png_size(path=image)
    if size != expected:
        found.append(
            f"{image.name} is {size[0]} x {size[1]} px,"
            f" not {expected[0]} x {expected[1]}"
        )
    weight: int = image.stat().st_size
    if weight >= limit:
        found.append(f"{image.name} weighs {weight} bytes, the limit is {limit}")
    return found


def screenshot(chrome: str, theme: str) -> Path:
    image: Path = image_of(theme=theme)
    capture(
        chrome=chrome,
        address=source_of(theme=theme).resolve().as_uri(),
        image=image,
        width=WIDTH,
        height=HEIGHT,
        scale=SCALE,
    )
    return image


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.social",
        description=(__doc__ or "").split("\n", maxsplit=1)[0],
    )
    parser.add_argument(
        "--theme",
        action="append",
        choices=THEMES,
        help="theme to build (repeatable, default: all)",
    )
    arguments: argparse.Namespace = parser.parse_args(argv)

    profile: Profile = content.load_profile()
    entries: Texts = content.load_texts(language=DEFAULT)
    unfit: list[str] = shape_problems(profile=profile, entries=entries)
    if unfit:
        print("\n".join(f"error: {problem}" for problem in unfit), file=sys.stderr)
        return 1

    chrome: str = find_chrome()
    FOLDER.mkdir(parents=True, exist_ok=True)
    failed = False
    for theme in arguments.theme or THEMES:
        source_of(theme=theme).write_text(
            render(profile=profile, entries=entries["hero"], theme=theme),
            encoding="utf-8",
        )
        image: Path = screenshot(chrome=chrome, theme=theme)
        found: list[str] = problems(image=image)
        for problem in found:
            print(f"error: {problem}", file=sys.stderr)
        if found:
            failed = True
        else:
            print(f"✓ {image.relative_to(ROOT)} ({image.stat().st_size // 1000} kB)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
