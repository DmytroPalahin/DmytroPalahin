# 📋 Changelog

What changed on the page, and in the way it is built.

The page has no version: GitHub shows the files of `main`, and merging a pull request is the publication.
An entry is therefore dated by the day of its merge and names its issue. The sections are the ones of
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/): Added, Changed, Removed, Fixed.

## 2026-12-12 · Version tags that stay where they are

[#39](https://github.com/DmytroPalahin/DmytroPalahin/issues/39)

### Added

- A second ruleset, `release tags`, kept in `.github/rulesets/release-tags.json`: a tag `v*` is never
  moved or deleted, by the owner either. The tests know both rulesets, and `CONTRIBUTING.md`
  describes them in one table.

## 2026-12-12 · Three buttons alike

[#37](https://github.com/DmytroPalahin/DmytroPalahin/issues/37)

### Changed

- *View CV* is a small card with a hairline, as *LinkedIn* and *Email*. It was a box full of ink,
  the only one of the three: it read as a thing apart, not as the first of three buttons.

### Removed

- The `primary` key of a button in `profile.toml`: no button is the main one.

## 2026-12-12 · A sentence and four facts at a glance

[#35](https://github.com/DmytroPalahin/DmytroPalahin/issues/35)

### Changed

- The block at a glance says what I build in one sentence of large type, then gives four facts in a
  row, each a small gray name above its words: the place, the way of working, the degree, the
  languages. On a phone the facts are one under the other. It was one centred paragraph in two
  colours, where no fact had a place of its own.
- `profile.toml` lists the facts of the block; a language names each one and gives its words. A
  language that misses a fact, and facts too wide for their row, stop the build.

### Removed

- The asterisks that marked the bright words of a statement.

## 2026-12-12 · A stack easier to read

[#33](https://github.com/DmytroPalahin/DmytroPalahin/issues/33)

### Changed

- The technologies of the stack have the ink of the names of their areas, in place of a gray, and a
  larger type: 16 px on a computer, 14.5 px on a phone. A name is told by its weight.

## 2026-12-12 · The CV shown, not downloaded

[#31](https://github.com/DmytroPalahin/DmytroPalahin/issues/31)

### Changed

- The main button says *View CV* and opens the page of the project of the CV, `cv-latex`, which shows
  the CV and offers its PDF in English and in French. It linked a PDF: a click started a download,
  and the Russian and the Ukrainian pages handed the English file.
- The French page opens the French page of that project.

## 2026-12-12 · The roles in one colour

[#29](https://github.com/DmytroPalahin/DmytroPalahin/issues/29)

### Changed

- The three roles of the headline have one colour, the ink of the name above them. Lit from above,
  *Analytics* was gray and read as the least of the three.
- The two images of the social preview are drawn again.

### Removed

- The gradient of the headline and its grays: the palette holds what a picture uses.

## 2026-12-12 · Buttons of its own

[#27](https://github.com/DmytroPalahin/DmytroPalahin/issues/27)

### Changed

- *Download CV* is a box full of the ink of its theme, with rounded corners, in place of a blue
  capsule. *LinkedIn* and *Email* are quiet buttons, a small card with a hairline, in place of a blue
  word and a chevron.

### Removed

- The blue: the palette has no other colour than its grays and the green of a status.

### Fixed

- A link had no background: with a system in one theme and GitHub in the other, its word was read on
  a page of the wrong theme. Every button now draws its own.

## 2026-12-12 · Colours of its own

[#25](https://github.com/DmytroPalahin/DmytroPalahin/issues/25)

### Changed

- The cards, their text and their hairlines take the grays of the pages of GitHub in each theme, and
  the dot of the status its green, in place of the colours of another site, copied value for value.
- The headline is lit from above: *Data Engineer* is its brightest role, *Analytics* its grayest. The
  silver that crossed it from the side is gone.
- Every picture and the two images of the social preview are drawn again.

## 2026-12-12 · The roles without their periods

[#23](https://github.com/DmytroPalahin/DmytroPalahin/issues/23)

### Changed

- The headline of the top writes a role as `profile.toml` does, without a period, and gives it a row of
  its own at every width: *Data Engineer*, *AI Engineer*, *Analytics*. On a computer the type is 60 px
  for three rows, and the picture is still twice as wide as it is high.
- The two images of the social preview are drawn again.

## 2026-12-12 · The buttons on one row on a phone

[#21](https://github.com/DmytroPalahin/DmytroPalahin/issues/21)

### Fixed

- On a phone the three buttons took two rows since *Download CV*: a button now has a smaller picture
  for a narrow screen, chosen by `<picture>` as the other pictures are, and each one is shown at its own
  size.

## 2026-12-12 · The stack as specifications

[#19](https://github.com/DmytroPalahin/DmytroPalahin/issues/19)

### Changed

- **Stack** is written as a product page gives its specifications: the name of an area in ink, its
  technologies as gray text, a hairline between two areas. On a phone the name is above its technologies.

### Removed

- The 122 capsules of the stack and the two lights of its card: with them the capsules and the lights
  leave `tools/draw.py`. The page is now in one look from its top to its stack.

## 2026-12-12 · At a glance, in one paragraph

[#17](https://github.com/DmytroPalahin/DmytroPalahin/issues/17)

### Changed

- **At a glance** is one paragraph of large type: where I am, the degree, the languages, what I build.
  Its words that matter are in ink, the others in gray.

### Removed

- The four tiles with a figure each, and the table of three rows under them.
- `highlights` and `glance` of `content/profile.toml`, and `[highlights]` of each language: a language
  now gives one `statement` under `[glance]`, its bright words between two asterisks.

## 2026-12-12 · One button, two links

[#15](https://github.com/DmytroPalahin/DmytroPalahin/issues/15)

### Changed

- The CV is the one button of the page: a blue capsule that says *Download CV*.
- LinkedIn and the email are links, a blue word and a chevron, no longer two capsules with a hairline.

## 2026-12-12 · The top as a product page

[#13](https://github.com/DmytroPalahin/DmytroPalahin/issues/13)

### Changed

- The top of the page has a look of its own, no longer the one of my LinkedIn banner: the name in small
  type, the roles as the headline, a sentence each, in the grays of a metal.
- The status is a line, not a capsule; the facts and the main skills are two gray lines under the
  headline. A thin light at the foot of the card replaces the two lights of its corner.
- The social preview follows: it is the wide picture of the top.
- `pills` of `content/profile.toml` is now `skills`: the top draws no capsule.

## 2026-12-12 · A shorter page, after its review

[#11](https://github.com/DmytroPalahin/DmytroPalahin/issues/11)

### Added

- **Stack**: an eighth area, computer science and mathematics, and what my CV, the apprenticeship report
  and the courses of the school name: 122 technologies in place of 70.
- **Experience**: the seven missions of my CV in place of four, and a line that links the apprenticeship
  report.

### Changed

- The name at the top is smaller: the roles under it are what a reader keeps.
- The last line of the top says *Computer Science Engineer* in every language, and names Sup Galilée as a
  school of engineering.
- **At a glance** says who I am: the tiles are the studies, the languages, the projects and the awards,
  and the table has three rows of a few words. The apprenticeship is told once, under *Experience*.

### Removed

- The badges of the checks, under each project and at the bottom of the page: the page loads nothing
  from another site.
- **How I work**, and the Telegram button.

### Fixed

- In Safari the roles of the top left their place and lost the dots between them: a line of two colours
  is now one `<text>` per colour, not a `<text>` of several `<tspan>` with one `textLength`.

## 2026-12-11 · The page in the look of my banner

[#9](https://github.com/DmytroPalahin/DmytroPalahin/issues/9)

### Added

- A picture at the top of each README, drawn like my LinkedIn banner and the social preview of cv-latex:
  a status in a capsule, the name, the roles, the main skills as capsules and a line of facts, on a card
  with two soft lights in its corner.
- Buttons under the picture, each a capsule: the CV of the language, LinkedIn, the email, Telegram.
- **At a glance**: four figures on tiles, then a table of four rows (focus, education, languages,
  interests).
- **Stack** as one card: seven areas, a capsule per technology, with a new area for AI (LLMs, RAG, AI
  agents, LangChain, LangGraph, MCP).
- The state of the checks of each project, as a badge under its name, and the one of this repository at
  the bottom of the page.
- `tools.typeset`: the width of a text from a table of character widths, so that the build draws a
  capsule around a word and breaks a row without a browser.
- `tools.draw`: the two palettes and the shapes the pictures share.
- This changelog.

### Changed

- The projects are a table: the name and the checks of a project, then what it is, with its stack as
  labels under the sentence.
- The social preview is the picture of the top of the English README, drawn at 1280 × 640 px. The build
  refuses a top that is no longer twice as wide as it is high.
- The technologies of a project and of a mission are labels, not a line of small text.
- The line of languages opens the page, above the picture.
- The description and the topics of the repository say who I am before how the page is built.

### Removed

- The former picture of the top: a role, a title and a line of facts, as text on a plain surface.
- The table of the stack, and the line of contacts at the bottom: the card and the buttons replace them.
- `social-preview/social-preview.html`: the page Chrome drew the social preview from.

## 2026-12-11 · One source, four languages

[#6](https://github.com/DmytroPalahin/DmytroPalahin/issues/6)

### Added

- `content/`: the facts of the profile in `profile.toml`, and the sentences of English, French, Russian
  and Ukrainian in one file each. The build refuses a language that lacks a sentence.
- `tools/`: the build of the READMEs and of their pictures, a local preview, the social preview, the
  check of a commit message; typed, and tested at 100 % coverage.
- The standard of my other repositories: uv with a lockfile, Ruff, ty, pytest, pre-commit hooks, a CI
  with one required check, a weekly check of the links, Dependabot, a ruleset for `main` kept as code.
- `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `docs/ARCHITECTURE.md`, issue forms and a
  template of pull request.

### Changed

- Every public repository is on the page: the ones brought to the standard with a sentence and their
  technologies, the others with one line.
- The files of Ukrainian are named `ua`.

### Removed

- The former generator, which held the sentences of the four languages in one Python dictionary.
