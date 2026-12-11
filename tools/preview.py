"""Render the READMEs as local pages that look like the profile on GitHub.

    python -m tools.preview    write dist/preview/<language>.html

GitHub shows a README only once it is pushed. The preview shows it before: one page
per language, in one file, with a button for the theme. A page chooses each picture
the way a browser reads <picture>: the first <source> whose condition holds, else
the <img>; so a mistake in the order of the sources shows here. The badges of the
projects are the only pictures it loads from the network.

The styles approximate the ones of github.com. They tell whether the page is
readable and balanced, not where each pixel falls.
"""

from __future__ import annotations

import base64
import re
from string import Template
import sys
from typing import TYPE_CHECKING

from markdown_it import MarkdownIt

from tools import ROOT, readme
from tools.draw import LAYOUTS, THEMES
from tools.languages import LANGUAGES

if TYPE_CHECKING:
    from pathlib import Path

    from tools.languages import Language

FOLDER: Path = ROOT / "dist" / "preview"
PICTURE: re.Pattern[str] = re.compile(r"<picture>.*?</picture>", flags=re.DOTALL)
SOURCE: re.Pattern[str] = re.compile(
    r'<source media="(?P<media>[^"]*)" srcset="(?P<file>[^"]*)">'
)
# the <img> of a <picture>: its file, then the attributes the page keeps
IMAGE: re.Pattern[str] = re.compile(r'<img src="(?P<file>[^"]*)"(?P<rest>[^>]*)>')
LINK: re.Pattern[str] = re.compile(r'href="(?P<readme>README(?:\.[a-z]{2})?\.md)"')
# what a condition of a <source> asks of the reader: a theme, a layout, or None
# for the one it does not ask about
CONDITIONS: dict[str, tuple[str | None, str | None]] = {
    readme.DARK: ("dark", None),
    readme.NARROW: (None, "narrow"),
}

STYLES: Template = Template("""
:root {
  color-scheme: light;
  --canvas: #ffffff; --ink: #1f2328; --muted: #59636e; --line: #d1d9e0;
  --soft: #d1d9e0b3; --link: #0969da; --code: #818b981f; --row: #f6f8fa;
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --canvas: #0d1117; --ink: #f0f6fc; --muted: #9198a1; --line: #3d444d;
  --soft: #3d444db3; --link: #4493f8; --code: #656c7633; --row: #151b23;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--canvas); color: var(--ink);
  font: 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans",
    Helvetica, Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji";
  -webkit-text-size-adjust: 100%;
}
.bar {
  display: flex; justify-content: space-between; align-items: center;
  max-width: 896px; margin: 16px auto 0; padding: 0 2px;
  color: var(--muted); font-size: 12px;
}
.bar button {
  font: inherit; color: inherit; background: none; cursor: pointer;
  border: 1px solid var(--line); border-radius: 6px; padding: 3px 10px;
}
.box {
  max-width: 896px; margin: 12px auto 48px; padding: 24px;
  border: 1px solid var(--line); border-radius: 6px;
}
@media (max-width: 928px) {
  .bar { margin: 12px 16px 0; }
  .box { margin: 12px 16px 32px; padding: 16px; }
}
.markdown-body > :first-child { margin-top: 0; }
.markdown-body > :last-child { margin-bottom: 0; }
.markdown-body p, .markdown-body ul, .markdown-body table { margin: 0 0 16px; }
.markdown-body h2, .markdown-body h3 {
  margin: 24px 0 16px; font-weight: 600; line-height: 1.25;
}
.markdown-body h2 {
  padding-bottom: .3em; font-size: 1.5em; border-bottom: 1px solid var(--soft);
}
.markdown-body h3 { font-size: 1.25em; }
.markdown-body ul { padding-left: 2em; }
.markdown-body li + li { margin-top: .25em; }
.markdown-body a {
  color: var(--link); text-decoration: underline; text-underline-offset: .2rem;
}
.markdown-body strong, .markdown-body b { font-weight: 600; }
.markdown-body sub {
  font-size: 75%; line-height: 0; position: relative; vertical-align: baseline;
  bottom: -.25em;
}
.markdown-body code {
  padding: .2em .4em; background: var(--code); border-radius: 6px;
  font: 85% ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
}
.markdown-body table {
  display: block; width: max-content; max-width: 100%; overflow: auto;
  border-spacing: 0; border-collapse: collapse;
}
.markdown-body th, .markdown-body td {
  padding: 6px 13px; border: 1px solid var(--line);
}
.markdown-body th { font-weight: 600; }
.markdown-body hr {
  height: .25em; margin: 24px 0; border: 0; background: var(--line);
}
.markdown-body img { max-width: 100%; vertical-align: middle; }
.markdown-body tbody tr:nth-child(2n) { background: var(--row); }
.markdown-body img.shot { display: none; }
@media (min-width: ${wide}px) {
  :root[data-theme="light"] img.shot.light.wide,
  :root[data-theme="dark"] img.shot.dark.wide { display: inline; }
}
@media (max-width: ${narrow}px) {
  :root[data-theme="light"] img.shot.light.narrow,
  :root[data-theme="dark"] img.shot.dark.narrow { display: inline; }
}
""")

