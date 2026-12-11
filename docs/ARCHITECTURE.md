# 🧱 Architecture

How the profile is built, and why it is built this way. [CONTRIBUTING.md](../CONTRIBUTING.md) is the
manual: the commands, the rules of the repository, the settings of GitHub.

## 🎯 Goals and non-goals

### Goals

- **One page, four languages, one set of facts.** A project, a date or a technology is written once; a
  language adds its sentences. No language can fall behind unnoticed.
- **A page that reads well everywhere.** GitHub in a light or a dark theme, a computer or a phone, the
  website or the mobile applications.
- **Nothing to break.** The page depends on no service: no badge server, no statistics card, no image
  hosted elsewhere. What GitHub shows is in the repository.
- **The same standard as a product repository.** Typed and tested tooling, pinned dependencies, a
  protected `main`, checks before a commit and before a merge.

### Non-goals

- **No releases, no changelog.** The page has one version, the one on `main`; the history of `main` and
  its pull requests say what changed.
- **No deployment.** GitHub shows the files of `main`: nothing is built or published by a workflow.
- **No live data.** Contribution graphs, counters and "last activity" widgets are left out on purpose: they
  date, they fail with the service that draws them, and they say little about the work.

## 📁 Repository layout

```text
content/
  profile.toml          the facts: links, repositories, technologies, stack, addresses of the proofs
  en.toml fr.toml ru.toml ua.toml    the sentences of each language
tools/
  languages.py          the languages: code, name, README, file of sentences
  content.py            reads content/ into typed records, and lists what the files disagree on
  hero.py               the picture of the top of a README, as an SVG
  readme.py             the Markdown of a README
  build.py              writes the READMEs and the pictures; --check compares instead
  preview.py            the READMEs as local pages, to read before a push
  social.py chrome.py   the social preview, drawn by Chrome
  commit_msg.py         the check of a commit message
  slug.py               the anchors GitHub gives to headings, for the test of the links
tests/                  one file per tool, and the files that no tool owns: workflows, ruleset, links
README.md README.fr.md README.ru.md README.ua.md    generated
assets/hero/            generated: <language>-<theme>[-narrow].svg
social-preview/         generated: the two images of the social preview
docs/ARCHITECTURE.md    this file
.github/                workflows, Dependabot, ruleset, issue forms, template of a pull request
```

## 🔄 Content pipeline

```text
content/profile.toml ─┐
content/<lang>.toml  ─┴─> tools.content ──> problems? ── yes ──> the build stops and lists them
                                │ no
                                ├──> tools.hero   ──> assets/hero/<lang>-<theme>[-narrow].svg
                                └──> tools.readme ──> README[.<lang>].md
```

1. **Read.** `tools.content` reads `profile.toml` into frozen records (`Profile`, `Group`, `Project`,
   `Mission`, `Area`) and each language into tables of sentences.
2. **Check.** `problems` compares them: every repository, mission, area and practice of `profile.toml`
   has a sentence in each language, and no language has one more; no repository is listed twice; every
   `{name}` of a sentence has an address in `[evidence]`, and a translation links the same proofs as
   English. `tools.hero.problems` adds the lines too long for their picture. One problem stops the build.
3. **Write.** `tools.build.outputs` returns every generated file with its content: four READMEs and
   sixteen pictures. `make build` writes them, and removes a picture that is no longer built.
   `make build-check` writes nothing and names the files that differ.

The generated files are committed because GitHub runs nothing to show a profile: it reads `README.md`.
The check makes the commit honest: a README edited by hand, or a change of `content/` without its build,
fails a hook, a test and a job of CI.

### The picture of the top

GitHub removes the styles of a README, so its only large type is a picture. `tools.hero` writes an SVG of
three blocks: the role, a title, a line of facts.

- **Four pictures per language.** A light and a dark theme, each in a wide layout (880 px) and a narrow
  one (360 px). At these widths a picture is shown at its own size, so its type keeps the sizes of
  `SHAPES`: a picture scaled down from a computer to a phone would have a title of 15 px.
