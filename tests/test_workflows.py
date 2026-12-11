"""The workflows of .github/workflows/ keep promises that no run of CI checks.

An action called by tag runs whatever commit the tag points to that day: every action
is pinned to a commit, with its version in a comment for the reader and for Dependabot.
GitHub refuses a run that calls an action by tag (a setting of the repository); this
test says so before the push.

The same goes for what a workflow may do and for how long, and for the hooks: what
they read, and when the tests start.
"""

from pathlib import Path
import re

import pytest

from tools import ROOT

FOLDER: Path = ROOT / ".github" / "workflows"
WORKFLOWS: list[Path] = sorted(FOLDER.glob(pattern="*.yml"))
USES: re.Pattern[str] = re.compile(
    pattern=r"\s*(?:- )?uses: (?P<action>\S+)@(?P<ref>\S+?)(?: # (?P<version>\S+))?"
)
# a job of a workflow: its key, then its lines up to the next job
JOB: re.Pattern[str] = re.compile(
    pattern=r"^  (?P<key>[\w-]+):\n(?P<body>(?:(?:    .*)?\n)+)", flags=re.MULTILINE
)


def actions_of(workflow: Path) -> list[re.Match[str]]:
    """Each `uses:` line of a workflow: the action, its pin, its comment."""
    lines: list[str] = workflow.read_text(encoding="utf-8").splitlines()
    called: list[str] = [
        line for line in lines if re.match(pattern=r"\s*(- )?uses: ", string=line)
    ]
    found: list[re.Match[str]] = [
        match for line in called if (match := USES.fullmatch(string=line))
    ]
    assert len(found) == len(called), f"{workflow.name}: a `uses:` line was not read"
    return found


def jobs_of(workflow: Path) -> dict[str, str]:
    """The lines of each job of a workflow, by the key of the job."""
    text: str = workflow.read_text(encoding="utf-8")
    jobs: str = text.split(sep="\njobs:\n", maxsplit=1)[1]
    return {job["key"]: job["body"] for job in JOB.finditer(string=jobs)}


def test_the_workflows_are_found() -> None:
    assert [workflow.name for workflow in WORKFLOWS] == ["ci.yml", "links.yml"]


def test_the_jobs_of_a_workflow_are_read() -> None:
    assert list(jobs_of(workflow=FOLDER / "ci.yml")) == [
        "lint",
        "test",
        "preview",
        "ci",
    ]


@pytest.mark.parametrize(
    argnames="workflow", argvalues=WORKFLOWS, ids=lambda workflow: workflow.name
)
def test_every_action_is_pinned_to_a_commit(workflow: Path) -> None:
    called: list[re.Match[str]] = actions_of(workflow=workflow)
    assert called, f"{workflow.name} calls no action"
    for used in called:
        where: str = f"{workflow.name}: {used['action']}"
        assert re.fullmatch(pattern=r"[0-9a-f]{40}", string=used["ref"]), (
            f"{where} is pinned to '{used['ref']}', not to a commit hash"
        )
        assert re.fullmatch(pattern=r"v?\d+(\.\d+)*", string=used["version"] or ""), (
            f"{where} has no version in a comment after its hash"
        )


@pytest.mark.parametrize(
    argnames="workflow", argvalues=WORKFLOWS, ids=lambda workflow: workflow.name
)
def test_a_workflow_gives_its_token_nothing_by_default(workflow: Path) -> None:
    """Each job then asks for what it needs: here, to read the repository."""
    text: str = workflow.read_text(encoding="utf-8")
    assert re.search(pattern=r"^permissions: \{\}", string=text, flags=re.MULTILINE)
    for key, body in jobs_of(workflow=workflow).items():
        asked: list[str] = re.findall(
            pattern=r"^    permissions:(?: \{\})?\n((?:      .*\n)*)",
            string=body,
            flags=re.MULTILINE,
        )
        assert len(asked) == 1, f"{workflow.name}: the job `{key}` asks for nothing"
        assert "write" not in asked[0], f"{workflow.name}: the job `{key}` writes"


