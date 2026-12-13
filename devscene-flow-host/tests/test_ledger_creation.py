"""The rule this file exists to enforce: the template file `host/ledger_templates/task.md` is
byte-equal to the task-engine fenced block of `plugin/instructions/autonomous_pause_and_ledger.md`
→ `### 1.3 Templates`, and `ledger_template("task")` returns it; `render_ledger` substitutes the
branch, the `phases:` values and the `remote-skipped:` value, puts the `- graph-hash:` line
directly after `- remote-skipped:`, and seeds `[-]` on exactly the entries §1.3's *"Which switch
reaches which entry"* items 1–4 reach — `phases.docs` reaching `Dd` alone, and a remote-skipped
`qa` reaching `E` and never `P2`; a `None` phase is a `RecordError` with its exact message, an
unknown remote-skipped id a `ValueError` and an engine with no template a `LookupError`; and
`create_ledger` writes a mode-`0o644` ledger and returns `True` when none exists, and returns
`False` leaving an existing one byte-identical.

Every ledger is planted under `tmp_path`; every expected text is a literal written from §1.3, never
taken from the code under test. The template is read from the checkout read-only.

Deliberately not covered:
- The `ValueError` for a seeded id the template lacks: it is not reachable through the shipped
  constants.
"""

import re
import stat
from pathlib import Path

import pytest

from devscene_flow_host.host.ledger_creation import (
    create_ledger,
    ledger_template,
    render_ledger,
)
from devscene_flow_host.records.errors import RecordError

_LEDGER_DOC = (
    Path(__file__).resolve().parents[2]
    / "plugin"
    / "instructions"
    / "autonomous_pause_and_ledger.md"
)
_TEMPLATE_FILE = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "devscene_flow_host"
    / "host"
    / "ledger_templates"
    / "task.md"
)
_STATE_DIR = "devscene"
_BRANCH = "feat_x"
_LEDGER_REL = "devscene/flow_progress/feat_x_progress.md"
_DIGEST = "sha256:" + "0123456789abcdef" * 4
_ALL_OFF = {"parity": False, "qa": False, "docs": False}
_ENTRY = re.compile(r"^- \[( |x|-)\] ([A-Za-z0-9.]+)\.\s")

_ALL_OFF_LEDGER = (
    "# Flow progress — feat_x   (engine: task)\n"
    "\n"
    "## Run mode\n"
    "- phases: parity=false, qa=false, docs=false"
    "   (from devscene.config.json, read at this write; an unset flag is false)\n"
    "- remote-skipped: none"
    "   (from the launch prompt's headless-run clause, read at this write;"
    " `none` for a session started from a terminal)\n"
    "- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef\n"
    "\n"
    "## Planning\n"
    "- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    "- [ ] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)\n"
    "- [-] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui\n"
    "- [ ] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)\n"
    "\n"
    "## Implementation\n"
    "- [ ] A.      Tasks implemented (story-index readiness all [x])\n"
    "- [-] A1.5g.  Branch parity review resolved"
    " (index committed, with or without findings)\n"
    "- [-] A1.5f.  Parity findings fixed"
    " (findings index all [x], or listing none)\n"
    "- [ ] A2g.    Branch architecture review resolved"
    " (index committed, with or without findings)\n"
    "- [ ] A2f.    Architecture findings fixed"
    " (findings index all [x], or listing none)\n"
    "- [ ] Bg.     Branch review generated & committed\n"
    "- [ ] Bm.     Review-plan meta-review PASS (B.2)\n"
    "- [ ] C.      Code-review findings fixed\n"
    "- [ ] C2g.    Skeptic review resolved"
    " (index committed, with or without findings)\n"
    "- [ ] C2m.    Skeptic meta-review PASS — or not owed (C2.1 returned PASS, so C2.2 never ran)\n"
    "- [ ] C2f.    Skeptic findings fixed"
    " (findings index all [x], or listing none)\n"
    "- [-] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)\n"
    "- [ ] G.      Run gates passed"
    " (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)\n"
    "- [-] Dd.     Docs phase resolved"
    " (docs committed, nothing to write, or failed with the cause logged)\n"
    "- [ ] Ds.     Branch statistics resolved"
    " (committed & pushed, or none written with the cause logged)\n"
    "- [ ] Do.     Improvement observations resolved"
    " (committed & pushed, none to write, or failed with the cause logged)\n"
    "- [ ] Dc.     Clarification digest resolved"
    " (committed & pushed, nothing to digest, or failed with the cause logged)\n"
    "- [ ] D.      Run complete (completion check passed; the Done summary follows)\n"
)