- **Chosen by the browser.** The README names the four files in a `<picture>`: `<source>` elements with
  `prefers-color-scheme` and `max-width` conditions, then an `<img>` for the light, wide one. GitHub keeps
  these attributes.
- **Its own background.** A client that ignores the theme of the reader shows the light picture on a dark
  page; the text stays readable on the surface the picture draws.
- **The fonts of the system.** GitHub serves the SVG of a repository with a policy that blocks web fonts
  and scripts: the picture loads nothing, and names the same fonts as the page around it.
- **A line fits before it is drawn.** No browser measures the text during a build: `width_of` estimates
  the width of a line from its characters, on the wide side, and the build refuses a line that would
  leave its picture.

### The preview

`tools.preview` renders each README with markdown-it-py into one page that needs no other file. For the
`<picture>` it does what a browser does: for each theme and layout, the first `<source>` whose condition
holds, else the `<img>`; a mistake in the order of the sources shows in the preview. Its styles
approximate github.com: enough to judge the page, not a copy of it.

## 🌍 Languages

`tools.languages.LANGUAGES` is the registry: English, French, Russian, Ukrainian. Adding one is a line
there, a file of sentences in `content/`, and a build.

- English is the default: its README is `README.md`, the one GitHub shows on the profile, and its
  sentences are the reference a translation is compared with.
- A language has a code for the names of its files and a tag for HTML. They differ for Ukrainian: the
  files are named `ua`, the tag is `uk`.
- Every README links the three others in a line under the picture.

## 🚦 Quality gates

| Gate | What it stops |
| --- | --- |
| `tools.content.problems` | a missing or an extra sentence, a repository listed twice, a proof without address |
| `tools.hero.problems` | a line too long for its picture |
| `make build-check` | a generated file that is not the one `content/` builds |
| Ruff, ty | style, likely bugs, types; the rules are in `pyproject.toml` |
| pytest | the tools; the links between the documents; the workflows, the ruleset and the hooks, read as files |
| markdownlint, check-jsonschema, actionlint, zizmor | the Markdown, the workflows and their security |
| commit-msg | a commit message that does not follow the convention |

The tests read what no run checks: that every action is pinned to a commit, that the check the ruleset
requires is a job of the workflow, that the tests start before a commit that changes a file they read.

## 🚀 CI/CD

| Workflow | Runs | Jobs |
| --- | --- | --- |
| [`ci.yml`](../.github/workflows/ci.yml) | on every pull request and on `main` | **Lint** (the hooks, the commit messages), **Test** (pytest with coverage), **Preview of the READMEs** (the build check, and the preview as an artifact), **CI** (one result for the run) |
| [`links.yml`](../.github/workflows/links.yml) | on a pull request that changes Markdown, and every Monday | lychee on every link |

There is no delivery step: merging into `main` is the publication. The ruleset of `main` requires the
**CI** job, signed commits and a pull request; see
[Branch rules](../CONTRIBUTING.md#-branch-rules).

## 🧭 Design decisions

- **Data in TOML, not in code.** The former generator held the sentences of four languages in one Python
  dictionary. TOML is read by the standard library, a table per section keeps a translation next to its
  key, and a change of the page no longer touches code.
- **Facts apart from sentences.** `profile.toml` decides what is shown and in which order; a language
  cannot add or drop a project. The check is then a comparison of keys.
- **Text instead of badges.** A wall of badges takes the place of the content and depends on a service.
  Technologies are written next to the project or the mission that used them, and once more in a table by
  area.
- **Every claim links its proof.** A practice of *How I work* names the file that shows it: the ruleset,
  the hooks, the workflow.
- **Every public repository, in two tiers.** The ones brought to the standard have a sentence and their
  technologies; the others have a line. A private repository is never listed.
- **Standard library for the build.** `python -m tools.build --check` runs with Python alone; only the
  preview needs a package.
- **A picture per width instead of one that scales.** Type that shrinks with the window is unreadable on
  a phone; two layouts keep it at its size.
- **An estimate instead of a browser in the build.** Measuring text needs a browser and its fonts; an
  estimate on the wide side is enough to refuse a line, and keeps the build without dependency.