@pytest.mark.parametrize(
    argnames="workflow", argvalues=WORKFLOWS, ids=lambda workflow: workflow.name
)
def test_a_job_that_hangs_is_stopped(workflow: Path) -> None:
    """Without a limit of its own, a job runs for six hours before GitHub stops it."""
    for key, body in jobs_of(workflow=workflow).items():
        assert re.search(
            pattern=r"^    timeout-minutes: \d+$", string=body, flags=re.MULTILINE
        ), f"{workflow.name}: the job `{key}` has no timeout"


def test_the_commit_messages_of_a_pull_request_are_checked() -> None:
    """The commit-msg hook only runs where a commit is made, when it is installed."""
    lint: str = jobs_of(workflow=FOLDER / "ci.yml")["lint"]
    assert "run: make commits" in lint
    assert "fetch-depth: 0" in lint, (
        "a shallow checkout has no origin/main to compare with"
    )


def test_the_generated_files_are_checked_on_a_pull_request() -> None:
    """A README edited in the web editor of GitHub meets no hook."""
    preview: str = jobs_of(workflow=FOLDER / "ci.yml")["preview"]
    assert "run: make build-check" in preview


def test_the_last_job_waits_for_every_other_job() -> None:
    """The ruleset requires this job only: one it does not wait for is not required."""
    jobs: dict[str, str] = jobs_of(workflow=FOLDER / "ci.yml")
    needed: re.Match[str] | None = re.search(
        pattern=r"^    needs: \[(.+)\]$", string=jobs["ci"], flags=re.MULTILINE
    )
    assert needed
    assert needed[1].split(sep=", ") == [key for key in jobs if key != "ci"]
    assert "    if: always()" in jobs["ci"]


def test_the_size_of_every_tracked_file_is_checked() -> None:
    """Without --enforce-all the hook reads the files a commit adds: none in CI."""
    hooks: str = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    assert re.search(
        pattern=r"- id: check-added-large-files\n(?: +#.*\n)* +args: \[.*--enforce-all.*\]",
        string=hooks,
    )


# a file a test reads by its name: ROOT / ".github" / "rulesets"
READ: re.Pattern[str] = re.compile(pattern=r'ROOT((?: / "[^"]+")+)')
# what a build writes is never in a commit
BUILT: set[str] = {"dist"}


def test_the_tests_run_before_a_commit_that_changes_a_file_they_read() -> None:
    """The pytest hook starts on files of its pattern: a file a test reads is one."""
    hooks: str = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    hook: re.Match[str] | None = re.search(
        pattern=r"- id: pytest\n(?: +(?!- id:).*\n)*? +files: (\S+)\n", string=hooks
    )
    assert hook
    started: re.Pattern[str] = re.compile(pattern=hook[1])
    read: set[str] = set()
    for test in sorted((ROOT / "tests").glob(pattern="*.py")):
        for written in READ.findall(string=test.read_text(encoding="utf-8")):
            read.add("/".join(re.findall(pattern=r'"([^"]+)"', string=written)))
    # a file this search does not find is not checked: it has to find those this test
    # reads
    assert {"tests", ".pre-commit-config.yaml", "Makefile"} <= read
    for name in sorted(read):
        if name.split(sep="/")[0] in BUILT:
            continue
        path: Path = ROOT / name
        assert path.exists(), name
        assert started.search(string=f"{name}/" if path.is_dir() else name), name


@pytest.mark.parametrize(
    argnames="folder", argvalues=["tools", "content", "assets", "social-preview"]
)
def test_the_tests_run_before_a_commit_that_changes_what_the_tools_read(
    folder: str,
) -> None:
    """The tools read these folders through `tools.ROOT`, not by a path of a test."""
    hooks: str = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    hook: re.Match[str] | None = re.search(
        pattern=r"- id: pytest\n(?: +(?!- id:).*\n)*? +files: (\S+)\n", string=hooks
    )
    assert hook
    assert (ROOT / folder).is_dir()
    assert re.search(pattern=hook[1], string=f"{folder}/file")
