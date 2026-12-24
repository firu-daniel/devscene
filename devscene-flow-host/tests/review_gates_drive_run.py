"""The rule this module exists to enforce: the suites that drive a user-review round's Run gates end
to end share one planted run, `fix_item_drive_run.py`'s with the round's fixes landed, the gate
launcher scripted and the round's test fix plan commit made as `unit-commit-lib.sh` makes it.

`ReviewGatesRun` is `FixItemRun` with `phases.qa` off, `init`'s ignore rule for the test-run log
directory's contents, and a round planted by `plant_round`: its
review, its fix plan with every entry `[x]`, and a ledger with `R0`–`R3` ticked, `RU` and `R4`
`[-]`, and `RG` and the round's closing entries open, `R5d` as `docs_mark` gives it, `R5o` as
`observations_mark` gives it, `R5c` as `digest_mark` gives it and `R5` as `complete_mark` gives it,
all committed, so a drive's first row to run is the round's Run gates. Its graph hash is over the
flows of `host/phases.py` → `SETUP_TABLES["user_review"]` then `PHASE_TABLES["user_review"]`, in
table order, so it is the one the drive computes and the graph-change gate does not park.
- `plant_round` with `test_fixes` also commits gate round `gate_round`'s test fix plan,
  `open_test_fix_plan`'s: Finding `K` is the `K`th title, open, Must Fix, in layer `app`, with
  `finding_<K>.md` beside the index.
- `gates` is the launcher's script, `fake_launcher.py`'s steps played across every drive of the
  run, in order; with none left the launcher refuses.
- `suite`, when given, is the script of the run copy's own `run-test-suite.sh`, `plant_suite`'s
  steps played the same way. It is committed in `bin`, the scripts directory the main checkout's
  configuration names, so an `in-session` launch starts it.
- `close_after_gates` commits every entry after `RG` resolved, `R5d` `[-]` as a run with
  `phases.docs` off has it and the others `[x]`, so a drive whose gates pass hands off `done` with
  no later row run.
- `gates_drive` runs one drive and returns its `GatesDrive`. Each of its arguments scripts one
  agent, as `fake_planning_agent.py`'s entries; `architecture-reviewer` with no entry left passes
  and saves its `review_<n>.md`. `implementer` and `layer-reviewer` are scripted as
  `fix_item_drive_run.py`'s round fixes script them: an implementer entry's `writes` edits a file
  and its `return` defaults to `implemented`, so an `already_passing` or `blocker` entry names its
  outcome and an `already_passing` one writes the finding's `## Already passing` section; a
  reviewer saves `review_<i>.md` in the item folder its prompt names and returns `PASS` with no
  entry left, or the entry's `FAIL`. `PD_GATE_POLL_SECS` and `PD_BACKOFF_SECS` are `0`.
- A `review_item` commit carries the body record `commit-on-branch.sh` adds, built by
  `ucl_record_cause` and `ucl_body_record` from the staged finding file.
- `GatesDrive.ledger` is each entry's mark in the ledger on disk once the drive ended;
  `GatesDrive.pairs` is every file under the clarification folder, text by path;
  `GatesDrive.launches`, `GatesDrive.suite_runs` and `GatesDrive.pushes` are the launcher's and
  the suite's argv lines and the push script's record lines this drive added.
- The wrapper also takes `--unit review_plan_file --plan <index> [--extra <dir>]`: it stages the
  index, the folder beside it and `--extra`, each skipped when neither on disk nor tracked, under
  `ucl_review_kind_subject`'s subject, and exits `3` when nothing is staged.
- `done_summary_figures` is the Run gates bullet's `N` and `X` for gate key `review_<n>`, counted
  off the tree as `plugin/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done
  summary` counts them: 1 plus the round's indices with no `[ ]` entry, and the `[x]` entries
  across those indices.

Deliberately not covered:
- A test fix plan pending an answer in `done_summary_figures`: the summary is written after `RG`
  is ticked, when no plan is pending.
- The wrapper's `--flip` and `--push` on `review_plan_file`: the round's plan commit passes neither.
- The real wrapper's link check on the staged finding file before it reads the cause.
"""

import hashlib
import re
import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

import fake_launcher
from devscene_flow_host.host.phases import PHASE_TABLES, SETUP_TABLES
from drive_scripts import drive_record, run_digest
from fake_launcher import LauncherStep
from fix_item_drive_run import Fix, FixItemRun, plan_files
from fix_plan_drive_run import LEDGER, PAIRS, Commit, Cut, Session

