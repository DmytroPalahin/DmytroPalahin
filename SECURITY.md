# Security Policy

## Scope

This repository is a profile page, and a small part of it runs on machines:

- **GitHub Actions workflows** (`.github/workflows/`);
- **build tooling** (`tools/`, `Makefile`), which a contributor runs on their own machine.

A weakness in a workflow, or a way to make the tooling run or publish what it should not, is worth
reporting. The pictures of the READMEs are SVG files written by `tools/hero.py`: they hold text and load
nothing.

## Supported versions

Only the `main` branch is maintained: the repository has no releases.

## Reporting a vulnerability

Please do **not** open a public issue. Use GitHub's private reporting instead:
[Report a vulnerability](https://github.com/DmytroPalahin/DmytroPalahin/security/advisories/new).

You will get an answer within a week. Once the fix is merged, you will be credited in the advisory, unless
you prefer otherwise.

## How the repository is protected

- `main` only changes through a pull request whose checks passed, with signed commits. Nobody pushes to
  `main` directly; the owner alone can merge a pull request before its checks pass.
- Every GitHub Action is pinned to a commit hash, and the token of a workflow run is read-only.
- Secret scanning and push protection are on, and Dependabot proposes the security updates.
- The repository stores no secret and publishes nothing by itself: GitHub shows the files of `main`.

[CONTRIBUTING.md](CONTRIBUTING.md#-branch-and-tag-rules) describes the rules and the
[settings](CONTRIBUTING.md#-security-settings).
