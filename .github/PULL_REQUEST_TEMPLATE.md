<!-- One or two sentences: what changes for a reader of the profile or for a contributor, and why. -->

Closes #

## What changes

<!-- One line per topic, as the commits are split. -->

## Checks

- [ ] `make check` passes locally

For a change of the page (`content/`):

- [ ] The READMEs and the pictures were built again (`make build`), in the same commit as `content/`
- [ ] The change is in every language (`en.toml`, `fr.toml`, `ru.toml`, `ua.toml`),
      or *Translation needed* is ticked below
- [ ] The page was read in both themes and at the width of a phone (`make preview`)
- [ ] Translation needed: a maintainer should finish the translations

For a change of the tooling (tools, workflows, hooks, settings):

- [ ] What no check covers before the merge is named: a setting of GitHub, a workflow that runs on a schedule

## Documentation

- [ ] `CHANGELOG.md` has a line for the change, under `## [Unreleased]`

<!-- The other documents that follow the change: CONTRIBUTING.md, docs/ARCHITECTURE.md. "None" is an answer. -->
