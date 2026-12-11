# 🤝 Contributing

This repository is my GitHub profile: GitHub shows its `README.md` on
[github.com/DmytroPalahin](https://github.com/DmytroPalahin). A correction is welcome: a broken link, an
outdated fact, a better translation, a weakness in the tooling. This file is also the manual of the
repository: how the page is built, checked and protected.

| To | Read |
| --- | --- |
| change the page | [Ground rules](#-ground-rules), [Changing the page](#-changing-the-page) |
| work on the tooling | [Development setup](#-development-setup) |

## 🧭 Ground rules

- **The READMEs are generated.** `README.md`, `README.fr.md`, `README.ru.md`, `README.ua.md` and the
  pictures of `assets/hero/` are written by `make build` from the files of `content/`. A README changed by
  hand fails CI: change `content/`, then build.
- **Every language, one change.** English is the source. A change lands in `en.toml`, `fr.toml`, `ru.toml`
  and `ua.toml` in the same pull request: the build refuses a language that lacks a sentence.
- **Facts that can be shown.** A project, a figure or a practice of the page points to its proof: a public
  repository, a file, a document. A private repository is never listed.
- **Text, no badge.** The page has one picture, at its top, and no colour of its own.

## 📄 Changing the page

| File | What it holds |
| --- | --- |
| [`content/profile.toml`](content/profile.toml) | what does not depend on the language: the links, the repositories and their order, the technologies of each one, the stack, the addresses of the proofs |
| [`content/en.toml`](content/en.toml), `fr.toml`, `ru.toml`, `ua.toml` | the sentences of a language, one entry for each thing `profile.toml` lists |

```bash
make build                                       # the four READMEs and the sixteen pictures
make preview                                     # dist/preview/<language>.html, to read before the push
```

- Commit `content/` together with the files the build wrote.
- `make preview` writes one page per language, with a button for the theme; narrow the window to see the
  picture a phone gets. The pages approximate the styles of github.com: they tell whether the page is
  readable and balanced. GitHub alone shows the final result.
- The build writes nothing, and says why, when a language lacks a sentence or has one that `profile.toml`
  does not list, when a repository is listed twice, when a technology is in two areas of the stack, when
  a sentence names a proof that `[evidence]` does not have, or when a line is too long for its picture.
- A repository moves from **More repositories** to a group of **Projects** once it has its checks and
  its documentation: move its name in `profile.toml`, with its technologies, and its sentence from
  `[more]` to `[projects]` in each language.
- A sentence of **How I work** names its proof with `{name}`; `[evidence]` of `profile.toml` gives the
  address of each name. A translation links the same proofs as the English sentence.
- The picture of the top takes its lines from `[hero]`: the title is broken once for the wide picture
  (`headline`) and once for the narrow one (`headline_mobile`). Sizes and colours are in
  [`tools/hero.py`](tools/hero.py).
- The files of Ukrainian are named `ua`, the code a reader looks for; the language is `uk` in ISO 639-1,
  and that code is used where HTML needs it only.

### Social preview

The image a link to the repository shows when it is shared. It is written from `content/` like the
pictures of the READMEs, in their colours, and drawn by Chrome:

```bash
make social                                      # dark and light
make social THEME=dark                           # one theme
```

- Output: `social-preview/social-preview-dark.png` and `social-preview-light.png`, 2560 × 1280 px (twice the
  1280 × 640 px GitHub recommends), under the 1 MB GitHub accepts. `make social` checks both figures, and a
  test checks them on the committed images.
- The page asks for the fonts of the system. On a Mac they are San Francisco: the committed images are
  drawn on one. Build both themes on the same machine.
- The image is uploaded by hand, GitHub has no API for it: **Settings > General > Social preview > Edit >
  Upload an image**. The dark theme is the one in use.

## 🧰 Development setup

Requirements: [uv](https://docs.astral.sh/uv/), Git and GNU Make; Google Chrome or Chromium for the social
preview only.

```bash
make setup                                       # Python environment and Git hooks
make check                                       # the Lint and Test jobs of CI: the three lines below
make lint                                        # every hook on every file, except the tests
make commits                                     # the messages of the commits the branch adds to main
make test                                        # the tests; make coverage adds what they do not reach
make build                                       # the READMEs and their pictures, from content/
make preview                                     # dist/preview/<language>.html
make social                                      # social-preview/social-preview-{dark,light}.png
make help                                        # every target
```

The architecture of the tooling is described in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Python tooling

- [uv](https://docs.astral.sh/uv/) installs the interpreter of `.python-version` and the packages of
  `uv.lock`. The repository is not a package (`package = false` in `pyproject.toml`): `uv sync` installs
  the dependencies only, and the tools run as `python -m tools.<name>`.
- `python -m tools.build` needs the standard library alone. The preview renders Markdown with
  markdown-it-py; every other package is a tool of the `dev` group.
- Ruff formats and lints, ty checks the types, pytest runs the tests: their settings are in
  [`pyproject.toml`](pyproject.toml), and the editor uses the same locked versions.

### Pre-commit hooks

`make setup` installs them. They run on the files of a commit, and on its message; `make lint` and CI run
them on every file.

| Hook | What it checks |
| --- | --- |
| pre-commit-hooks | YAML, TOML and JSON that parse; no merge marker, no private key, no file over 1 MB; LF endings, one newline at the end of a file, no trailing space |
| markdownlint-cli2 | the Markdown rules of [`.markdownlint-cli2.yaml`](.markdownlint-cli2.yaml) |
| check-jsonschema | the workflows and `dependabot.yml` against the schemas of GitHub |
| actionlint | the syntax and the expressions of the workflows, and the shell of their `run` steps, with shellcheck |
| ruff check, ruff format | the Python code: errors, style, formatting |
| ty | the types |
| pytest | the tests, when a file they read changes |
| zizmor | the security of the workflows and of `dependabot.yml` |
| build | the READMEs and their pictures are the ones `content/` builds |
| commit-msg | the message of the commit |

Ruff, ty, pytest and zizmor run with the versions of `uv.lock`; the hooks of other repositories are
pinned by `rev` in [`.pre-commit-config.yaml`](.pre-commit-config.yaml).
