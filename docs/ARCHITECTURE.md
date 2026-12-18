# 🧱 Architecture

How the profile is built, and why it is built this way. [CONTRIBUTING.md](../CONTRIBUTING.md) is the
manual: the commands, the rules of the repository, the settings of GitHub.

## 🎯 Goals and non-goals

### Goals

- **One page, four languages, one set of facts.** A project, a date or a technology is written once; a
  language adds its sentences. No language can fall behind unnoticed.
- **A page that reads well everywhere.** GitHub in a light or a dark theme, a computer or a phone, the
  website or the mobile applications.
- **A look of its own.** A card darker or grayer than its page, large type in one ink, almost no
  frame. The manner recalls a product page, without its colours or its phrases: the grays are
  the ones of GitHub. My LinkedIn banner and my CV have another look, and keep it.
- **Little to break.** Every shape of the page is a picture of the repository: no statistics card, no
  badge, no image hosted elsewhere, no font to load. The page asks nothing of another site.
- **The same standard as a product repository.** Typed and tested tooling, pinned dependencies, a
  protected `main`, checks before a commit and before a merge.

### Non-goals

- **No deployment.** GitHub shows the files of `main`: no workflow builds or deploys the page. A
  release names a state of it, with its notes, and puts nothing on it.
- **No live data about me.** Contribution graphs, counters and "last activity" widgets are left out on
  purpose: they date, they fail with the service that draws them, and they say little about the work.

## 📁 Repository layout

```text
content/
  profile.toml          the facts: roles, links, buttons, repositories, stack, addresses of the proofs
  en.toml fr.toml ru.toml ua.toml    the sentences of each language
tools/
  languages.py          the languages: code, name, README, file of sentences
  content.py            reads content/ into typed records, and lists what the files disagree on
  typeset.py            the width of a text and the breaking of a line, from advances.json
  draw.py               the two palettes and the shapes of a picture: a card, a line, a dot
  hero.py glance.py stack.py buttons.py    the pictures of a README, as SVG
  readme.py             the Markdown of a README
  build.py              writes the READMEs and the pictures; --check compares instead
  preview.py            the READMEs as local pages, to read before a push
  social.py chrome.py   the social preview: the picture of the top, drawn by Chrome into an image
  commit_msg.py         the check of a commit message
  changelog.py          the sections of CHANGELOG.md, and the notes of a release
  slug.py               the anchors GitHub gives to headings, for the test of the links
tests/                  one file per tool, and the files that no tool owns: workflows, rulesets, links
README.md README.fr.md README.ru.md README.ua.md    generated
assets/hero/ assets/glance/ assets/stack/           generated: <language>-<theme>[-narrow].svg
assets/buttons/         generated: <link>-<theme>[-narrow].svg
social-preview/         generated: the picture and the image of the social preview, by theme
docs/ARCHITECTURE.md    this file
CHANGELOG.md            what changed, by version
.github/                workflows, Dependabot, rulesets, issue forms, template of a pull request
```

## 🔄 Content pipeline

```text
content/profile.toml ─┐
content/<lang>.toml  ─┴─> tools.content ──> problems? ── yes ──> the build stops and lists them
                                │ no
                                ├──> tools.hero, glance, stack ──> assets/<kind>/<lang>-<theme>[-narrow].svg
                                ├──> tools.buttons ──> assets/buttons/<link>-<theme>[-narrow].svg
                                ├──> tools.social  ──> social-preview/social-preview-<theme>.svg
                                └──> tools.readme  ──> README[.<lang>].md
```

1. **Read.** `tools.content` reads `profile.toml` into frozen records (`Profile`, `Button`, `Group`,
   `Project`, `Mission`, `Area`) and each language into tables of sentences.
2. **Check.** `problems` compares them: every repository, mission and area of
   `profile.toml` has its entry in each language, and no language has one more; no repository, technology
   or button is listed twice; every `{name}` of a sentence has an address in `[evidence]`, and a
   translation links the same proofs as English. The modules of the pictures add the lines and the
   words too wide for their picture. One problem stops the build.
