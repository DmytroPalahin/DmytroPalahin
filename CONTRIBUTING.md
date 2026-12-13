# 🤝 Contributing

This repository is my GitHub profile: GitHub shows its `README.md` on
[github.com/DmytroPalahin](https://github.com/DmytroPalahin). A correction is welcome: a broken link, an
outdated fact, a better translation, a weakness in the tooling. This file is also the manual of the
repository: how the page is built, checked and protected.

| To | Read |
| --- | --- |
| run the repository for the first time | [First run, step by step](#first-run-step-by-step) |
| change the page | [Ground rules](#-ground-rules), [Changing the page](#-changing-the-page), [Issues and pull requests](#-issues-and-pull-requests) |
| work on the tooling | [Development setup](#-development-setup), [Automation](#-automation), [Dependencies](#-dependencies) |
| write a commit | [Commit messages](#-commit-messages) |
| make a release | [Changelog and releases](#-changelog-and-releases) |
| understand a refusal of GitHub | [Branch and tag rules](#-branch-and-tag-rules), [Security settings](#-security-settings) |
| get out of an error | [Troubleshooting](#-troubleshooting) |

## 🧭 Ground rules

- **The READMEs are generated.** `README.md`, `README.fr.md`, `README.ru.md`, `README.ua.md` and the
  pictures of `assets/` are written by `make build` from the files of `content/`. A README changed by
  hand fails CI: change `content/`, then build.
- **Every language, one change.** English is the source. A change lands in `en.toml`, `fr.toml`, `ru.toml`
  and `ua.toml` in the same pull request: the build refuses a language that lacks a sentence.
- **Facts that can be shown.** A project, a figure or a mission of the page points to its proof: a public
  repository, a file, a document. A private repository is never listed.
- **One look.** Every shape of the page is a picture the build draws, in the colours of
  [`tools/draw.py`](tools/draw.py). Nothing comes from a service: no badge, no logo, no statistics card.

## 📄 Changing the page

| File | What it holds |
| --- | --- |
| [`content/profile.toml`](content/profile.toml) | what does not depend on the language: the roles and the skills of the top, the links and the buttons, the repositories and their order, the technologies of each one, the missions, the stack, the addresses of the proofs |
| [`content/en.toml`](content/en.toml), `fr.toml`, `ru.toml`, `ua.toml` | the sentences of a language, one entry for each thing `profile.toml` lists |

```bash
make build                                       # the four READMEs and their pictures
make preview                                     # dist/preview/<language>.html, to read before the push
```

- Commit `content/` together with the files the build wrote.
- `make preview` writes one page per language, with a button for the theme; narrow the window to see the
  picture a phone gets. The pages approximate the styles of github.com: they tell whether the page is
  readable and balanced. GitHub alone shows the final result.
- The build writes nothing, and says why, when a language lacks a sentence or has one that `profile.toml`
  does not list, when a repository is listed twice, when a technology is in two areas of the stack, when
  a sentence names a proof that `[evidence]` does not have, or when a line or a word is too wide for
  its picture.
- A repository moves from **More repositories** to a group of **Projects** once it has its checks and
  its documentation: move its name in `profile.toml`, with its technologies, and its sentence from
  `[more]` to `[projects]` in each language.
- A sentence of `[text]` or `[experience]` names its proof with `{name}`; `[evidence]` of `profile.toml`
  gives the address of each name. A translation links the same proofs as the English sentence.
- **At a glance** says what I build in one sentence, `statement` of `[glance]`, without a period, then
  the facts `glance` of `profile.toml` lists, and does not repeat the experience. A fact is a table
  `[glance.<fact>]` of a language: its `label`, a word or two, and its `lines`, the words as the row
  of a computer shows them, two lines at most. The build fails when the facts are too wide for one row.
- The pictures take their words from four places. Sizes are in the module of each picture, colours in
  [`tools/draw.py`](tools/draw.py).

  | Picture | Its words |
  | --- | --- |
  | the top | `name`, `roles` and `skills` of `profile.toml`; `[hero]` of a language: the status, the place, the line of facts |
  | at a glance | `glance` of `profile.toml`: the facts and their order; `[glance]` of a language: `statement`, then the name and the words of each fact |
  | the stack | `[[stack]]` of `profile.toml`: the technologies of each area; `[stack]` of a language: the name of an area |
  | a button | `[[buttons]]` of `profile.toml`: a word and a key of `[links]`; the CV is the page of its project, in the language |

- A new technology goes into one area of `[[stack]]`: the build writes it after the others and breaks
  the lines again. The table of widths ([`tools/advances.json`](tools/advances.json)) covers Latin and Cyrillic
  letters; a character it does not have counts as a wide one, and a test names it.
- The files of Ukrainian are named `ua`, the code a reader looks for; the language is `uk` in ISO 639-1,
  and that code is used where HTML needs it only.

### Social preview

The image a link to the repository shows when it is shared. It is the picture of the top of the English
README, without its rounded corners: `make build` writes it as an SVG, and Chrome draws that picture
into the image.

```bash
make social                                      # dark and light
make social THEME=dark                           # one theme
```

- Output: `social-preview/social-preview-dark.png` and `social-preview-light.png`, 2560 × 1280 px (twice the
  1280 × 640 px GitHub recommends), under the 1 MB GitHub accepts. `make social` checks both figures, and a
  test checks them on the committed images.
- Run it after a change of the top: the build keeps the two SVG up to date, the images are drawn by
  Chrome and no check can tell that one is older than its picture.
- The wide picture of the top must stay twice as wide as it is high. The build says so when a change
  makes it higher: shorten the line of facts until it fits one row again.
- A picture asks for the fonts of the system. On a Mac they are San Francisco: the committed images are
  drawn on one. Build both themes on the same machine.
- The image is uploaded by hand, GitHub has no API for it: **Settings > General > Social preview > Edit >
  Upload an image**. The dark theme is the one in use.

## 🧰 Development setup

Requirements: [uv](https://docs.astral.sh/uv/), Git and GNU Make; Google Chrome or Chromium for the social
preview only.

### First run, step by step

For a first contact with the repository: every command, in the order to run it, with what a successful
run prints. All of them run from the root of the repository.

#### Once

| Step | Command | What it does | What to expect |
| :---: | --- | --- | --- |
| 1 | `brew install uv` | installs uv, the only tool to install by hand: it brings Python and every package. Git and GNU Make are on a Mac already; for another system, see [the page of uv](https://docs.astral.sh/uv/getting-started/installation/) | `uv --version` then prints a version |
| 2 | `make help` | lists every command | the list; nothing is installed or built |
| 3 | `make setup` | creates `.venv`, with the Python of `.python-version` and the packages of `uv.lock`, then installs the Git hooks: before each commit, Git checks the files of the commit and its message (see [Pre-commit hooks](#pre-commit-hooks)) | `Resolved … packages` and the packages it installs, then `pre-commit installed at .git/hooks/pre-commit`, and the same line for `commit-msg`. The first time, each hook builds its environment: a few minutes |
| 4 | `make check` | proves that the clone works, before any change: every hook on every file, the commit messages of the branch, the tests | one `Passed` line per hook, `✓ 0 commit message(s) of origin/main..HEAD follow the convention`, then `… passed` |

#### After every change of the page (`content/`)

| Step | Command | What it does | What to expect |
| :---: | --- | --- | --- |
| 5 | `make build` | writes the four READMEs and their pictures from `content/` | `wrote README.md`, then one line per file. When `content/` has a fault, one line says which, such as `error: fr.toml: [text] has no entry 'intro'`, and nothing is written |
| 6 | `make preview` | writes the page of each language, to read in a browser before the push: `open dist/preview/en.html` | `wrote dist/preview/en.html`, and the same line for `fr`, `ru` and `ua` |
| 7 | `make social` | only after a change of the top: Chrome draws the two images of the [social preview](#social-preview) | `✓ social-preview/social-preview-dark.png (… kB)`, and the same line for `light` |
| 8 | `make check` | the gate before the push, as in step 4: one of the hooks compares the READMEs and the pictures with what `content/` builds | as in step 4, with the number of commits of the branch |
| 9 | a branch, `git commit`, `git push`, a pull request ([the seven commands](#-issues-and-pull-requests)) | publishes the change: the hooks of step 3 check the files of the commit and its message, CI repeats step 8 on the pull request | one `Passed` or `Skipped` line per hook, then a green **CI** check on the pull request: merge it |

Steps 5, 6 and 8 in one line: `make build && make preview && make check`.

#### After a change of the tooling (`tools/`, `tests/`, a workflow)

| Step | Command | What it does | What to expect |
| :---: | --- | --- | --- |
| 10 | `make test` | runs the tests | `… passed`. A failure names its test, the file and the line |
| 11 | `make coverage` | the tests again, with the lines of `tools/` that no test runs | `TOTAL … 100.00%`. A line without a test is listed under `Missing`: write its test |
| 12 | `make lint` | every hook on every file: Ruff corrects and formats the Python code, ty checks the types, the workflows and the Markdown are read | one `Passed` line per hook. A hook that corrected a file says `Failed` and shows the change: run the command again, it passes |
| 13 | `make check` | once more before the push: steps 12 and 10, and the commit messages of the branch | as in step 4 |

#### When needed

| Command | What it does | What to expect |
| --- | --- | --- |
| `make build-check` | compares the READMEs and the pictures with what `content/` builds, and writes nothing: the check of CI | `ok: … generated files are up to date`, or one `out of date: …` line per file, then `run: python -m tools.build` |
| `make commits` | checks the messages of the commits the branch adds to `main` (see [Commit messages](#-commit-messages)) | `✓ 3 commit message(s) of origin/main..HEAD follow the convention`, or the message that does not, with the form expected |
| `make links` | requests every link of the Markdown files: needs lychee (`brew install lychee`) and the network | a count of the links by result: what counts is that `Errors` is 0 |
| `make notes VERSION=v1.0.0` | prints the notes of a release, from `CHANGELOG.md` | the section of the version, each paragraph on one line |
| `make update` | updates the hooks and the packages, as Dependabot does | the new versions, written in `.pre-commit-config.yaml` and `uv.lock` |
| `make clean` | deletes the previews and the caches: nothing Git tracks is removed | `rm -rf dist .pytest_cache .ruff_cache` |

- The hooks read the files Git tracks: `git add` a new file before `make lint` or `make check`, or it
  is checked for the first time by CI.
- A change of the words of the page needs no change of a test: the tests read `content/`, or use words
  of their own.
- `make github-settings`, `make rulesets` and `make rulesets-check` talk to GitHub and are for the owner
  of the repository: see [Branch and tag rules](#-branch-and-tag-rules) and
  [Security settings](#-security-settings).
- A command that fails says why in its last lines: [Troubleshooting](#-troubleshooting) gives the fix for
  the messages met most often.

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
| actionlint | the syntax and the expressions of the workflows, and the shell of their `run` steps, with shellcheck; [`actionlint.yaml`](.github/actionlint.yaml) holds its one exception, the way `release.yml` calls `ci.yml` |
| ruff check, ruff format | the Python code: errors, style, formatting |
| ty | the types |
| pytest | the tests, when a file they read changes |
| zizmor | the security of the workflows and of `dependabot.yml` |
| build | the READMEs and their pictures are the ones `content/` builds |
| commit-msg | the [message of the commit](#-commit-messages) |

Ruff, ty, pytest and zizmor run with the versions of `uv.lock`; the hooks of other repositories are
pinned by `rev` in [`.pre-commit-config.yaml`](.pre-commit-config.yaml).

## 🔀 Issues and pull requests

Every change starts with an [issue](https://github.com/DmytroPalahin/DmytroPalahin/issues) and reaches
`main` through a pull request, whoever makes it:

```bash
gh issue create                                  # 1. the issue: what is wrong, what is proposed
git switch -c fix/a-link                         # 2. a branch from an up-to-date main: <type>/<what>
git commit -m "🐛 fix(content): repair a link"   # 3. small commits, one topic each
git push -u origin fix/a-link                    # 4. the branch on GitHub
gh pr create                                     # 5. the pull request, from its template: CI starts
gh pr merge --merge --delete-branch              # 6. once CI is green: merge, delete the branch
git switch main && git pull                      # 7. main, with the merge
```

- **New issue** on GitHub (`gh issue create --web`) offers a form for each kind of change: the content of
  the profile, the tooling and the repository.
- Without write access, fork the repository first (`gh repo fork --clone`) and stop at step 5: the
  maintainer merges.
- The pull request names the issue it closes (`Closes #123`).
- Run `make check` before the push, then fill in the template of the pull request.
- The pull request adds a line to [CHANGELOG.md](CHANGELOG.md), under `## [Unreleased]`:
  [Changelog and releases](#-changelog-and-releases) says how.
- CI builds the preview of the READMEs for every pull request: download it from the artifacts of the run
  to read the page before the merge.

## 🤖 Automation

The checks of the repository run in two places, each one a safety net for the one before: the hooks
before a commit, then CI on a pull request.

| When | What runs | Configured in |
| --- | --- | --- |
| Before each commit, on the files of the commit | the [pre-commit hooks](#pre-commit-hooks), once `make setup` has installed them | [`.pre-commit-config.yaml`](.pre-commit-config.yaml) |
| On every pull request, and on each push to `main` | **Lint**: the hooks on every file, and the messages of the commits of the pull request; **Test**: the tests, with the coverage of `tools/` in the summary of the run; **Preview of the READMEs**: the generated files are up to date, and the preview is kept 14 days with the run; **CI**: one result for the whole run, [required to merge](#-branch-and-tag-rules) | [`ci.yml`](.github/workflows/ci.yml) |
| On a version tag (`vX.Y.Z`) | the jobs of CI on the tagged commit and, once they all passed, **Publish the release**: the [release](#-changelog-and-releases) of the version, with its notes from `CHANGELOG.md` and the two images of the social preview | [`release.yml`](.github/workflows/release.yml) |
| On a pull request that changes a Markdown file, and every Monday | the links and the anchors of the Markdown files, with lychee; [`.lychee.toml`](.lychee.toml) lists the few addresses it leaves out | [`links.yml`](.github/workflows/links.yml) |
| On the 1st and the 15th of the month | Dependabot: pull requests for the GitHub Actions, the Python packages and the hooks | [`dependabot.yml`](.github/dependabot.yml) |

- The local commands repeat CI: `make lint` and `make commits` are the Lint job, `make test` the Test job
  (`make coverage` prints what CI adds to the summary), `make build-check` and `make preview` the last
  one, and `make links` the link check (it needs [lychee](https://lychee.cli.rs/)).
- A link between two files of the repository, or to one of their headings, is also read by a test,
  without the network: `make test` fails on a renamed file or section before lychee requests anything.
- Every action of the workflows is pinned to a commit hash, with its version in a comment
  (`uses: actions/checkout@<hash> # v7.0.1`): a tag can be moved to other code, a commit cannot. `make test`
  checks it, and GitHub refuses a run that calls an action by tag ([Security settings](#-security-settings)).
- Each workflow starts with `permissions: {}`, and each job asks for what it needs: to read the
  repository, and for one job of `release.yml` to write, since it creates a release.
- The workflows are checked like the code: actionlint and zizmor are two of the
  [hooks](#pre-commit-hooks), and `make test` reads `release.yml`, which only runs on a tag: a
  mistake in it shows before the tag.
- Nothing is deployed: GitHub shows the files of `main`. The READMEs and the pictures are committed, and
  CI only checks that they are the ones `content/` builds. A release puts nothing on the page: it
  names a state of it.
- A run that fails sends an email; the **Actions** tab shows the failing step and its output. CI and Links
  can also be started by hand from that tab.

## 🔒 Branch and tag rules

Two [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
of GitHub protect the repository. The files of [`.github/rulesets/`](.github/rulesets) are the
reference; GitHub holds a copy of each.

| Ruleset | Applies to | What it enforces |
| --- | --- | --- |
| [`main.json`](.github/rulesets/main.json) | `main` | a change arrives through a pull request whose **CI** check passed, on a branch up to date with `main`; its commits are [signed](#signed-commits); no force push, no deletion |
| [`release-tags.json`](.github/rulesets/release-tags.json) | the tags `v*` | a tag is never moved or deleted, by the owner either |

- `git push` to `main` is refused, for the owner too: a commit made on `main` by mistake moves to a branch
  with `git switch -c <branch>`.
- **CI** is the last job of [`ci.yml`](.github/workflows/ci.yml): it passes when every other job of the run
  passed, and it is the only required check. The other jobs can be renamed or split freely; `make test`
  checks that the ruleset and the workflow still name the same job, and that the workflow runs on every
  pull request.
- **CI** must be reported by GitHub Actions (`integration_id` 15368, in the file, is its application): a
  status of the same name sent by another tool does not count.
- No approving review is required: the repository has one maintainer, and GitHub does not let the author
  of a pull request approve it. The checks take the place of the review.
- The owner can merge a pull request before its checks pass (bypass "for pull requests only"): for an
  emergency, not as a habit.
- A merge commit keeps the commits of the branch, "Squash and merge" makes one of them. "Rebase and merge"
  is switched off: GitHub cannot sign the commits it rewrites.
- A tag `v*` names one commit for good. One that points to the wrong commit is not moved: a new tag
  takes the next number. Check `git log -1` before `git tag`.

To change a rule: edit the file, merge it, then send it to GitHub (`gh` and `jq` are needed).

```bash
make rulesets                                    # update each ruleset on GitHub, or create it
make rulesets-check                              # compare what GitHub holds with the files
```

GitHub writes every option of a rule in its copy, the ones a file leaves out too, with their default
value. The file therefore lists them all: a line of the comparison is then a real difference.

### Signed commits

`main` only takes signed commits, which GitHub shows as **Verified**. Anyone can write a name and an email
in a commit; a signature proves that the commit comes from the holder of a key.

```bash
gpg --list-secret-keys --keyid-format=long       # 1. the key: its id follows the "/" of the line "sec"
git config --global user.signingkey <key-id>     # 2. git signs with this key
git config --global commit.gpgsign true          # 3. every commit is signed, without -S
gpg --armor --export <key-id>                    # 4. the public key, to add on GitHub
git log --format='%h %G? %s' -5                  # 5. check: G is a valid signature, N is none
```

- Steps 1 to 4 are done once per machine; an SSH key can sign as well (`gpg.format ssh`). The public key
  goes in **Settings > SSH and GPG keys**.
- GitHub signs the commits it makes itself: the merge commit of a pull request, a "Squash and merge", the
  commits of Dependabot.
- A contributor without a key can still open a pull request: the maintainer signs its commits again on
  the branch, or merges with the bypass of the owner.

## 🔐 Security settings

Seven settings of GitHub complete the ruleset. They are kept on GitHub only, not in a file: this table is
their reference, and `make github-settings` applies them.

| Setting | What it does | Where, in **Settings** |
| --- | --- | --- |
| Secret scanning | GitHub reads the repository, its history included, and opens an alert for each token or key it recognises | **Advanced Security > Secret Protection** |
| Push protection | a `git push` that carries such a secret is refused; the message gives the commit, the file and the line | **Advanced Security > Secret Protection > Push protection** |
| Dependabot security updates | a pull request as soon as a dependency has a known vulnerability, without waiting for the scheduled run | **Advanced Security > Dependabot security updates** |
| Private vulnerability reporting | the form [`SECURITY.md`](SECURITY.md) sends a reporter to: the report stays private until the fix is merged | **Advanced Security > Private vulnerability reporting** |
| Require actions to be pinned to a full-length commit SHA | GitHub refuses a run whose workflow calls an action by tag or by branch | **Actions > General > Actions permissions** |
| Workflow permissions: Read repository contents and packages permissions | the token of a run can only read the repository, unless a job asks for more: `contents: write`, in the job that publishes a release only | **Actions > General > Workflow permissions** |
| Allow GitHub Actions to create and approve pull requests: off | no workflow can open a pull request or approve one | **Actions > General > Workflow permissions** |

- All seven are free for a public repository. The security updates need **Dependabot alerts**, on as well.
- `make github-settings` also writes the description, the link and the topics of the repository,
  switches the Wiki and Projects off, and keeps two ways to merge: a merge commit and a squash. The
  link is the page of the profile, the one the repository builds.
- The repository stores no secret: the workflows only use the token of their run, which expires when the
  job ends. A pull request from a fork gets a read-only token, whatever its workflow asks for.
- A refused push never reached GitHub: remove the secret from the file, `git commit --amend --all` when it
  is in the last commit, then push again. A secret named by an alert is already public: revoke it at its
  service first, then remove it.

To read them:

```bash
gh api repos/DmytroPalahin/DmytroPalahin --jq .security_and_analysis
gh api repos/DmytroPalahin/DmytroPalahin/private-vulnerability-reporting
gh api repos/DmytroPalahin/DmytroPalahin/actions/permissions
gh api repos/DmytroPalahin/DmytroPalahin/actions/permissions/workflow
```

## 📦 Dependencies

Every dependency is pinned, and [Dependabot](.github/dependabot.yml) proposes the updates:

| Kind | Pinned in | Updated by hand with |
| --- | --- | --- |
| Python packages: markdown-it-py, and the `dev` tools (Ruff, ty, pytest with pytest-cov, pre-commit, zizmor, shellcheck) | `pyproject.toml` (lowest versions) and `uv.lock` (exact versions and hashes) | `uv lock --upgrade` |
| GitHub Actions | the workflows: a commit hash, with the version in a comment | the hash and the comment of each `uses:` line |
| Hooks of other repositories: pre-commit-hooks, markdownlint-cli2, check-jsonschema, actionlint | the `rev` of `.pre-commit-config.yaml` | `uv run pre-commit autoupdate` |

- Dependabot runs on the 1st and the 15th of each month and opens at most one pull request per kind. A
  version is proposed once it is seven days old: a compromised release is usually withdrawn sooner.
  Security updates do not wait for these dates.
- Its commits read `👷 build(deps): …`. Merge a pull request of Dependabot once its checks are green.
- Add or remove a Python package with `uv add <package>` or `uv remove <package>` (`--dev` for a tool): uv
  writes `pyproject.toml` and `uv.lock`. Never edit `uv.lock` by hand.
- CI sets `UV_LOCKED=1`: uv installs exactly the versions of `uv.lock`, and fails when the file no longer
  matches `pyproject.toml` (`uv lock --check` says the same locally).
- `make update` runs the two commands of the table.

## 📝 Commit messages

A commit subject is one emoji for the type of the change, then the type with its scope in brackets, then a
short summary in English, in the imperative. The form is that of
[Conventional Commits](https://www.conventionalcommits.org); the `commit-msg` hook checks it.

```text
🐛 fix(content): correct the dates of the work-study contract
```

| Emoji | Type | Use it for | Example |
| :---: | --- | --- | --- |
| ✨ | `feat` | a new project, section or language on the page; a new command or check | `✨ feat(content): add the fx-rates-airflow project` |
| 🐛 | `fix` | a wrong fact, link or translation; a bug in a tool | `🐛 fix(fr): correct the name of the degree` |
| ⚡ | `perf` | faster or lighter, same result | `⚡ perf(preview): read each picture once` |
| ♻️ | `refactor` | restructured code, same output | `♻️ refactor(readme): split the sections into functions` |
| ✅ | `test` | tests only | `✅ test(hero): cover a title on four lines` |
| 📝 | `docs` | the documents of the project | `📝 docs(contributing): list the hooks` |
| 🎨 | `style` | formatting, no change of meaning | `🎨 style(tools): wrap the comments at 88 columns` |
| 👷 | `build`, `ci` | the `Makefile` and the dependencies; the workflows, the hooks and Dependabot | `👷 ci(workflows): upload the preview of the READMEs` |
| 🔧 | `chore` | configuration and housekeeping | `🔧 chore(editorconfig): take the template` |
| 🚀 | `chore(release)` | the commit of a release | `🚀 chore(release): v1.0.0` |
| ⏪ | `revert` | a revert | `⏪ revert(content): restore the former title` |

| Scope | What it covers |
| --- | --- |
| `content` | the facts of `content/profile.toml`, or the same change in the four languages |
| `en`, `fr`, `ru`, `ua` | the sentences of one language |
| `hero`, `glance`, `stack`, `buttons`, `draw`, `typeset` | a picture of the page: the top, the block at a glance, the stack, a button; the shapes and the colours they share; the measure of a text |
| `readme`, `preview`, `social` | the Markdown of the READMEs, the local preview, the social preview |
| `tools`, `tests` | the tools of `tools/`, or one of them by its name; the tests |
| `contributing`, `architecture`, `changelog`, `security`, `conduct` | the documents of the project |
| `make`, `pre-commit`, `deps`, `pyproject` | the `Makefile`, the hooks, `uv.lock` with the `dev` tools, the settings of `pyproject.toml` |
| `git`, `editorconfig`, `markdownlint`, `lychee` | the `.gitignore` and `.gitattributes` of the repository; `.editorconfig`; the rules of markdownlint; the settings of lychee |
| `workflows`, `dependabot`, `rulesets` | the workflows, or one of them by its name; `dependabot.yml`; the rulesets |
| `github` | the issue forms, the template of a pull request, `CODEOWNERS` |
| `release` | the commit that gives `CHANGELOG.md` the heading of a version |

- One topic per commit: several small commits rather than one large one. A change of `content/` goes with
  the READMEs and the pictures it builds, in one commit.
- One emoji per commit, the same emoji for the same type every time. A breaking change, such as a renamed
  README that links point to, adds 💥 after the emoji and `!` after the type: `✨💥 feat(readme)!: …`.
- The hook checks the type, the form and the length of the subject (100 characters at most), and that
  the second line is empty. The emoji and the scope are not required by it: `fix: …` from a contributor
  passes. The messages Git writes itself (`Merge …`, `Revert "…"`, `fixup! …`) pass too.
- Published history is never rewritten to change a message.

## 📓 Changelog and releases

[CHANGELOG.md](CHANGELOG.md) lists what changes for a reader of the page or for someone who works on
the repository: the content and the look of the page, the commands and the checks. Its format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

- With each change, add a line under `## [Unreleased]`, in the group that fits: `Added`, `Changed`,
  `Removed` or `Fixed`.
- Write the line for someone who did not follow the work: what changed and why, in a sentence. The
  commits keep the details.
- `make test` checks the form of the file: the heading of each section, the order of the versions, the
  names of the groups.

### Versions

GitHub shows the files of `main`: a change is on the page as soon as it is merged, release or not. A
version names a state of the page, and dates it.

| Number | When | Example |
| --- | --- | --- |
| `MAJOR` | a new look or a new structure of the page | the page rebuilt from data files, `v1.0.0` |
| `MINOR` | a new section, new content, a new command or check | a project added to the page |
| `PATCH` | wording and small fixes | a date corrected, a translation, a bug of a tool |

### Make a release

```bash
# 1. main is up to date and passes every check
git switch main && git pull
make check
# 2. on a branch: in CHANGELOG.md, rename "## [Unreleased]" to "## [vX.Y.Z] - YYYY-MM-DD",
#    and write a new "## [Unreleased]" above it
git switch -c release/vX.Y.Z
make notes VERSION=vX.Y.Z                        # the notes, as the release will show them
git add CHANGELOG.md
git commit -m "🚀 chore(release): vX.Y.Z"
git push -u origin release/vX.Y.Z
# 3. the pull request; once CI is green, merge it
gh pr create --fill
gh pr merge --merge --delete-branch
# 4. tag the merge commit on main and push the tag
git switch main && git pull
git log -1                                       # the commit the tag will name, for good
git tag vX.Y.Z
git push origin vX.Y.Z
# -> the Release workflow runs the checks of CI on the tag, then publishes the release
```

- A release needs no issue: its pull request holds one commit, the new heading of `CHANGELOG.md`.
- The notes of the release are the section of `CHANGELOG.md` whose heading names the tag
  (`## [v1.0.0] - 2026-12-12` for `v1.0.0`). Without that section the Release workflow fails, and nothing
  is published.
- The notes carry each paragraph and each entry on one line: GitHub shows a release with a line break
  wherever its notes have one, and `CHANGELOG.md` wraps its lines like every document here.
- The release holds `social-preview-dark.png` and `social-preview-light.png`, the top of the page as
  that version draws it: run `make social` before the release when the top changed.
- The workflow publishes with `gh release create`, the GitHub CLI of the runner, and reads the notes
  with the Python of the runner: no third-party action runs and nothing is installed in the only job
  that can write. It stops when the tag is not on GitHub, and a release that exists is not overwritten.
- A release tag cannot be moved or deleted afterwards ([ruleset](#-branch-and-tag-rules)): one on the
  wrong commit stays, and the fix gets the next `PATCH` version.
- The release tags are not signed: their ruleset protects them.
- A change of the tooling or of a document can wait in `[Unreleased]` for the next release.

## 🩹 Troubleshooting

| What happens | What to do |
| --- | --- |
| `make build-check` or CI says `out of date: README.md` | a README or a picture was edited by hand, or `content/` changed without a build: `make build`, then commit the files it wrote |
| the build prints `error: fr.toml: [projects] has no entry '…'` | `profile.toml` lists something a language has no sentence for: add the entry to that language |
| the build prints `… needs 349 pixels, the narrow picture has 320` | a line or a word is too wide for its picture: shorten the entry the message names |
| the build prints `social preview: the wide picture of the top is 880 x 462 pixels` | the facts of `[hero]` in `en.toml` no longer fit one row: shorten them, the top is also the [social preview](#social-preview) |
| a hook changed a file and stopped the commit | look at the change, `git add` it, commit again |
| `uv` fails with `The lockfile … needs to be updated` | `pyproject.toml` changed without `uv.lock`: `uv lock`, then commit both |
| the repository is in iCloud Drive, and the environment is slow or loses files | a folder whose name ends in `.nosync` is not synced: `uv venv .venv.nosync`, then `ln -s .venv.nosync .venv`; `.gitignore` lists both |
| GitHub refuses a push to `main` | [the ruleset of `main`](#-branch-and-tag-rules): push a branch and open a pull request |
| GitHub refuses to move or to delete a tag `v*` | [the ruleset of the tags](#-branch-and-tag-rules): a tag stays where it is, the fix takes the next number |
| the *Release* workflow fails with `CHANGELOG.md has no section '## [vX.Y.Z] - YYYY-MM-DD'` | the tag names a version the file does not have, and nothing was published: give the section its heading in a pull request, then tag the next `PATCH` version |
| a pull request cannot be merged: "Commits must have verified signatures" | [sign the commits](#signed-commits) of the branch |
| the *Links* workflow no longer runs | GitHub pauses a scheduled workflow after 60 days without a commit: `gh workflow enable links.yml` |
