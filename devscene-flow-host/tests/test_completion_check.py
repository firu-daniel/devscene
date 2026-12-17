"""The rule this file exists to enforce: `check_completion` names every ledger entry other than `D`
that is still `[ ]`, with its text, in ledger order, and every `PHASES` flag whose recorded
`- phases:` value differs from the live `devscene.config.json` one, with the entries
`SEEDED_BY_PHASE["task"]` says it gates; `passed` holds exactly when it names nothing; a malformed
`- phases:` line's `RecordError` propagates; and `completion_detail` renders the result one line per
name.

Every ledger and configuration is planted under `tmp_path`; every expected value is written from the
rules in the task plan, never taken from the output of the code under test.

Deliberately not covered:
- A missing ledger or configuration, whose `RecordError` is the readers' and asserted in
  `tests/test_ledger.py` and `tests/test_config.py`.
"""

import json
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.completion_check import (
    CompletionCheck,
    PhaseDisagreement,
    check_completion,
    completion_detail,
)
from devscene_flow_host.records.errors import RecordError

_STATE_DIR: Final = "state"
_BRANCH: Final = "feat_x"
_PHASES_ON_QA: Final = "- phases: parity=false, qa=true, docs=false"
_DS_TEXT: Final = "Branch statistics resolved (committed & pushed, or none written)"
_P0_TEXT: Final = "Untrusted input screened (prompt-injection-reviewer SAFE)"

# `host/ledger_templates/task.md`'s entries, rendered with `parity=false, qa=true, docs=false`, the
# `G` and `D*` texts shortened.
_LEDGER: Final = """# Flow progress — feat_x   (engine: task)

## Run mode
{phases_line}
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Planning
- [{p0}] P0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [x] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)
- [x] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui
- [x] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)

## Implementation
- [x] A.      Tasks implemented (story-index readiness all [x])
- [-] A1.5g.  Branch parity review resolved (index committed, with or without findings)
- [-] A1.5f.  Parity findings fixed (findings index all [x], or listing none)
- [x] A2g.    Branch architecture review resolved (index committed, with or without findings)
- [x] A2f.    Architecture findings fixed (findings index all [x], or listing none)
- [x] Bg.     Branch review generated & committed
- [x] Bm.     Review-plan meta-review PASS (B.2)
- [x] C.      Code-review findings fixed
- [x] C2g.    Skeptic review resolved (index committed, with or without findings)
- [x] C2m.    Skeptic meta-review PASS — or not owed (C2.1 returned PASS, so C2.2 never ran)
- [x] C2f.    Skeptic findings fixed (findings index all [x], or listing none)
- [x] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [x] G.      Run gates passed
- [-] Dd.     Docs phase resolved
- [{ds}] Ds.     Branch statistics resolved (committed & pushed, or none written)
- [x] Do.     Improvement observations resolved
- [x] Dc.     Clarification digest resolved
- [ ] D.      Run complete (completion check passed; the Done summary follows)
"""


def _plant(
    root: Path,
    *,
    phases: object,
    phases_line: str = _PHASES_ON_QA,
    p0: str = "x",
    ds: str = "x",
) -> None:
    (root / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": _STATE_DIR, "phases": phases}),
        encoding="utf-8",
    )
    ledger = root / _STATE_DIR / "flow_progress" / "feat_x_progress.md"
    ledger.parent.mkdir(parents=True)
    ledger.write_text(_LEDGER.format(phases_line=phases_line, p0=p0, ds=ds), encoding="utf-8")


_LIVE_ON_QA: Final = {"parity": False, "qa": True, "docs": False}


def test_a_resolved_ledger_with_matching_phases_passes(tmp_path: Path) -> None:
    _plant(tmp_path, phases=_LIVE_ON_QA)
    check = check_completion(tmp_path, _STATE_DIR, _BRANCH)
    assert check == CompletionCheck(unresolved=(), disagreements=())
    assert check.passed


def test_an_open_ds_is_named_with_its_text(tmp_path: Path) -> None:
    _plant(tmp_path, phases=_LIVE_ON_QA, ds=" ")
    check = check_completion(tmp_path, _STATE_DIR, _BRANCH)
    assert check.unresolved == (("Ds", _DS_TEXT),)
    assert check.disagreements == ()
    assert not check.passed


def test_an_open_p0_is_named_too(tmp_path: Path) -> None:
    _plant(tmp_path, phases=_LIVE_ON_QA, p0=" ", ds=" ")
    check = check_completion(tmp_path, _STATE_DIR, _BRANCH)
    assert check.unresolved == (("P0", _P0_TEXT), ("Ds", _DS_TEXT))


def test_d_alone_open_is_not_named(tmp_path: Path) -> None:
    _plant(tmp_path, phases=_LIVE_ON_QA)
    assert check_completion(tmp_path, _STATE_DIR, _BRANCH).unresolved == ()


def test_a_docs_flag_turned_on_after_the_write_names_dd(tmp_path: Path) -> None:
    _plant(tmp_path, phases={"parity": False, "qa": True, "docs": True})
    check = check_completion(tmp_path, _STATE_DIR, _BRANCH)
    assert check.unresolved == ()
    assert check.disagreements == (
        PhaseDisagreement(phase="docs", recorded=False, live=True, entries=("Dd",)),
    )
    assert not check.passed


def test_an_unresolvable_live_qa_names_p2_and_e(tmp_path: Path) -> None:
    _plant(tmp_path, phases={"parity": False, "qa": "yes", "docs": False})
    check = check_completion(tmp_path, _STATE_DIR, _BRANCH)
    assert check.disagreements == (
        PhaseDisagreement(phase="qa", recorded=True, live=None, entries=("P2", "E")),
    )


def test_a_ledger_with_no_phases_line_disagrees_on_every_boolean_phase(tmp_path: Path) -> None:
    _plant(tmp_path, phases={"parity": True, "qa": "yes", "docs": False}, phases_line="")
    check = check_completion(tmp_path, _STATE_DIR, _BRANCH)
    assert check.disagreements == (
        PhaseDisagreement(phase="parity", recorded=None, live=True, entries=("A1.5g", "A1.5f")),
        PhaseDisagreement(phase="docs", recorded=None, live=False, entries=("Dd",)),
    )
    assert completion_detail(check) == (
        "- phases.parity: recorded absent, live true — gates A1.5g, A1.5f\n"
        "- phases.docs: recorded absent, live false — gates Dd"
    )


def test_a_malformed_phases_line_raises_the_readers_error(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        phases=_LIVE_ON_QA,
        phases_line="- phases: parity=false, qa=true, docs=maybe",
    )
    ledger = tmp_path / _STATE_DIR / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        check_completion(tmp_path, _STATE_DIR, _BRANCH)
    assert str(raised.value) == (
        f"{ledger}: the '- phases:' line under '## Run mode' is not "
        "'<name>=<true|false>, …': 'parity=false, qa=true, docs=maybe'"
    )


def test_the_detail_renders_one_line_per_name() -> None:
    check = CompletionCheck(
        unresolved=(("Ds", _DS_TEXT),),
        disagreements=(
            PhaseDisagreement(phase="qa", recorded=True, live=None, entries=("P2", "E")),
        ),
    )
    assert completion_detail(check) == (
        "- Ds — Branch statistics resolved (committed & pushed, or none written)\n"
        "- phases.qa: recorded true, live unresolvable — gates P2, E"
    )