3. **Write.** `tools.build.outputs` returns every generated file with its content: four READMEs,
   sixty pictures and the two pictures of the social preview. `make build` writes them, and removes a
   picture that is no longer built. `make build-check` writes nothing and names the files that differ.

The generated files are committed because GitHub runs nothing to show a profile: it reads `README.md`.
The check makes the commit honest: a README edited by hand, or a change of `content/` without its build,
fails a hook, a test and a job of CI.

### The pictures

GitHub removes the styles of a README: a rounded card, large type, a line in two colours or a button
can only be a picture. The page has four kinds of them, in one look.

| Picture | Module | What it shows |
| --- | --- | --- |
| the top | `tools.hero` | a status, the name, the roles as a headline, a line of facts, a line of skills |
| at a glance | `tools.glance` | what I build in one sentence of large type, then four facts: a gray name above its words in ink |
| the stack | `tools.stack` | one card: an area per row, its name in bold, its technologies as text in the same ink |
| a button | `tools.buttons` | the CV as a box full of ink; LinkedIn and the email as small cards with a hairline |

- **One look, written once.** `tools.draw` holds the two palettes and the shapes every picture is made
  of: a card, a line of text in one colour or in several, the dot of a status.
- **The grays of the page around.** A card is the inset of a page of GitHub in its theme, its text has
  the grays of the text of that page, and the dot of the status its green: a picture belongs to the
  page it is shown on, in place of bringing the colours of another site.
- **A headline, not a frame.** The top has no capsule and no border: the name is small, the roles are
  the largest type of the page, one to a row, the three in the ink of the name: a role lit less than
  another would read as a lesser one. A thin light at the foot of the card is all the decoration.
- **Four pictures per language.** A light and a dark theme, each in a wide layout (880 px) and a narrow
  one (360 px). At these widths a picture is shown at its own size, so its type keeps the sizes of
  `SHAPES`: a picture scaled down from a computer to a phone would have a name of 15 px. A button says the
  same word in every language, so it has four pictures in all; the one of a phone is smaller, and the
  `<img>` gives no size, so that the three buttons stay on one row in the 238 px a phone 320 px wide
  leaves them.
- **Chosen by the browser.** The README names the files in a `<picture>`: `<source>` elements with
  `prefers-color-scheme` and `max-width` conditions, then an `<img>` for the light, wide one. GitHub keeps
  these attributes.
- **Its own background.** A client that ignores the theme of the reader shows the light picture on a dark
  page; the text stays readable on the card the picture draws. So does a reader whose system and whose
  GitHub do not share a theme: the page follows one, the pictures the other. A button is no exception:
  it is a small card, never a word alone on the page.
- **Three buttons alike.** The CV, LinkedIn and the email are the same small card with a hairline,
  their word in ink. The CV was a box full of ink, the only one: beside two cards it read as a thing
  apart, not as the first of three, and was the brightest shape of the page after the headline. The
  order of the buttons says which comes first. A button has rounded corners, not the half circles of
  a capsule.
- **The CV is shown, not downloaded.** Its button opens the page of the project of the CV, which
  shows the CV and offers its PDF in each of its languages. The address of a PDF would start a
  download without a word, and hand the English file to the reader of a page that has no CV of its
  own.
- **The fonts of the system.** GitHub serves the SVG of a repository with a policy that blocks web fonts
  and scripts: a picture loads nothing, and names the same fonts as the page around it.
- **A text is measured without a browser.** A line is broken where the next word no longer fits, and
  placed by its middle: the build needs the width of a text. `tools/advances.json` holds the
  width of each character, measured once in the system font of a Mac, and `tools.typeset.width_of` adds
  them up. A reader has other fonts, so each line carries the width computed for it (`textLength`): the
  browser spreads the letters over it, and the layout is the same on every system. The badges of
  shields.io are drawn this way.
