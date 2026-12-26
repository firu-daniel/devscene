"""The rule this file exists to enforce: `parse` reads a command line as `flow-walker.sh` →
`# --- Arguments` reads it — the four verbs, each verb's flags plus the added `--flows`, the value
checks in bash's order — and refuses with bash's exact text, without the `flow-walker: ` prefix.
`run` and `returned`, which bash never had, take the `docs`, the `task` and the `user_review`
engine, and all their flags are required. `observations`, which bash never had either, takes a
branch and a main checkout, both required.

Every expected text is a literal, written for the four verbs from
`cli/templates/scripts/flow-walker.sh`'s argument section and header `USAGE`, for the others from
the task plan's rules, never taken from the output of the code under test. Resolving paths and the
exit status are `commands/flow_walker.py`'s and not covered here.
"""

from typing import Final

import pytest

from devscene_flow_host.commands.arguments import Invocation, UsageError, parse

_WALK: Final = ["--flow", "task_plan_writing", "--branch", "feat_x", "--flows", "flows"]


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        ([], "missing subcommand: start, next, current or check-round-file"),
        (["walk"], "unknown subcommand 'walk': expected start, next, current or check-round-file"),
        (["start", "--outcome", "PASS"], "'--outcome' is not a flag of 'start'"),
        (["check-round-file", "--flow", "x"], "'--flow' is not a flag of 'check-round-file'"),
        (["check-round-file", "--flows", "flows"], "'--flows' is not a flag of 'check-round-file'"),
        (["current", *_WALK, "--skipped", "none"], "'--skipped' is not a flag of 'current'"),
        (["start", *_WALK, "--skipped", "none"], "'--skipped' is not a flag of 'start'"),
        (["next", *_WALK, "--skipped", "none"], "'--skipped' is not a flag of 'next'"),
        (["start", "--flow"], "--flow requires a value"),
        (["start", "--branch", "a\nb"], "the value of --branch carries a newline"),
        (["next", "--findings", "a\tb"], "the value of --findings carries a tab"),
        (["next", "--node", "Writer"], "'Writer' is not a node name"),
        (["next", "--node", ""], "'' is not a node name"),
        (["check-round-file"], "missing required flag --findings"),
        (["check-round-file", "--findings", ""], "missing required flag --findings"),
        (["start", "--branch", "b", "--flows", "f"], "missing required flag --flow"),
        (["start", "--flow", "f", "--flows", "f"], "missing required flag --branch"),
        (["start", "--flow", "f", "--branch", "b"], "missing required flag --flows"),
        (["next", *_WALK], "missing required flag --outcome"),
        (["next", *_WALK, "--outcome", "PA-SS"], "outcome 'PA-SS' is not an outcome name"),
        (
            ["next", *_WALK, "--outcome", "FAIL"],
            "outcome FAIL requires --findings with the reviewer's findings_file",
        ),
        (
            ["start", "--flow", "Task-plan", "--branch", "b", "--flows", "f"],
            "unknown flow 'Task-plan'",
        ),
    ],
)
def test_each_refusal_carries_bashs_text(argv: list[str], message: str) -> None:
    with pytest.raises(UsageError) as raised:
        parse(argv)
    assert str(raised.value) == message


def test_the_flag_check_comes_before_the_value_check() -> None:
    with pytest.raises(UsageError) as raised:
        parse(["current", "--entry"])
    assert str(raised.value) == "'--entry' is not a flag of 'current'"


def test_start_parses() -> None:
    assert parse(["start", *_WALK, "--entry", "writer"]) == Invocation(
        command="start",
        flow="task_plan_writing",
        branch="feat_x",
        flows="flows",
        entry="writer",
    )


def test_next_parses() -> None:
    argv = ["next", *_WALK, "--outcome", "FAIL", "--node", "gate_1", "--findings", "r/f.md"]
    assert parse(argv) == Invocation(
        command="next",
        flow="task_plan_writing",
        branch="feat_x",
        flows="flows",
        outcome="FAIL",
        node="gate_1",
        findings="r/f.md",
    )


def test_current_parses() -> None:
    assert parse(["current", *_WALK]) == Invocation(
        command="current", flow="task_plan_writing", branch="feat_x", flows="flows"
    )


def test_check_round_file_parses() -> None:
    assert parse(["check-round-file", "--findings", "r/f.md"]) == Invocation(
        command="check-round-file", findings="r/f.md"
    )


# --- run and returned -----------------------------------------------------------------------------

_TERMINAL: Final = {
    "--engine": "docs",
    "--branch": "feat_x",
    "--plugin-dir": "/p",
    "--main-repo": "/m",
    "--flows": "/m/bin/flows",
}


