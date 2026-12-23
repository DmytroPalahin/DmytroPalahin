# 📋 Changelog

What changed on the page, and in the way it is built. The format is the one of
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/): a section per version,
`[vMAJOR.MINOR.PATCH] - YYYY-MM-DD`, with its changes under Added, Changed, Removed or Fixed.

GitHub shows the files of `main`: a change is on the page as soon as its pull request is merged. A
version names a state of the page, and its tag publishes a
[release](https://github.com/DmytroPalahin/DmytroPalahin/releases) with the notes of its section.
[CONTRIBUTING.md](CONTRIBUTING.md#-changelog-and-releases) says what each number means.

## [Unreleased]

### Fixed

- `make github-settings` writes *GitHub Profile* in the About box, the spelling it has on GitHub: a
  run of the target no longer undoes it.

## [v1.1.0] - 2026-12-23

### Added

- Two projects, in the four languages: `repo-kanon`, an agent skill that audits a GitHub repository and
  sets up what it lacks, and `job-search-agents`, a job hunt run like a production pipeline, whose
  first step works. Every public repository is on the page again.

## [v1.0.2] - 2026-12-18

### Fixed

- The page no longer links a repository that stopped being public: its row leaves *Projects*, and
  the summary of *Experience* ends without the sentence that linked it, in the four languages. Both
  links led to a 404.

## [v1.0.1] - 2026-12-13

### Added

- `CONTRIBUTING.md` has a first run, step by step: every command in the order to run it, what it
  does, and what a successful run prints.

### Changed

- The About box of the repository says what the repository is in two words, *GitHub profile*, where
  it repeated the bio of the profile, and links the page of the profile, the one the repository
  builds.

### Fixed

- A change of a role, of a fact of the top, or of the sentence and the facts of *At a glance* no
  longer fails a test: three tests quoted the words of the page, and now check the same on words of
  their own.

## [v1.0.0] - 2026-12-12

The page rebuilt from data files, in a look of its own, and the repository brought to the standard of
my other ones. The issues [#6](https://github.com/DmytroPalahin/DmytroPalahin/issues/6) to
[#41](https://github.com/DmytroPalahin/DmytroPalahin/issues/41) tell the way there, one change each.

### Added

- **One source, four languages.** `content/` holds the facts of the profile in `profile.toml`, and the
  sentences of English, French, Russian and Ukrainian in one file each. `make build` writes the four
  READMEs and their pictures, and refuses a language that lacks a sentence.
- **The top**, as a picture: a status, the name in small type, then the roles as the headline, one per
  row and in one ink: *Data Engineer*, *AI Engineer*, *Analytics*. Two gray lines give the facts and
  the main skills, and a thin light closes the card.
- **Three buttons** under it, alike, each a small card with a hairline: the page of the project of my
  CV, LinkedIn, the email.
- **At a glance**: what I build in one sentence of large type, then four facts in a row, each a small
  gray name above its words: the place, the way of working, the degree, the languages.
- **Stack**: eight areas, written as a product page gives its specifications: the name of an area in
  bold, its technologies beside it, 122 in all.
- **Projects**: a table with the name of a project, what it is, and its technologies as labels. Every
  public repository is on the page: ten with a sentence, in four groups, the others with one line.
- **Experience**: the seven missions of my apprenticeship with their technologies, and a line that
  links the apprenticeship report.
- Every picture is an SVG the build draws, in a light and in a dark theme, in a wide layout and in one
  for a phone: the browser chooses with `<picture>`. The grays and the green are the ones of the pages
  of GitHub.
- `tools/`: the build of the READMEs and of their pictures, the measure of a text without a browser, a
  local preview of the page, the social preview drawn by Chrome from the picture of the top, the check
  of a commit message; typed, and tested at 100 % coverage.
- The standard of my other repositories: uv with a lockfile, Ruff, ty, pytest, pre-commit hooks, a CI
  with one required check, a weekly check of the links, Dependabot, and two rulesets kept as code.
  `main` changes through a signed pull request whose checks passed, and a tag `v*` is never moved or
  deleted.
- Releases: a tag `vX.Y.Z` on `main` runs the checks, then publishes a release with the notes of its
  section of this file and the two images of the social preview. `tools.changelog` reads the section
  and gives each of its paragraphs on one line, since a release breaks a line where its notes do; a
  test checks the form of the file.
- `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `docs/ARCHITECTURE.md`, this changelog, issue
  forms and a template of pull request.

### Changed

- The page says who I am, then shows the work: the top, a few facts, the stack, the projects, the
  experience. It was a CV in Markdown, with its education and a table of contacts.
- The project of my CV is one click away: the first button opens its page, which shows the CV and
  offers its PDF in English and in French.
- `pyproject.toml` carries no version of its own: the repository is versioned by its tags.

### Removed

- The 56 badges of the stack, drawn by another site at each visit: the page now loads nothing from
  elsewhere, no badge, no statistics card, no font.
- The former generator, which held the sentences of the four languages in one Python dictionary, the
  workflow of the contribution snake and `SETUP.md`: `CONTRIBUTING.md` is the manual of the repository.

## [v0.0.1] - 2024-10-16

### Added

- The first README of the profile: a greeting, a line about me, two cards of statistics drawn by
  other services, and two pictures that link LinkedIn and the email.