- **One `<text>` per colour.** A line of two colours, the status and the place in gray after it, is a
  group of `<text>` elements, each written from its left end at its own width. Safari gives the
  `textLength` of a line to each `<tspan>` inside it, and a line placed by its middle then leaves its
  place: the roles once did. A picture is therefore looked at in WebKit too (`qlmanage -t` draws an SVG
  with it on a Mac).
- **A line fits before it is drawn.** Each module has its `problems`: the build refuses a line or a
  word that would leave its picture, and names the entry of `content/` to shorten.
- **Every word is said twice.** The `<title>` of a picture and the `alt` of its `<img>` carry all the
  words it draws: a screen reader, and a search, read the page as a reader sees it.

### The social preview

The wide picture of the top is twice as wide as it is high, the shape GitHub asks of a social preview.
`tools.social` draws it once more without its rounded corners, at 1280 × 640 px, and Chrome turns that
picture into the image to upload. The build refuses a top of another shape: a line of facts too long
for one row would make the picture higher, and the image would no longer be the page.

### The tables

A table is one of the few HTML elements GitHub keeps. The projects are one: the name of a project, then
what it is, with its stack as `<code>` labels under the sentence. Two columns leave the sentence its room
on a phone.

### The preview

`tools.preview` renders each README with markdown-it-py into one page that needs no other file. For the
`<picture>` it does what a browser does: for each theme and layout, the first `<source>` whose condition
holds, else the `<img>`; a mistake in the order of the sources shows in the preview. The pictures are
inside the page, which loads nothing. Its styles approximate github.com: enough to judge the page, not a
copy of it.

## 🌍 Languages

`tools.languages.LANGUAGES` is the registry: English, French, Russian, Ukrainian. Adding one is a line
there, a file of sentences in `content/`, and a build.

- English is the default: its README is `README.md`, the one GitHub shows on the profile, and its
  sentences are the reference a translation is compared with.
- A language has a code for the names of its files and a tag for HTML. They differ for Ukrainian: the
  files are named `ua`, the tag is `uk`.
- Every README links the three others in its first line, above the picture.

## 🚦 Quality gates

| Gate | What it stops |
| --- | --- |
| `tools.content.problems` | a missing or an extra sentence; a repository, a technology or a button listed twice; a proof without address |
| `problems` of `tools.hero`, `tools.glance`, `tools.stack` | a line or a word too wide for its picture; a fact at a glance without its words |
| `tools.social.shape_problems` | a top that is no longer twice as wide as it is high |
| `make build-check` | a generated file that is not the one `content/` builds |
| `tools.changelog.problems`, called by a test | a heading of `CHANGELOG.md` that a release could not read, a version out of its order, a group with another name |
| Ruff, ty | style, likely bugs, types; the rules are in `pyproject.toml` |
| pytest | the tools; the links between the documents; the workflows, the rulesets and the hooks, read as files |
| markdownlint, check-jsonschema, actionlint, zizmor | the Markdown, the workflows and their security |
| commit-msg | a commit message that does not follow the convention |

The tests read what no run checks: that every action is pinned to a commit, that the check the ruleset
of `main` requires is a job of the workflow, that a tag `v*` cannot be moved, that the tests start
before a commit that changes a file they read.

## 🚀 CI/CD

| Workflow | Runs | Jobs |
| --- | --- | --- |
| [`ci.yml`](../.github/workflows/ci.yml) | on every pull request and on `main`; called by `release.yml` | **Lint** (the hooks, the commit messages), **Test** (pytest with coverage), **Preview of the READMEs** (the build check, and the preview as an artifact), **CI** (one result for the run) |
| [`release.yml`](../.github/workflows/release.yml) | on a version tag `vX.Y.Z` | **Checks** (the jobs of `ci.yml`, on the tagged commit), then **Publish the release** (the notes of the version and two images, published with `gh`) |
| [`links.yml`](../.github/workflows/links.yml) | on a pull request that changes Markdown, and every Monday | lychee on every link |