TEST_FIX_WRITER: Final = "test-fix-plan-writer"
PLANS: Final = "state/test_fix_plans"
LOGS: Final = "state/test_run_logs/feat_x"
_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_ROUND_FLOWS: Final = tuple(
    phase.flow for phase in SETUP_TABLES["user_review"] + PHASE_TABLES["user_review"]
)
_LANDED: Final = Fix(1, "Centre the button")
# `init`'s contents rule for the test-run log directory (`cli/src/generators/repoRoot.ts` →
# `CONTENTS_IGNORED_DIRS`), which `fix_item_drive_run.py`'s rules leave out.
_LOGS_IGNORED: Final = "state/test_run_logs/*\n"
# The scripted suite's own record, which no commit or restore may touch.
_SUITE_RECORD_IGNORED: Final = "scripts/.fake_suite/\n"
_AFTER_GATES: Final = {"R5d": "-", "R5s": "x", "R5o": "x", "R5c": "x", "R5": "x"}
_OPEN_ENTRY: Final = re.compile(r"^[0-9]+\. \[ \]", re.MULTILINE)
_DONE_ENTRY: Final = re.compile(r"^[0-9]+\. \[x\]", re.MULTILINE)
_LEDGER_TEXT: Final = (
    "# Flow progress — feat_x   (engine: user_review, round {number})\n"
    "\n"
    "## Run mode\n"
    "- phases: parity=false, qa=false, docs=false\n"
    "- remote-skipped: none\n"
    "- graph-hash: {digest}\n"
    "\n"
    "## Fix planning\n"
    "- [x] R0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    "  - screened: {review} sha256={sha}\n"
    "- [x] R1. Fix plan written & converged (parity + architecture gates PASS)\n"
    "- [x] R2. Fix plan + source review committed\n"
    "## Fixing\n"
    "- [x] R3. All fix-plan findings implemented (fix-plan index all [x])\n"
    "- [-] RU. UI-test plan updated for the fixes\n"
    "- [-] R4. QA passed\n"
    "- [ ] RG. Run gates passed\n"
    "- [{docs}] R5d. Docs phase resolved\n"
    "- [ ] R5s. Post-user-review statistics resolved\n"
    "- [{observations}] R5o. Improvement observations resolved\n"
    "- [{digest_mark}] R5c. Clarification digest resolved\n"
    "- [{complete_mark}] R5. Round complete\n"
)

# Called as `--repo <copy> --unit review_plan_file --plan <index> [--extra <dir>]`.
_PLAN_WRAPPER: Final = (
    f". {shlex.quote(str(_SCRIPTS / 'lib' / 'unit-commit-lib.sh'))}\n"
    'refuse() { echo "error: $1"; exit 1; }\n'
    'repo="$2"; shift 4\n'
    'plan=""; extra=""\n'
    'while [ "$#" -gt 0 ]; do\n'
    '  case "$1" in\n'
    '    --plan) plan="$2" ;;\n'
    '    --extra) extra="$2" ;;\n'
    '    *) refuse "unexpected argument $1" ;;\n'
    "  esac\n"
    "  shift 2\n"
    "done\n"
    'cd "$repo" || exit 1\n'
    'ucl_review_kind_subject feat_x || refuse "no subject"\n'
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    'for path in "$plan" "${plan%.md}/" "$extra"; do\n'
    '  [ -n "$path" ] || continue\n'
    '  if [ -e "$path" ] || [ -n "$(g ls-files -- "$path")" ]; then\n'
    '    g add -A -- "$path" || refuse "git add failed"\n'
    "  fi\n"
    "done\n"
    'if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi\n'
    'files="$(g diff --cached --name-only | grep -c .)"\n'
    'g commit -q -m "$UCL_SUBJECT" >&2 || refuse "git commit failed"\n'
    'sha="$(g rev-parse HEAD)"\n'
    f'questions="$(find {PAIRS} -name "question_*.md" 2>/dev/null | grep -c .)"\n'
    'printf \'%s %s\\n\' "$sha" "$questions" >>"$commits_log"\n'
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$sha" "$UCL_SUBJECT"\n'
    "printf 'files_committed: %s\\n' \"$files\"\n"
    "printf 'plan_flipped: none\\nledger_flipped: none\\npushed: no\\n'\n"
)