def _task_engine_block() -> str:
    lines = _LEDGER_DOC.read_text(encoding="utf-8").split("\n")
    section = next(i for i, line in enumerate(lines) if line.startswith("### 1.3 Templates"))
    label = next(i for i in range(section, len(lines)) if lines[i].startswith("**Task engine**"))
    start = next(i for i in range(label, len(lines)) if lines[i] == "```markdown") + 1
    end = next(i for i in range(start, len(lines)) if lines[i] == "```")
    return "\n".join(lines[start:end]) + "\n"


def _marks(text: str) -> dict[str, str]:
    found = (_ENTRY.match(line) for line in text.split("\n"))
    return {match.group(2): match.group(1) for match in found if match}


def test_the_task_template_file_is_the_section_1_3_task_engine_block() -> None:
    assert _TEMPLATE_FILE.read_bytes().decode("utf-8") == _task_engine_block()


def test_the_task_template_is_read_from_the_shipped_file() -> None:
    assert ledger_template("task") == _TEMPLATE_FILE.read_bytes().decode("utf-8")


def test_an_engine_with_no_template_is_a_lookup_error() -> None:
    with pytest.raises(LookupError, match=re.escape("no ledger template for engine 'docs'")):
        ledger_template("docs")


def test_an_all_off_local_run_renders_the_section_1_3_ledger() -> None:
    rendered = render_ledger("task", _BRANCH, phases=_ALL_OFF, remote_skipped=(), digest=_DIGEST)
    assert rendered == _ALL_OFF_LEDGER


def test_a_remote_skipped_qa_seeds_e_and_never_p2() -> None:
    rendered = render_ledger(
        "task",
        _BRANCH,
        phases={"parity": True, "qa": True, "docs": True},
        remote_skipped=("qa",),
        digest=_DIGEST,
    )
    assert "- remote-skipped: qa   (from the launch prompt's" in rendered
    assert "- phases: parity=true, qa=true, docs=true   (from" in rendered
    marks = _marks(rendered)
    assert marks["E"] == "-"
    assert marks["P2"] == " "
    assert sorted(entry for entry, mark in marks.items() if mark == "-") == ["E"]


def test_docs_on_leaves_the_five_phase_d_entries_open_in_order() -> None:
    rendered = render_ledger(
        "task",
        _BRANCH,
        phases={"parity": False, "qa": False, "docs": True},
        remote_skipped=(),
        digest=_DIGEST,
    )
    assert list(_marks(rendered).items())[-5:] == [
        ("Dd", " "),
        ("Ds", " "),
        ("Do", " "),
        ("Dc", " "),
        ("D", " "),
    ]


def test_an_unresolvable_phase_is_a_record_error() -> None:
    with pytest.raises(RecordError) as caught:
        render_ledger(
            "task",
            _BRANCH,
            phases={"parity": False, "qa": None, "docs": False},
            remote_skipped=(),
            digest=_DIGEST,
        )
    assert str(caught.value) == (
        "devscene.config.json: phases.qa is unresolvable; the ledger records only true or false"
    )


def test_an_unknown_remote_skipped_id_is_a_value_error() -> None:
    with pytest.raises(ValueError) as caught:
        render_ledger("task", _BRANCH, phases=_ALL_OFF, remote_skipped=("parity",), digest=_DIGEST)
    assert str(caught.value) == "remote-skipped id 'parity' is not one of qa"


def test_create_ledger_writes_an_absent_ledger(tmp_path: Path) -> None:
    created = create_ledger(
        tmp_path, _STATE_DIR, _BRANCH, "task", phases=_ALL_OFF, remote_skipped=(), digest=_DIGEST
    )
    ledger = tmp_path / _LEDGER_REL
    assert created is True
    assert ledger.read_text(encoding="utf-8") == _ALL_OFF_LEDGER
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o644
    assert sorted(p.name for p in ledger.parent.iterdir()) == ["feat_x_progress.md"]


def test_create_ledger_leaves_an_existing_ledger_byte_identical(tmp_path: Path) -> None:
    ledger = tmp_path / _LEDGER_REL
    ledger.parent.mkdir(parents=True)
    existing = b"# Flow progress \xe2\x80\x94 feat_x   (engine: task)\n- [x] P1. resumed\n"
    ledger.write_bytes(existing)
    created = create_ledger(
        tmp_path, _STATE_DIR, _BRANCH, "task", phases=_ALL_OFF, remote_skipped=(), digest=_DIGEST
    )
    assert created is False
    assert ledger.read_bytes() == existing
