# Developer commands. Run `make` or `make help` to list them.
# Works with the GNU Make 3.81 shipped with macOS.

SHELL := /bin/bash
.DEFAULT_GOAL := help

UV     ?= uv
PYTHON := $(UV) run python
# commits: the revisions to read, by default the commits the branch adds to main
RANGE  ?= origin/main..HEAD
# coverage: more options for pytest-cov, as CI gives for the summary of a run
COVERAGE_ARGS ?=
# social: one theme (dark or light), or both when empty
THEME  ?=

.PHONY: help setup build build-check preview lint commits test coverage check social links update clean

help: ## Show this help
	@printf "\033[1mDmytroPalahin\033[0m: make <target>\n\n"
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

setup: ## Install the Python environment and the Git hooks
	$(UV) sync --locked
	$(UV) run pre-commit install --install-hooks --hook-type pre-commit --hook-type commit-msg

build: ## Write the READMEs and their pictures from content/
	$(PYTHON) -m tools.build

build-check: ## Check that the READMEs and their pictures are the ones content/ builds
	$(PYTHON) -m tools.build --check

preview: ## Write dist/preview/<language>.html: the READMEs as a page, in both themes
	$(PYTHON) -m tools.preview

lint: ## Run every pre-commit hook on every file, except the tests (make test)
	SKIP=pytest $(UV) run pre-commit run --all-files --show-diff-on-failure

commits: ## Check the messages of the commits the branch adds to main, e.g. make commits RANGE=HEAD~3..HEAD
	$(PYTHON) -m tools.commit_msg --range "$(RANGE)"

test: ## Run the test suite
	$(UV) run pytest

coverage: ## Run the test suite and list the lines of tools/ it does not reach
	$(UV) run pytest --cov $(COVERAGE_ARGS)

check: lint commits test ## The Lint and Test jobs of CI: the hooks on every file, the commit messages, the tests

social: ## Build the social preview into social-preview/, e.g. make social THEME=dark (needs Chrome or Chromium)
	$(PYTHON) -m tools.social $(if $(THEME),--theme $(THEME))

links: ## Check the links of every Markdown file (needs lychee)
	lychee --config .lychee.toml --no-progress './**/*.md'

update: ## Update the rev of the pre-commit hooks and the versions of uv.lock, as Dependabot does
	$(UV) run pre-commit autoupdate
	$(UV) lock --upgrade

clean: ## Remove build outputs and caches
	rm -rf dist .pytest_cache .ruff_cache
