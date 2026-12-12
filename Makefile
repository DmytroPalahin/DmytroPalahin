# Developer commands. Run `make` or `make help` to list them.
# Works with the GNU Make 3.81 shipped with macOS.

SHELL := /bin/bash
.DEFAULT_GOAL := help

UV     ?= uv
# the Python of the environment; the Release workflow gives the one of its runner
PYTHON := $(UV) run python
# commits: the revisions to read, by default the commits the branch adds to main
RANGE  ?= origin/main..HEAD
# coverage: more options for pytest-cov, as CI gives for the summary of a run
COVERAGE_ARGS ?=
# social: one theme (dark or light), or both when empty
THEME  ?=
# notes: the version, as its tag writes it
VERSION ?=
# the repository on GitHub: github-settings, rulesets and rulesets-check talk to it
REPO   ?= DmytroPalahin/DmytroPalahin

# the topics of the repository on GitHub, set by `make github-settings`
TOPICS := github-profile github-profile-readme profile-readme data-engineering ai-engineering mlops \
	analytics python svg github-actions

.PHONY: help setup build build-check preview lint commits test coverage check social links notes update \
	clean github-settings rulesets rulesets-check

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

notes: ## Print the notes of a release from CHANGELOG.md, e.g. make notes VERSION=v1.0.0
	@test -n "$(VERSION)" || { echo "usage: make notes VERSION=vX.Y.Z" >&2; exit 2; }
	@$(PYTHON) -m tools.changelog "$(VERSION)"

update: ## Update the rev of the pre-commit hooks and the versions of uv.lock, as Dependabot does
	$(UV) run pre-commit autoupdate
	$(UV) lock --upgrade

clean: ## Remove build outputs and caches
	rm -rf dist .pytest_cache .ruff_cache

github-settings: ## Apply the settings kept on GitHub only: description, link, topics, merge methods, security (needs gh)
	@# what the repository is and how it is made: the bio of the profile says who I am.
	@# The link is the page the repository builds.
	gh repo edit $(REPO) \
		--description "GitHub profile README | English · Français · Русский · Українська, drawn as SVG from data files" \
		--homepage "https://github.com/DmytroPalahin" \
		--enable-wiki=false --enable-projects=false
	@# the topics are these ones and no other: what I do, then what the repository is made of
	gh api --method PUT repos/$(REPO)/topics --silent \
		$(foreach topic,$(TOPICS),-f "names[]=$(topic)")
	@# a merge commit or a squash: GitHub cannot sign the commits of "Rebase and merge"
	gh api --method PATCH repos/$(REPO) --silent \
		-F allow_merge_commit=true -F allow_squash_merge=true -F allow_rebase_merge=false \
		-F delete_branch_on_merge=true
	@# secrets: an alert for each one in the history, and a push that carries one is refused
	gh api --method PATCH repos/$(REPO) --silent \
		-f "security_and_analysis[secret_scanning][status]=enabled" \
		-f "security_and_analysis[secret_scanning_push_protection][status]=enabled"
	@# Dependabot alerts, then its security updates, which need them
	gh api --method PUT repos/$(REPO)/vulnerability-alerts
	gh api --method PUT repos/$(REPO)/automated-security-fixes
	@# the form SECURITY.md sends a reporter to
	gh api --method PUT repos/$(REPO)/private-vulnerability-reporting
	@# a run that calls an action by tag is refused; the token of a run only reads
	gh api --method PUT repos/$(REPO)/actions/permissions \
		-F enabled=true -f allowed_actions=all -F sha_pinning_required=true
	gh api --method PUT repos/$(REPO)/actions/permissions/workflow \
		-f default_workflow_permissions=read -F can_approve_pull_request_reviews=false

rulesets: ## Send the rulesets of .github/rulesets to GitHub: update each one, or create it (needs gh and jq)
	@set -eu; \
	for file in .github/rulesets/*.json; do \
		name=$$(jq -r .name "$$file"); \
		id=$$(gh api repos/$(REPO)/rulesets --jq ".[] | select(.name == \"$$name\") | .id"); \
		if [ -n "$$id" ]; then \
			gh api --method PUT "repos/$(REPO)/rulesets/$$id" --input "$$file" --silent; \
			echo "updated: $$name ($$id)"; \
		else \
			gh api --method POST repos/$(REPO)/rulesets --input "$$file" --silent; \
			echo "created: $$name"; \
		fi; \
	done

rulesets-check: ## Compare the rulesets GitHub holds with the files of .github/rulesets (needs gh and jq)
	@set -eu; bad=0; \
	for file in .github/rulesets/*.json; do \
		name=$$(jq -r .name "$$file"); \
		id=$$(gh api repos/$(REPO)/rulesets --jq ".[] | select(.name == \"$$name\") | .id"); \
		if [ -z "$$id" ]; then echo "missing on GitHub: $$name ($$file)" >&2; bad=1; continue; fi; \
		if gh api "repos/$(REPO)/rulesets/$$id" \
				--jq '{name, target, enforcement, conditions, bypass_actors, rules}' | jq -S . | \
				diff - <(jq -S . "$$file"); then \
			echo "✓ $$name: GitHub holds the rules of $$file"; \
		else \
			echo "✗ $$name: GitHub (<) and $$file (>) differ" >&2; bad=1; \
		fi; \
	done; \
	exit $$bad