# `fix_item_drive_run.py`'s `review_item` commit, given the body record `commit-on-branch.sh` adds:
# each anchor, then what replaces it.
_BODY_RECORD: Final = (
    ('label="$UCL_LABEL"\n', 'label="$UCL_LABEL"; token="$UCL_TOKEN"\n'),
    (
        'g commit -q -m "$subject" >&2',
        'disp=""; ap=""; body=""\n'
        'if [ -f "$detail" ] && tr "\\0" "\\n" <"$UCL_STAGE_FILE"'
        ' | grep -qxF -- "$detail"; then\n'
        '  if ucl_record_cause "$detail" Disposition "$detail"; then disp="$UCL_OUT"\n'
        '  elif ucl_record_cause "$detail" "Already passing" "$detail"; then\n'
        '    ap="$UCL_OUT"\n'
        "  fi\n"
        "fi\n"
        'if ucl_body_record "$token" "$disp" "$ap" "$UCL_WORK_COUNT" "$UCL_INDEX_ONLY_SET"; then\n'
        '  body="$UCL_OUT"\n'
        "fi\n"
        'g commit -q -m "$subject" ${body:+-m "$body"} >&2',
    ),
)
_TEST_FIX_LEAD: Final = "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"


@dataclass(frozen=True)
class GatesDrive:
    """`answer` is the exit status, stdout and stderr; `commits` is oldest first."""

    answer: tuple[int, str, str]
    sessions: tuple[Session, ...]
    commits: tuple[Commit, ...]
    ledger: Mapping[str, str]
    pairs: Mapping[str, str]
    launches: tuple[str, ...]
    suite_runs: tuple[str, ...]
    pushes: tuple[str, ...]

    def agents(self) -> list[str]:
        return [session.agent for session in self.sessions]

    def prompts(self, agent: str) -> list[str]:
        return [session.prompt for session in self.sessions if session.agent == agent]

    def subjects(self) -> list[str]:
        return [commit.subject for commit in self.commits]