# the theme comes from the address (page.html#dark), else from the system; the
# links to the other languages carry it along
SCRIPT = """
(function () {
  var root = document.documentElement;
  var button = document.getElementById("theme");
  function apply(theme) {
    root.dataset.theme = theme;
    button.textContent = theme === "dark" ? "Light" : "Dark";
    document.querySelectorAll("a[data-readme]").forEach(function (link) {
      link.hash = theme;
    });
  }
  var asked = location.hash.slice(1);
  var dark = matchMedia("(prefers-color-scheme: dark)").matches;
  apply(asked === "dark" || asked === "light" ? asked : dark ? "dark" : "light");
  button.addEventListener("click", function () {
    apply(root.dataset.theme === "dark" ? "light" : "dark");
  });
})();
"""

PAGE: Template = Template("""<!doctype html>
<html lang="$tag" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview: $name</title>
<style>$styles</style>
</head>
<body>
<div class="bar">
<span>Preview of $name, not the page of GitHub</span>
<button id="theme" type="button">Dark</button>
</div>
<div class="box"><article class="markdown-body">
$body</article></div>
<script>$script</script>
</body>
</html>
""")


def page_of(language: Language) -> Path:
    return FOLDER / f"{language.code}.html"


def holds(media: str, theme: str, layout: str) -> bool:
    """Whether a reader with this theme and this layout meets a condition."""
    for condition in media.split(" and "):
        if condition not in CONDITIONS:
            raise ValueError(f"the preview does not know the condition '{condition}'")
        wanted_theme, wanted_layout = CONDITIONS[condition]
        if wanted_theme not in (None, theme) or wanted_layout not in (None, layout):
            return False
    return True


def image_of(picture: str) -> re.Match[str]:
    """The <img> of a <picture>: what a reader without <source> is shown."""
    image: re.Match[str] | None = IMAGE.search(picture)
    if image is None:
        raise ValueError("a <picture> of the README has no <img>")
    return image


def chosen(picture: str, theme: str, layout: str) -> str:
    """The file of a <picture> that a browser shows to this reader."""
    image: re.Match[str] = image_of(picture=picture)
    for source in SOURCE.finditer(picture):
        if holds(media=source["media"], theme=theme, layout=layout):
            return source["file"]
    return image["file"]


def embedded(picture: str) -> str:
    """Every picture a <picture> can show, inside the page; the styles show one."""
    rest: str = image_of(picture=picture)["rest"]
    tags: list[str] = []
    for theme in THEMES:
        for layout in LAYOUTS:
            file: Path = ROOT / chosen(picture=picture, theme=theme, layout=layout)
            data: str = base64.b64encode(file.read_bytes()).decode("ascii")
            tags.append(
                f'<img class="shot {theme} {layout}"'
                f' src="data:image/svg+xml;base64,{data}"{rest}>'
            )
    return "".join(tags)


def render(language: Language) -> str:
    """The page of a language, from its README as it is on the disk."""
    pages: dict[str, str] = {
        other.readme.name: page_of(other).name for other in LANGUAGES
    }
    markdown: MarkdownIt = MarkdownIt("commonmark").enable("table")
    body: str = markdown.render(language.readme.read_text(encoding="utf-8"))
    body = PICTURE.sub(lambda found: embedded(picture=found[0]), body)
    body = LINK.sub(lambda found: f'href="{pages[found["readme"]]}" data-readme', body)
    return PAGE.substitute(
        tag=language.tag,
        name=language.readme.name,
        styles=STYLES.substitute(
            wide=readme.NARROW_WIDTH + 1, narrow=readme.NARROW_WIDTH
        ),
        body=body,
        script=SCRIPT,
    )


def main() -> int:
    FOLDER.mkdir(parents=True, exist_ok=True)
    for language in LANGUAGES:
        path: Path = page_of(language)
        path.write_text(render(language=language), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