def _terminal(verb: str, **changed: str | None) -> list[str]:
    """`verb` with every flag; a flag, spelled with `_`, is changed, or left out when `None`."""
    values: dict[str, str | None] = dict(_TERMINAL)
    if verb == "returned":
        values["--step"] = "0a1b2c3d"
    values.update({"--" + name.replace("_", "-"): value for name, value in changed.items()})
    argv = [verb]
    for flag, value in values.items():
        if value is not None:
            argv += [flag, value]
    return argv


def _refusal(argv: list[str]) -> str:
    with pytest.raises(UsageError) as raised:
        parse(argv)
    return str(raised.value)


@pytest.mark.parametrize("verb", ["run", "returned"])
@pytest.mark.parametrize("value", [None, ""], ids=["left-out", "empty"])
@pytest.mark.parametrize("flag", ["engine", "branch", "plugin-dir", "main-repo", "flows"])
def test_each_flag_of_a_terminal_verb_is_required(verb: str, value: str | None, flag: str) -> None:
    argv = _terminal(verb, **{flag.replace("-", "_"): value})
    assert _refusal(argv) == f"missing required flag --{flag}"


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (_terminal("returned", step=None), "missing required flag --step"),
        (_terminal("run", step="0a1b2c3d"), "'--step' is not a flag of 'run'"),
        (_terminal("run", flow="x"), "'--flow' is not a flag of 'run'"),
        (_terminal("returned", outcome="PASS"), "'--outcome' is not a flag of 'returned'"),
        (["start", "--engine", "docs"], "'--engine' is not a flag of 'start'"),
        (["run", "--engine"], "--engine requires a value"),
        (_terminal("run", branch="a\nb"), "the value of --branch carries a newline"),
        (_terminal("run", branch="a$b"), "the value of --branch carries a '$'"),
        (_terminal("returned", plugin_dir="/$p"), "the value of --plugin-dir carries a '$'"),
        (_terminal("run", engine="other"), "unknown engine 'other'"),
        (_terminal("returned", engine="other"), "unknown engine 'other'"),
    ],
)
def test_each_refusal_of_a_terminal_verb(argv: list[str], message: str) -> None:
    assert _refusal(argv) == message


def test_a_dollar_sign_is_kept_in_a_step_verbs_branch() -> None:
    assert parse(["current", *_WALK, "--branch", "a$b"]).branch == "a$b"


@pytest.mark.parametrize("engine", ["docs", "task", "user_review"])
def test_the_terminal_verbs_parse(engine: str) -> None:
    assert parse(_terminal("run", engine=engine)) == Invocation(
        command="run",
        branch="feat_x",
        flows="/m/bin/flows",
        engine=engine,
        plugin_dir="/p",
        main_repo="/m",
    )
    assert parse(_terminal("returned", engine=engine)) == Invocation(
        command="returned",
        branch="feat_x",
        flows="/m/bin/flows",
        engine=engine,
        plugin_dir="/p",
        main_repo="/m",
        step="0a1b2c3d",
    )


_OBSERVATIONS: Final = ["observations", "--branch", "feat_x", "--main-repo", "/m"]


def test_observations_parses() -> None:
    assert parse(_OBSERVATIONS) == Invocation(
        command="observations", branch="feat_x", main_repo="/m"
    )


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (["observations", "--main-repo", "/m"], "missing required flag --branch"),
        (["observations", "--branch", "feat_x"], "missing required flag --main-repo"),
        ([*_OBSERVATIONS, "--branch", ""], "missing required flag --branch"),
        ([*_OBSERVATIONS, "--main-repo", ""], "missing required flag --main-repo"),
        ([*_OBSERVATIONS, "--engine", "task"], "'--engine' is not a flag of 'observations'"),
        ([*_OBSERVATIONS, "--flows", "/f"], "'--flows' is not a flag of 'observations'"),
        ([*_OBSERVATIONS, "--branch"], "--branch requires a value"),
        ([*_OBSERVATIONS, "--branch", "a$b"], "the value of --branch carries a '$'"),
        ([*_OBSERVATIONS, "--main-repo", "/$m"], "the value of --main-repo carries a '$'"),
    ],
)
def test_each_refusal_of_observations(argv: list[str], message: str) -> None:
    assert _refusal(argv) == message


def test_a_flow_with_a_tab_reaches_the_flow_name_check() -> None:
    with pytest.raises(UsageError) as raised:
        parse(["current", "--flow", "a\tb", "--branch", "b", "--flows", "f"])
    assert str(raised.value) == "unknown flow 'a\tb'"


def test_a_branch_with_a_tab_is_kept() -> None:
    parsed = parse(["current", "--flow", "f", "--branch", "a\tb", "--flows", "f"])
    assert parsed.branch == "a\tb"


def test_a_repeated_flag_keeps_its_last_value() -> None:
    parsed = parse(["current", *_WALK, "--branch", "feat_y"])
    assert parsed.branch == "feat_y"