class ReviewGatesRun(FixItemRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        gates: Sequence[LauncherStep],
        *,
        suite: Sequence[LauncherStep] | None = None,
    ) -> None:
        monkeypatch.setenv("PD_GATE_POLL_SECS", "0")
        super().__init__(tmp_path, monkeypatch)
        ignored = self.read(".gitignore") + _LOGS_IGNORED + _SUITE_RECORD_IGNORED
        self.write(".gitignore", ignored)
        self.commit(".gitignore")
        self._test_fix_writer: Sequence[Mapping[str, object]] = ()
        self._records = self._commits_log.parent
        bin_dir = self._main / "bin"
        config = (self._main / "devscene.config.json").read_text(encoding="utf-8")
        self._launches = fake_launcher.plant_launcher(
            self._main, self.copy, "state", "feat_x", gates
        )
        (self._main / "devscene.config.json").write_text(config, encoding="utf-8")
        launcher = fake_launcher.launcher_of(self._main)
        launcher.rename(bin_dir / launcher.name)
        self._suite_record: Path | None = None
        if suite is not None:
            self._suite_record = fake_launcher.plant_suite(self.copy, "state", "feat_x", suite)
            script = fake_launcher.suite_of(self.copy)
            planted = f"bin/{script.name}"
            (self.copy / "bin").mkdir()
            script.rename(self.copy / planted)
            self.commit(planted)
        wrapper = bin_dir / "commit-on-branch.sh"
        units = wrapper.rename(wrapper.with_name("commit-unit.sh"))
        unit_text = units.read_text(encoding="utf-8")
        for anchor, added in _BODY_RECORD:
            assert unit_text.count(anchor) == 1, f"fix_item_drive_run.py no longer has {anchor!r}"
            unit_text = unit_text.replace(anchor, added)
        units.write_text(unit_text, encoding="utf-8")
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            # `exec` keeps the driver the parent a kill is sent to.
            f'if [ "$3 $4" != "--unit review_plan_file" ]; then exec bash {shlex.quote(str(units))}'
            ' "$@"; fi\n'
            f"commits_log={shlex.quote(str(self._commits_log))}\n" + _PLAN_WRAPPER,
            encoding="utf-8",
        )
        wrapper.chmod(0o755)

    def plant_round(
        self,
        *fixes: Fix,
        number: int = 1,
        test_fixes: Sequence[str] = (),
        gate_round: int = 1,
        docs_mark: str = " ",
        observations_mark: str = " ",
        digest_mark: str = " ",
        complete_mark: str = " ",
    ) -> None:
        """Commits round `number` with its fixes landed; `fixes` is in plan order, `_LANDED`
        when none is given. `test_fixes` are the titles of an open test fix plan of gate round
        `gate_round`, as `open_test_fix_plan` writes it, committed with it. `docs_mark` is
        `R5d`'s mark, `observations_mark` `R5o`'s, `digest_mark` `R5c`'s and `complete_mark`
        `R5`'s."""
        suffix = "" if number == 1 else f"_{number}"
        review = f"state/user_reviews/feat_x_review{suffix}.md"
        text = f"1. An observation of round {number}\n"
        planted = {
            review: text,
            **{
                path: content.replace("[ ]", "[x]")
                for path, content in plan_files(*(fixes or (_LANDED,)), number=number).items()
            },
            LEDGER: _LEDGER_TEXT.format(
                number=number,
                docs=docs_mark,
                observations=observations_mark,
                digest_mark=digest_mark,
                complete_mark=complete_mark,
                digest=run_digest(_SCRIPTS / "flows", _ROUND_FLOWS),
                review=review,
                sha=hashlib.sha256(text.encode("utf-8")).hexdigest(),
            ),
            **(open_test_fix_plan(*test_fixes, number=number, j=gate_round) if test_fixes else {}),
        }
        for relative, content in planted.items():
            self.write(relative, content)
        self.commit(*planted)

    def launched(self) -> list[str]:
        return self._launches.read_text(encoding="utf-8").splitlines()

    def close_after_gates(self) -> None:
        text = self.read(LEDGER)
        for entry, mark in _AFTER_GATES.items():
            open_line = f"- [ ] {entry}."
            assert text.count(open_line) == 1, f"the planted ledger has no open {entry}"
            text = text.replace(open_line, f"- [{mark}] {entry}.")
        self.write(LEDGER, text)
        self.commit(LEDGER)

    def _suite_ran(self) -> list[str]:
        if self._suite_record is None:
            return []
        return self._suite_record.read_text(encoding="utf-8").splitlines()

    def gates_drive(
        self,
        *,
        test_fix_writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        implementer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
    ) -> GatesDrive:
        self._test_fix_writer = test_fix_writer
        launched = len(self.launched())
        suite_ran = len(self._suite_ran())
        pushed = len(self._pushes())
        drive = self.drive(architecture=architecture, implementer=implementer, reviewer=reviewer)
        ledger = self.read(LEDGER).splitlines()
        return GatesDrive(
            answer=drive.answer,
            sessions=drive.sessions,
            commits=drive.commits,
            ledger={line[6:].split(".")[0]: line[3] for line in ledger if line.startswith("- [")},
            pairs={path: text.decode("utf-8") for path, text in self.files(PAIRS).items()},
            launches=tuple(self.launched()[launched:]),
            suite_runs=tuple(self._suite_ran()[suite_ran:]),
            pushes=tuple(self._pushes()[pushed:]),
        )

    def done_summary_figures(self, number: int) -> tuple[int, int]:
        """`N` and `X` of the Run gates bullet for round `number`'s gate key."""
        complete = [
            text
            for path in sorted((self.copy / PLANS).glob(f"feat_x_review_{number}_round_*.md"))
            if not _OPEN_ENTRY.search(text := path.read_text(encoding="utf-8"))
        ]
        return 1 + len(complete), sum(len(_DONE_ENTRY.findall(text)) for text in complete)

    def _pushes(self) -> list[str]:
        return [line for line in drive_record(self._records) if line.startswith("push-branch.sh")]

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        scripted = {**returns, TEST_FIX_WRITER: list(self._test_fix_writer)}
        return super()._plant_cli(folder, calls_log, scripted, cut)


def open_test_fix_plan(*titles: str, number: int = 1, j: int = 1) -> dict[str, str]:
    """Gate round `j`'s test fix plan of round `number` and its finding files by path: Finding
    `K`, the `K`th title, open, Must Fix, in layer `app`."""
    index = f"{PLANS}/feat_x_review_{number}_round_{j}.md"
    entries = "".join(
        f"{k}. [ ] **Finding {k}** — {title} _(layer: app)_\n"
        for k, title in enumerate(titles, start=1)
    )
    headings = "".join(f"\n### {k}. {title}\n" for k, title in enumerate(titles, start=1))
    files = {index: f"{_TEST_FIX_LEAD}{entries}\n## Must Fix\n{headings}"}
    for k, title in enumerate(titles, start=1):
        files[f"{index.removesuffix('.md')}/finding_{k}.md"] = f"### {k}. {title}\n"
    return files


def returned(index: str, writes: Mapping[str, str], *, fixable: int) -> dict[str, object]:
    """A writer's `returned`, after writing `writes`."""
    return {
        "return": {
            "outcome": "returned",
            "fix_plan_file": index,
            "fix_plan_dir": index.removesuffix(".md") + "/",
            "fixable": fixable,
            "not_fixable": 0 if fixable else 1,
        },
        "writes": dict(writes),
    }
