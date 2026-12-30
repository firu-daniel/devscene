"""The rule this file exists to enforce: `PhaseLedger` and `gates_passed` answer for a user-review
round as they do for a task run — the gate reads the round's own entries and its recorded
`- phases:` and `- remote-skipped:` lines, the outcome leaves out only the terminal entry it is
given, and the gates count only the indices of the gate key they are given.

The ledger is `devscene-flow-host`'s `host/ledger_templates/user_review.md` copied with its marks
filled; every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's
`git` configuration shut out; every expected value is a literal.

Deliberately not covered:
- The task ledger's answers, `success_rate` and `guarded`: `tests/test_task_run_phases.py` holds
  them through `read_task_run_phases`.
"""

import os
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError

from devscene_run_report.records.phase_ledger import (
    GatesPassed,
    HeadlessSkipped,
    LedgerOutcome,
    NotEnabled,
    PhaseLedger,
    SeededSkipped,
    Unresolved,
    gates_passed,
)
from repo_fixtures import git

_BRANCH: Final = "feat_x"

# `devscene-flow-host`'s `host/ledger_templates/user_review.md`, line for line, with its branch,
# round and run-mode placeholders left as format fields or filled.
_TEMPLATE: Final = """# Flow progress — feat_x   (engine: user_review, round 2)

## Run mode
- phases: {phases}   (from devscene.config.json, read at this write; an unset flag is false)
- remote-skipped: {remote}   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal)

## Fix planning
- [ ] R0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [ ] R1. Fix plan written & converged (parity + architecture gates PASS)
- [ ] R2. Fix plan + source review committed
## Fixing
- [ ] R3. All fix-plan findings implemented (fix-plan index all [x])
- [ ] RU. UI-test plan updated for the fixes (augment committed, nothing to add, or no_ui)
- [ ] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [ ] RG. Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)
- [ ] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [ ] R5s. Post-user-review statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
- [ ] R5c. Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
- [ ] R5. Round complete (completion check passed; the Done summary follows)
"""  # noqa: E501


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _config(typecheck: str | None = None) -> HarnessConfig:
    return HarnessConfig(
        state_dir="state",
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": True, "qa": True, "docs": True}),
        typecheck_command=typecheck,
    )


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _ledger(
    root: Path,
    marks: Mapping[str, str],
    *,
    phases: str = "parity=true, qa=true, docs=true",
    remote: str = "none",
) -> PhaseLedger:
    """The round's ledger planted under `root`, every entry `[x]` unless `marks` says otherwise."""
    lines = []
    for line in _TEMPLATE.format(phases=phases, remote=remote).split("\n"):
        if line.startswith("- [ ] "):
            text = line.removeprefix("- [ ] ")
            line = f"- [{marks.get(text.split('.')[0], 'x')}] {text}"
        lines.append(line)
    _write(root, "state/flow_progress/feat_x_progress.md", "\n".join(lines))
    return PhaseLedger(root, _config(), _BRANCH)


def test_an_open_entry_is_unresolved(tmp_path: Path) -> None:
    assert _ledger(tmp_path, {"R4": " "}).gate(("R4",), "qa") == Unresolved(("R4",))


def test_a_done_entry_leaves_the_answer_to_the_artifact(tmp_path: Path) -> None:
    assert _ledger(tmp_path, {}).gate(("R4",), "qa") is None


def test_a_skip_with_the_phase_off_is_not_enabled(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, {"R4": "-"}, phases="parity=true, qa=false, docs=true")
    assert ledger.gate(("R4",), "qa") == NotEnabled("qa")


def test_a_skip_recorded_as_remote_skipped_is_headless_skipped(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, {"R4": "-"}, remote="qa")
    assert ledger.gate(("R4",), "qa") == HeadlessSkipped()


def test_a_skip_neither_line_explains_is_seeded_skipped(tmp_path: Path) -> None:
    assert _ledger(tmp_path, {"R4": "-"}).gate(("R4",), "qa") == SeededSkipped()


def test_an_id_the_ledger_does_not_hold_is_a_record_error(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, {})
    with pytest.raises(RecordError) as raised:
        ledger.gate(("E",), "qa")
    path = tmp_path / "state/flow_progress/feat_x_progress.md"
    assert str(raised.value) == f"{path}: no 'E.' entry"


def test_the_terminal_entry_alone_open_is_ready(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, {"R4": "-", "R5": " "})
    assert ledger.outcome("R5") == LedgerOutcome(ready=True, unresolved=())


def test_an_entry_open_beside_the_terminal_one_is_named(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, {"R5d": " ", "R5": " "})
    assert ledger.outcome("R5") == LedgerOutcome(
        ready=False,
        unresolved=(
            (
                "R5d",
                "Docs phase resolved (docs committed, nothing to write, or failed with the cause "
                "logged)",
            ),
        ),
    )


def test_the_gates_count_only_their_own_keys_indices(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "feat_x")
    heading = "## Phase 2 Readiness — Ordered Fix List\n"
    one = f"{heading}1. [x] **Finding 1** — a _(layer: cli)_\n"
    two = f"{one}2. [x] **Finding 2** — b _(layer: cli)_\n"
    for name, text in {
        "task_round_1": two,
        "task_round_2": two,
        "review_1_round_1": two,
        "review_2_round_1": one,
    }.items():
        _write(tmp_path, f"state/test_fix_plans/feat_x_{name}.md", text)
    git(tmp_path, "add", "--", "state")
    git(tmp_path, "commit", "-q", "-m", "test fix plans")
    assert gates_passed(tmp_path, _config("<none>"), _BRANCH, "review_2") == GatesPassed(
        round=2, fixes=1, typecheck_run=False
    )
