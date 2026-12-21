"""The rule this file exists to enforce: the template file `host/ledger_templates/task.md` is
byte-equal to the task-engine fenced block of `plugin/instructions/autonomous_pause_and_ledger.md`
→ `### 1.3 Templates`, and `ledger_template("task")` returns it; `render_ledger` substitutes the
branch, the `phases:` values and the `remote-skipped:` value, puts the `- graph-hash:` line
directly after `- remote-skipped:`, and seeds `[-]` on exactly the entries §1.3's *"Which switch
reaches which entry"* items 1–4 reach — `phases.docs` reaching `Dd` alone, and a remote-skipped
`qa` reaching `E` and never `P2`; a `None` phase is a `RecordError` with its exact message, an
unknown remote-skipped id a `ValueError` and an engine with no template a `LookupError`; and
`create_ledger` writes a mode-`0o644` ledger and returns `True` when none exists, and returns
`False` leaving an existing one byte-identical. `host/ledger_templates/user_review.md` is held to
the user-review block the same way; its `phases.qa` reaches `RU` and `R4`, its `phases.docs` `R5d`
alone, a remote-skipped `qa` `R4` and never `RU`, and a render with no round number is a
`ValueError`. `holds_active_round` is true only for a user-review ledger of the active round;
`write_round_ledger` leaves that ledger byte-identical, replaces a task ledger or an older
round's keeping each screened line once, and raises a `RecordError` with its exact message, the
bytes left alone, for no review file, an unreadable header and a ledger newer than the newest
review file.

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
    holds_active_round,
    ledger_template,
    render_ledger,
    write_round_ledger,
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
_USER_REVIEW_TEMPLATE_FILE = _TEMPLATE_FILE.with_name("user_review.md")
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


_SCREENED_PROMPT = "  - screened: devscene/task_prompts/feat_x_task_prompt.md sha256=" + "a" * 64
_SCREENED_REVIEW = "  - screened: devscene/user_reviews/feat_x_review.md sha256=" + "b" * 64

_ROUND_2_LEDGER = (
    "# Flow progress — feat_x   (engine: user_review, round 2)\n"
    "\n"
    "## Run mode\n"
    "- phases: parity=false, qa=false, docs=false"
    "   (from devscene.config.json, read at this write; an unset flag is false)\n"
    "- remote-skipped: none"
    "   (from the launch prompt's headless-run clause, read at this write;"
    " `none` for a session started from a terminal)\n"
    "- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef\n"
    "\n"
    "## Fix planning\n"
    "- [ ] R0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    f"{_SCREENED_PROMPT}\n"
    f"{_SCREENED_REVIEW}\n"
    "- [ ] R1. Fix plan written & converged (parity + architecture gates PASS)\n"
    "- [ ] R2. Fix plan + source review committed\n"
    "## Fixing\n"
    "- [ ] R3. All fix-plan findings implemented (fix-plan index all [x])\n"
    "- [-] RU. UI-test plan updated for the fixes"
    " (augment committed, nothing to add, or no_ui)\n"
    "- [-] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)\n"
    "- [ ] RG. Run gates passed"
    " (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)\n"
    "- [-] R5d. Docs phase resolved"
    " (docs committed, nothing to write, or failed with the cause logged)\n"
    "- [ ] R5s. Post-user-review statistics resolved"
    " (committed & pushed, or none written with the cause logged)\n"
    "- [ ] R5o. Improvement observations resolved"
    " (committed & pushed, none to write, or failed with the cause logged)\n"
    "- [ ] R5c. Clarification digest resolved"
    " (committed & pushed, nothing to digest, or failed with the cause logged)\n"
    "- [ ] R5. Round complete (completion check passed; the Done summary follows)\n"
)

# Both older ledgers hold one screened line twice.
_OLD_TASK_LEDGER = (
    "# Flow progress — feat_x   (engine: task)\n"
    "\n"
    "## Run mode\n"
    "- phases: parity=true, qa=true, docs=true\n"
    "- remote-skipped: qa\n"
    "\n"
    "## Planning\n"
    "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    f"{_SCREENED_PROMPT}\n"
    f"{_SCREENED_REVIEW}\n"
    f"{_SCREENED_PROMPT}\n"
    "- [x] P1. Task plan converged\n"
)
_OLD_ROUND_LEDGER = (
    "# Flow progress — feat_x   (engine: user_review, round 1)\n"
    "\n"
    "## Run mode\n"
    "- phases: parity=true, qa=true, docs=true\n"
    "- remote-skipped: qa\n"
    "\n"
    "## Fix planning\n"
    "- [x] R0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    f"{_SCREENED_PROMPT}\n"
    f"{_SCREENED_REVIEW}\n"
    f"{_SCREENED_PROMPT}\n"
    "- [x] R1. Fix plan written & converged\n"
)
_ROUND_1_REVIEW = ("feat_x_review.md",)
_ROUND_2_REVIEWS = ("feat_x_review.md", "feat_x_review_2.md")


def _plant_ledger(root: Path, text: str) -> Path:
    ledger = root / _LEDGER_REL
    ledger.parent.mkdir(parents=True)
    ledger.write_bytes(text.encode("utf-8"))
    return ledger


def _plant_reviews(root: Path, names: tuple[str, ...]) -> None:
    directory = root / _STATE_DIR / "user_reviews"
    directory.mkdir(parents=True)
    for name in names:
        (directory / name).write_text("1. An observation\n", encoding="utf-8")


def _write_round(root: Path) -> bool:
    return write_round_ledger(
        root, _STATE_DIR, _BRANCH, phases=_ALL_OFF, remote_skipped=(), digest=_DIGEST
    )


def _engine_block(engine_label: str) -> str:
    lines = _LEDGER_DOC.read_text(encoding="utf-8").split("\n")
    section = next(i for i, line in enumerate(lines) if line.startswith("### 1.3 Templates"))
    label = next(i for i in range(section, len(lines)) if lines[i].startswith(engine_label))
    start = next(i for i in range(label, len(lines)) if lines[i] == "```markdown") + 1
    end = next(i for i in range(start, len(lines)) if lines[i] == "```")
    return "\n".join(lines[start:end]) + "\n"


def _marks(text: str) -> dict[str, str]:
    found = (_ENTRY.match(line) for line in text.split("\n"))
    return {match.group(2): match.group(1) for match in found if match}


def test_the_task_template_file_is_the_section_1_3_task_engine_block() -> None:
    assert _TEMPLATE_FILE.read_bytes().decode("utf-8") == _engine_block("**Task engine**")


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


def test_the_user_review_template_is_the_section_1_3_user_review_block() -> None:
    expected = _engine_block("**User-review engine**")
    assert _USER_REVIEW_TEMPLATE_FILE.read_bytes().decode("utf-8") == expected
    assert ledger_template("user_review") == expected


@pytest.mark.parametrize(
    ("qa", "remote_skipped", "seeded"),
    [
        (False, (), ["RU", "R4", "R5d"]),
        (False, ("qa",), ["RU", "R4", "R5d"]),
        (True, ("qa",), ["R4", "R5d"]),
        (True, (), ["R5d"]),
    ],
)
def test_the_qa_switches_seed_a_round_ledger(
    qa: bool, remote_skipped: tuple[str, ...], seeded: list[str]
) -> None:
    rendered = render_ledger(
        "user_review",
        _BRANCH,
        phases={"parity": False, "qa": qa, "docs": False},
        remote_skipped=remote_skipped,
        digest=_DIGEST,
        round_number=1,
    )
    marks = _marks(rendered)
    assert list(marks) == [
        "R0",
        "R1",
        "R2",
        "R3",
        "RU",
        "R4",
        "RG",
        "R5d",
        "R5s",
        "R5o",
        "R5c",
        "R5",
    ]
    assert [entry for entry, mark in marks.items() if mark == "-"] == seeded


def test_docs_on_leaves_the_five_closing_round_entries_open_in_order() -> None:
    rendered = render_ledger(
        "user_review",
        _BRANCH,
        phases={"parity": False, "qa": False, "docs": True},
        remote_skipped=(),
        digest=_DIGEST,
        round_number=1,
    )
    assert list(_marks(rendered).items())[-5:] == [
        ("R5d", " "),
        ("R5s", " "),
        ("R5o", " "),
        ("R5c", " "),
        ("R5", " "),
    ]


def test_a_user_review_render_with_no_round_number_is_a_value_error() -> None:
    with pytest.raises(ValueError) as caught:
        render_ledger("user_review", _BRANCH, phases=_ALL_OFF, remote_skipped=(), digest=_DIGEST)
    assert str(caught.value) == "a user_review ledger needs a round number"


def test_write_round_ledger_writes_an_absent_ledger(tmp_path: Path) -> None:
    _plant_reviews(tmp_path, _ROUND_2_REVIEWS)
    assert _write_round(tmp_path) is True
    ledger = tmp_path / _LEDGER_REL
    assert ledger.read_text(encoding="utf-8") == _ROUND_2_LEDGER.replace(
        f"{_SCREENED_PROMPT}\n{_SCREENED_REVIEW}\n", ""
    )
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o644


@pytest.mark.parametrize("old", [_OLD_TASK_LEDGER, _OLD_ROUND_LEDGER], ids=["task", "older-round"])
def test_write_round_ledger_replaces_an_older_ledger_keeping_its_screened_lines(
    tmp_path: Path, old: str
) -> None:
    _plant_reviews(tmp_path, _ROUND_2_REVIEWS)
    ledger = _plant_ledger(tmp_path, old)
    assert _write_round(tmp_path) is True
    assert ledger.read_text(encoding="utf-8") == _ROUND_2_LEDGER
    assert [p.name for p in ledger.parent.iterdir()] == ["feat_x_progress.md"]


def test_write_round_ledger_leaves_the_active_round_byte_identical(tmp_path: Path) -> None:
    _plant_reviews(tmp_path, _ROUND_2_REVIEWS)
    ledger = _plant_ledger(tmp_path, _ROUND_2_LEDGER)
    written = write_round_ledger(
        tmp_path,
        _STATE_DIR,
        _BRANCH,
        phases={"parity": True, "qa": True, "docs": True},
        remote_skipped=("qa",),
        digest="sha256:" + "f" * 64,
    )
    assert written is False
    assert ledger.read_bytes() == _ROUND_2_LEDGER.encode("utf-8")


@pytest.mark.parametrize(
    ("reviews", "text", "cause"),
    [
        ((), _OLD_TASK_LEDGER, "no user-review file exists for branch 'feat_x'"),
        (
            _ROUND_1_REVIEW,
            "# Some other file\n",
            "{ledger}: the first line is not a flow-progress header",
        ),
        (
            _ROUND_1_REVIEW,
            _ROUND_2_LEDGER,
            "{ledger}: the ledger's round 2 is newer than the newest user-review file's, round 1",
        ),
    ],
    ids=["no-review-file", "unreadable-header", "newer-round"],
)
def test_write_round_ledger_refuses_and_leaves_the_bytes_alone(
    tmp_path: Path, reviews: tuple[str, ...], text: str, cause: str
) -> None:
    _plant_reviews(tmp_path, reviews)
    ledger = _plant_ledger(tmp_path, text)
    with pytest.raises(RecordError) as caught:
        _write_round(tmp_path)
    assert str(caught.value) == cause.format(ledger=ledger)
    assert ledger.read_bytes() == text.encode("utf-8")


@pytest.mark.parametrize(
    ("reviews", "text", "holds"),
    [
        (_ROUND_2_REVIEWS, _ROUND_2_LEDGER, True),
        (_ROUND_2_REVIEWS, _OLD_ROUND_LEDGER, False),
        (_ROUND_1_REVIEW, _ROUND_2_LEDGER, False),
        (_ROUND_1_REVIEW, _OLD_TASK_LEDGER, False),
        (_ROUND_1_REVIEW, "# Some other file\n", False),
        (_ROUND_1_REVIEW, None, False),
        ((), _ROUND_2_LEDGER, False),
    ],
    ids=["active", "older", "newer", "task", "unreadable-header", "no-ledger", "no-review-file"],
)
def test_holds_active_round_only_for_the_active_rounds_ledger(
    tmp_path: Path, reviews: tuple[str, ...], text: str | None, holds: bool
) -> None:
    _plant_reviews(tmp_path, reviews)
    if text is not None:
        _plant_ledger(tmp_path, text)
    assert holds_active_round(tmp_path, _STATE_DIR, _BRANCH) is holds
