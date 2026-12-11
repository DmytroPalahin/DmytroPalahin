"""The social preview of the repository: the image a shared link to it shows.

    python -m tools.social [--theme dark] [--theme light]

The page social-preview/social-preview.html is written from content/, in the colours
and the fonts of the pictures of the READMEs, then Chrome draws it: one PNG per theme
next to it, 1280 x 640 CSS pixels at twice the density, so 2560 x 1280 px, twice the
size GitHub recommends. GitHub has no API for this image: it is uploaded by hand, in
the settings of the repository (see CONTRIBUTING.md).
"""

from __future__ import annotations

import argparse
from html import escape
from string import Template
import struct
import sys
from typing import TYPE_CHECKING, Any

from tools import ROOT, content, hero
from tools.chrome import capture, find_chrome
from tools.hero import Type
from tools.languages import DEFAULT

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from tools.content import Profile
    from tools.hero import Palette

FOLDER: Path = ROOT / "social-preview"
SOURCE: Path = FOLDER / "social-preview.html"
# dark is the page as it opens; light is the page opened with #light
THEMES: tuple[str, ...] = ("dark", "light")
# CSS pixels of the page, and device pixels per CSS pixel
WIDTH = 1280
HEIGHT = 640
SCALE = 2
# the room that stays free on each side of the longest line: GitHub asks to keep the
# text away from the edges, which a site may crop
MARGIN = 96
# a shared link shows the image at about a third of its size: the type is large
NAME: Type = Type(size=40, leading=48, weight=600, spacing=0)
TITLE: Type = Type(size=88, leading=94, weight=600, spacing=-2)
ROLE: Type = Type(size=32, leading=40, weight=400, spacing=0)
ADDRESS: Type = Type(size=28, leading=36, weight=400, spacing=0)
# GitHub accepts an image of less than 1 MB
MAX_BYTES = 1_000_000
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# signature, then the first chunk: length, "IHDR", width, height
PNG_HEADER_BYTES = 24

PAGE: Template = Template("""\
<!doctype html>
<html lang="$tag" id="light">
  <head>
    <meta charset="utf-8" />
    <title>$name: social preview</title>
    <style>
      /* written by tools/social.py from content/: run `make social`, do not edit */
      :root {
        --surface: $dark_surface;
        --ink: $dark_ink;
        --muted: $dark_muted;
        --font-sans: $fonts;
      }

      /* the page opened with #light */
      :root:target {
        --surface: $light_surface;
        --ink: $light_ink;
        --muted: $light_muted;
      }

      html,
      body {
        width: ${width}px;
        height: ${height}px;
        margin: 0;
      }

      body {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        background: var(--surface);
        color: var(--ink);
        font-family: var(--font-sans);
        text-align: center;
        -webkit-font-smoothing: antialiased;
      }

      p,
      h1 {
        margin: 0;
        white-space: nowrap;
      }

      .name {
$name_type
      }

      h1 {
        margin-top: 28px;
$title_type
      }

      .role {
        margin-top: 30px;
        color: var(--muted);
$role_type
      }

      .address {
        margin-top: 56px;
        color: var(--muted);
$address_type
      }
    </style>
  </head>
  <body>
    <p class="name">$name</p>
    <h1>$title</h1>
    <p class="role">$role</p>
    <p class="address">$address</p>
  </body>
</html>
""")


def image_of(theme: str) -> Path:
    return FOLDER / f"social-preview-{theme}.png"


def address_of(theme: str) -> str:
    fragment: str = "" if theme == THEMES[0] else f"#{theme}"
    return SOURCE.resolve().as_uri() + fragment


def lines_of(profile: Profile, words: dict[str, Any]) -> dict[str, list[str]]:
    """What the page writes, block by block: the title is broken as on a phone."""
    return {
        "name": [profile.name],
        "title": list(words["headline_mobile"]),
        "role": [words["eyebrow"]],
        "address": [f"github.com/{profile.github}"],
    }


def type_of(kind: Type) -> str:
    """The declarations of a kind of line, as the rule of its block writes them."""
    declarations: list[str] = [
        f"font-size: {kind.size}px;",
        f"font-weight: {kind.weight};",
        f"line-height: {kind.leading}px;",
    ]
    if kind.spacing:
        declarations.append(f"letter-spacing: {kind.spacing:g}px;")
    return "\n".join(f"        {declaration}" for declaration in declarations)


def render(profile: Profile, words: dict[str, Any]) -> str:
    """The page of the social preview, from the facts and the [hero] of a language."""
    lines: dict[str, list[str]] = lines_of(profile=profile, words=words)
    dark: Palette = hero.PALETTES["dark"]
    light: Palette = hero.PALETTES["light"]
    return PAGE.substitute(
        tag=DEFAULT.tag,
        name=escape(lines["name"][0]),
        title="<br />".join(escape(line) for line in lines["title"]),
        role=escape(lines["role"][0]),
        address=escape(lines["address"][0]),
        fonts=hero.FONTS.replace("'", '"'),
        width=WIDTH,
        height=HEIGHT,
        dark_surface=dark.surface,
        dark_ink=dark.ink,
        dark_muted=dark.muted,
        light_surface=light.surface,
        light_ink=light.ink,
        light_muted=light.muted,
        name_type=type_of(kind=NAME),
        title_type=type_of(kind=TITLE),
        role_type=type_of(kind=ROLE),
        address_type=type_of(kind=ADDRESS),
    )


def page() -> str:
    """The page the files of content/ give: the default language writes it."""
    words: dict[str, Any] = content.load_texts(language=DEFAULT)["hero"]
    return render(profile=content.load_profile(), words=words)


def text_problems(profile: Profile, words: dict[str, Any]) -> list[str]:
    """The lines too long for the image; empty when each one fits."""
    kinds: dict[str, Type] = {
        "name": NAME,
        "title": TITLE,
        "role": ROLE,
        "address": ADDRESS,
    }
    room: int = WIDTH - 2 * MARGIN
    return [
        f"social preview: '{line}' needs about"
        f" {hero.width_of(line=line, kind=kinds[block]):.0f} pixels,"
        f" the image has {room}"
        for block, lines in lines_of(profile=profile, words=words).items()
        for line in lines
        if hero.width_of(line=line, kind=kinds[block]) > room
    ]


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
        address=address_of(theme=theme),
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
    words: dict[str, Any] = content.load_texts(language=DEFAULT)["hero"]
    too_long: list[str] = text_problems(profile=profile, words=words)
    if too_long:
        print("\n".join(f"error: {problem}" for problem in too_long), file=sys.stderr)
        return 1

    chrome: str = find_chrome()
    FOLDER.mkdir(parents=True, exist_ok=True)
    SOURCE.write_text(render(profile=profile, words=words), encoding="utf-8")
    failed = False
    for theme in arguments.theme or THEMES:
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
