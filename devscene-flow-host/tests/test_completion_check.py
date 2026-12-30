"""The rule this file exists to enforce: `check_completion` names every ledger entry other than `D`
that is still `[ ]`, with its text, in ledger order, and every `PHASES` flag whose recorded
`- phases:` value differs from the live `devscene.config.json` one, with the entries
`SEEDED_BY_PHASE["task"]` says it gates; `passed` holds exactly when it names nothing; a malformed
`- phases:` line's `RecordError` propagates; and `completion_detail` renders the result one line per
name. Over a user-review round's ledger, with `engine="user_review"`, the entry left out is `R5`,
the entries are `SEEDED_BY_PHASE["user_review"]`'s, and a differing flag that gates none there still
fails the check, rendered as `gates no entry`.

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


_R5S_TEXT: Final = (
    "Post-user-review statistics resolved (committed & pushed, or none written with the cause"
    " logged)"
)

# `host/ledger_templates/user_review.md`'s entries, rendered with
# `parity=false, qa=false, docs=false`.
_ROUND_LEDGER: Final = """# Flow progress — feat_x   (engine: user_review, round 1)

## Run mode
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Fix planning
- [x] R0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [x] R1. Fix plan written & converged (parity + architecture gates PASS)
- [x] R2. Fix plan + source review committed
## Fixing
- [x] R3. All fix-plan findings implemented (fix-plan index all [x])
- [-] RU. UI-test plan updated for the fixes (augment committed, nothing to add, or no_ui)
- [-] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [x] RG. Run gates passed
- [-] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [{r5s}] R5s. Post-user-review statistics resolved (committed & pushed, or none written with the \
cause logged)
- [x] R5o. Improvement observations resolved
- [x] R5c. Clarification digest resolved
- [ ] R5. Round complete (completion check passed; the Done summary follows)
"""


def _check_round(
    root: Path, *, parity: bool = False, qa: bool = False, docs: bool = False, r5s: str = "x"
) -> CompletionCheck:
    _plant(root, phases={"parity": parity, "qa": qa, "docs": docs})
    ledger = root / _STATE_DIR / "flow_progress" / "feat_x_progress.md"
    ledger.write_text(_ROUND_LEDGER.format(r5s=r5s), encoding="utf-8")
    return check_completion(root, _STATE_DIR, _BRANCH, engine="user_review")


def test_a_round_with_everything_but_r5_resolved_passes(tmp_path: Path) -> None:
    check = _check_round(tmp_path)
    assert check == CompletionCheck(unresolved=(), disagreements=())
    assert check.passed


def test_a_rounds_open_r5s_is_named_with_its_text_and_r5_is_not(tmp_path: Path) -> None:
    check = _check_round(tmp_path, r5s=" ")
    assert check == CompletionCheck(unresolved=(("R5s", _R5S_TEXT),), disagreements=())
    assert not check.passed


def test_a_rounds_docs_flag_turned_on_after_the_write_names_r5d(tmp_path: Path) -> None:
    assert _check_round(tmp_path, docs=True).disagreements == (
        PhaseDisagreement(phase="docs", recorded=False, live=True, entries=("R5d",)),
    )


def test_a_rounds_qa_flag_turned_on_after_the_write_names_ru_and_r4(tmp_path: Path) -> None:
    assert _check_round(tmp_path, qa=True).disagreements == (
        PhaseDisagreement(phase="qa", recorded=False, live=True, entries=("RU", "R4")),
    )


def test_a_rounds_parity_flag_gates_no_entry_and_still_fails_the_check(tmp_path: Path) -> None:
    check = _check_round(tmp_path, parity=True)
    assert check == CompletionCheck(
        unresolved=(),
        disagreements=(PhaseDisagreement(phase="parity", recorded=False, live=True, entries=()),),
    )
    assert not check.passed
    assert completion_detail(check) == (
        "- phases.parity: recorded false, live true — gates no entry"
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