Merging into `main` is the publication of the page: no step delivers it. A tag `vX.Y.Z` on `main` then
names that state: `release.yml` runs the checks on the tagged commit and, once they all passed, publishes a
release with the section of `CHANGELOG.md` as its notes; see
[Changelog and releases](../CONTRIBUTING.md#-changelog-and-releases). The ruleset of `main` requires the
**CI** job, signed commits and a pull request, and a second ruleset keeps a tag `v*` on its commit; see
[Branch and tag rules](../CONTRIBUTING.md#-branch-and-tag-rules).

## 🧭 Design decisions

- **Data in TOML, not in code.** The former generator held the sentences of four languages in one Python
  dictionary. TOML is read by the standard library, a table per section keeps a translation next to its
  key, and a change of the page no longer touches code.
- **Facts apart from sentences.** `profile.toml` decides what is shown and in which order; a language
  cannot add or drop a project. The check is then a comparison of keys.
- **Pictures drawn here, no badge.** A row of badges from a service takes the place of the content, has
  the colours of each brand and fails with the service. The technologies are words the build writes, in
  the colours of the page. The page first had one badge per project, the state of its checks: it was the
  only thing in another look, and the page of the project says it one click away.
- **A name, not a logo.** The stack writes the name of a technology. A logo would be a file to download
  and a trademark to follow, and forty of them would have forty colours.
- **Specifications, not capsules.** The stack first had a capsule per technology. A hundred and twenty
  boxes are read as a texture, not as words. A product page gives its specifications as text: the name
  of an area in bold, what it holds beside it, a hairline between two areas. The capsules and the
  lights of a corner left `tools.draw` with their last picture.
- **A stack in ink.** The technologies were first gray, a size under the names: what the block is
  read for was its faintest text. They have the ink of the names and 16 px; the weight alone tells a
  name from what it holds.
- **Who I am, then what I did.** The block at a glance is about me: where I am, the degree, the
  languages, what I build. The apprenticeship is told once, under *Experience*, with the missions of my
  CV.
- **A sentence and four facts.** The block first had four tiles with a figure each, then a table of
  three rows, then one paragraph with its words that matter in ink and the others in gray. A figure
  made large has to deserve it, and *4 languages* or *10 projects* did not; the table repeated the top;
  the paragraph was read as a texture, and gave no fact a place. The block now says what I build in
  one sentence, and gives each fact a reader looks for a column of its own: the place, the way of
  working, the degree, the languages.
- **A row as wide as its words.** A language gives the words of a fact line by line, and a column is
  as wide as its widest line: the room left is shared between the columns, so the row begins where
  the sentence does and ends where the hairline does, in English as in Russian, whose words are
  longer. On a phone the facts are one under the other, each on as few lines as its words need.
- **A claim links its proof.** The publication links its repository, the last line of the page the
  document that says how it is built. A stack lists what my CV, the missions of the apprenticeship, the
  courses of the school and the public repositories name. A proof that stops being public leaves the
  page, with the sentence that linked it.
- **Every public repository, in two tiers.** The ones brought to the standard have a sentence and their
  technologies; the others have a line. A private repository is never listed.
- **Standard library for the build.** `python -m tools.build --check` runs with Python alone; only the
  preview needs a package.
- **A picture per width instead of one that scales.** Type that shrinks with the window is unreadable on
  a phone; two layouts keep it at its size.
- **A table of widths instead of a browser in the build.** Measuring a text needs a browser and its
  fonts. A table measured once, and `textLength` on each line, give the same layout on every system and
  keep the build without dependency.
- **One picture for the page and for a shared link.** The social preview is the top of the README, not a
  second design to keep in step.
- **Versions for a page that is never shipped.** The page is the files of `main`, and a release changes
  nothing on it. A version is still worth its tag: it dates a state of the page, its release keeps the
  picture of the top as it was, and its notes say in one place what a row of pull requests changed.
  The path is the one of my other repositories: a section of `CHANGELOG.md`, a tag, a job that
  publishes. That job reads the notes with the standard library and publishes with `gh`: the only
  token that can write runs no code from elsewhere.
