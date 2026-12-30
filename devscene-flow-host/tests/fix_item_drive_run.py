"""The rule this module exists to enforce: the suites that drive a user-review round's fixes end to
end share one planted run, `fix_plan_drive_run.py`'s with a committed fix plan, whose fix commits
are real git commits with the tick, the severity, the subject and the stage set
`unit-commit-lib.sh` gives them.

`FixItemRun` is `FixPlanRun` with two layers, `APP` and `SERVER`, the ignore rules `init` writes for
a state directory, and a round planted by `plant_round`: its review, its fix plan and a ledger with
`R0`, `R1` and `R2` ticked and the round's closing entries open, all committed. Its graph hash is
over the flows of `host/phases.py` → `SETUP_TABLES["user_review"]` then
`PHASE_TABLES["user_review"]`, in table order, so it is the one the drive computes and the
graph-change gate does not park. `plan_files` is a round's fix plan by path, for a case
whose own drive writes it.
- `qa` turns `phases.qa` on, with the ledger a headless round then has: `RU` open and `R4` `[-]`.
- `drive` and `killed_drive` also script `layer-implementer` and `layer-reviewer`, as
  `fake_planning_agent.py`'s entries. An implementer entry with no `return` answers `implemented`;
  an implementer session with no entry left answers an outcome its schema lacks, so a case scripts
  every one. A reviewer with no entry left passes.
- `Drive.sessions` is in the order the sessions ended, so a fix's review follows its implementer.
- The wrapper takes `--unit review_item` too. With no entry of that id, or a `--prefix` the library
  refuses, it exits 1; with nothing changed and the entry ticked, 3; with `--require-work` and no
  work file, 5. None of them ticks.
- A fix's commit is named `review_item`, or `review_item <id>` for one fix. A refused one leaves the
  entry open. A killed one leaves it ticked on disk with nothing staged, as a `SIGKILL` between the
  real wrapper's tick and its commit does.
- `restore_for_real` makes the restore script, which otherwise changes nothing, return the tracked
  files outside the state directory to `HEAD` and remove the untracked ones there. With
  `job_checkout` it acts only when given `--job`, and otherwise only when not given it; any other
  call answers `restored: not a run copy`.

Deliberately not covered:
- The commit's body line, and the real wrapper's path, filter and branch checks: the `cli` suite's.
"""

import hashlib
import json
import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, Literal

import pytest

import fake_planning_agent
from devscene_flow_host.host.phases import PHASE_TABLES, SETUP_TABLES
from drive_scripts import RESTORE_SCRIPT, run_digest
from fix_plan_drive_run import LEDGER, PAIRS, Cut, Drive, FixPlanRun, Session

_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_ROUND_FLOWS: Final = tuple(
    phase.flow for phase in SETUP_TABLES["user_review"] + PHASE_TABLES["user_review"]
)

IMPLEMENTER: Final = "layer-implementer"
LAYER_REVIEWER: Final = "layer-reviewer"
APP: Final = "app"
SERVER: Final = "server"
_LAYERS: Final = (
    {"name": APP, "path": "src", "conventions": "docs/app.md"},
    {"name": SERVER, "path": "server", "conventions": "docs/server.md"},
)
_SEVERITIES: Final = ("Must Fix", "Should Fix", "Nice to Have")
_IGNORED: Final = (
    "state/.dispatch_counter\n"
    "state/.flow_walker_state\n"
    "state/STOP\n"
    "state/AUTONOMOUS_STOP\n"
    "state/PAUSE\n"
    "state/RESUME\n"
    "state/PAUSE_ACK\n"
    "state/PAUSE_PROGRESS.md\n"
    "state/clarifications/*\n"
)
_LEDGER_TEXT: Final = (
    "# Flow progress — feat_x   (engine: user_review, round {number})\n"
    "\n"
    "## Run mode\n"
    "- phases: parity=false, qa={qa}, docs=false\n"
    "- remote-skipped: {remote_skipped}\n"
    "- graph-hash: {digest}\n"
    "\n"
    "## Fix planning\n"
    "- [x] R0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    "  - screened: {review} sha256={sha}\n"
    "- [x] R1. Fix plan written & converged (parity + architecture gates PASS)\n"
    "- [x] R2. Fix plan + source review committed\n"
    "## Fixing\n"
    "- [ ] R3. All fix-plan findings implemented (fix-plan index all [x])\n"
    "- [{update}] RU. UI-test plan updated for the fixes\n"
    "- [-] R4. QA passed\n"
    "- [ ] RG. Run gates passed\n"
    "- [ ] R5d. Docs phase resolved\n"
    "- [ ] R5s. Post-user-review statistics resolved\n"
    "- [ ] R5o. Improvement observations resolved\n"
    "- [ ] R5c. Clarification digest resolved\n"
    "- [ ] R5. Round complete\n"
)

# Called as `--repo <copy> --unit review_item --plan <index> --id <K> [--findings <dir>]
# [--prefix <type>] [--require-work]`.
_UNIT_WRAPPER: Final = (
    f". {shlex.quote(str(_SCRIPTS / 'lib' / 'unit-commit-lib.sh'))}\n"
    'refuse() { echo "error: $1"; exit 1; }\n'
    '[ "$3 $4" = "--unit review_item" ] || refuse "unexpected call $3 $4"\n'
    'repo="$2"; shift 4\n'
    'plan=""; id=""; findings=""; prefix=""; require_work=no\n'
    'while [ "$#" -gt 0 ]; do\n'
    '  case "$1" in\n'
    "    --require-work) require_work=yes; shift; continue ;;\n"
    '    --plan) plan="$2" ;;\n'
    '    --id) id="$2" ;;\n'
    '    --findings) findings="${2%/}" ;;\n'
    '    --prefix) prefix="$2" ;;\n'
    '    *) refuse "unexpected argument $1" ;;\n'
    "  esac\n"
    "  shift 2\n"
    "done\n"
    'named() { [ -f "$1" ] || return 1; case "$(cat "$1")" in'
    ' review_item | "review_item $id") ;; *) return 1 ;; esac; }\n'
    'if named "$refuse_at"; then rm "$refuse_at"; refuse "this commit is refused"; fi\n'
    'cd "$repo" || exit 1\n'
    'ucl_entry_find "$plan" Finding "$id" || refuse "--id $id matched no entry in $plan"\n'
    'line="$UCL_ENTRY_LINE"; lineno="$UCL_ENTRY_LINENO"; state="$UCL_ENTRY_STATE"\n'
    'ucl_index_kind state "$plan" || refuse "--plan $plan is no readiness index"\n'
    'kind="$UCL_KIND"; folder="$UCL_FINDINGS_DIR"\n'
    'ucl_unit_label "$kind" "$id" || refuse "no label"\n'
    'label="$UCL_LABEL"\n'
    'ucl_severity "$plan" "$id"; severity="$UCL_OUT"\n'
    'ucl_unit_prefix "$kind" feat_x "$severity" "$prefix" || refuse "no commit type"\n'
    'type="$UCL_OUT"\n'
    'ucl_short_title "$line" || refuse "no title"\n'
    'ucl_subject "$type" "$label" "$UCL_OUT" || refuse "no subject"\n'
    'subject="$UCL_SUBJECT"\n'
    'ucl_detail_file "$kind" state feat_x "$id" "$plan" || refuse "no detail file"\n'
    'detail="$UCL_OUT"\n'
    "ucl_artifact observations state feat_x\n"
    'observations="${UCL_PATHS[0]}"\n'
    "ucl_artifact run-reports state feat_x\n"
    'reports="${UCL_PATHS[0]}"\n'
    'listing="$commits_log.listing"; UCL_STAGE_FILE="$commits_log.stage"\n'
    "{ git diff --name-status -z --no-renames HEAD && printf -- '--others\\0'"
    ' && git ls-files -z --others --exclude-standard; } >"$listing" || refuse "no listing"\n'
    'ucl_stage_set "$listing" "$plan" "$findings" "$detail" "$folder" "$observations" "$reports"'
    ' || refuse "no stage set"\n'
    'if [ "$state" = done ] && [ "$UCL_CHANGED_COUNT" -eq 0 ]; then\n'
    '  echo "error: nothing to commit"; exit 3\n'
    "fi\n"
    'if [ "$require_work" = yes ] && [ "$UCL_WORK_COUNT" -eq 0 ]; then\n'
    '  echo "error: --require-work: no work file in the stage set — $UCL_INDEX_ONLY_SET was the'
    ' whole diff"; exit 5\n'
    "fi\n"
    'flipped="already-[x]: $line — not flipped by this call"\n'
    'if [ "$state" = open ]; then\n'
    '  ucl_tick "$plan" "$lineno" || refuse "no tick of $id"\n'
    '  flipped="${line/\\[ \\]/[x]}"\n'
    "fi\n"
    'if named "$kill_at"; then rm "$kill_at"; kill -9 "$PPID"; exit 1; fi\n'
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    "while IFS= read -r -d '' path; do\n"
    '  if [ -e "$path" ] || [ -n "$(g ls-files -- "$path")" ]; then\n'
    '    g add -A -- "$path" || refuse "git add failed"\n'
    "  fi\n"
    'done <"$UCL_STAGE_FILE"\n'
    'files="$(g diff --cached --name-only | grep -c .)"\n'
    'g commit -q -m "$subject" >&2 || refuse "git commit failed"\n'
    'sha="$(g rev-parse HEAD)"\n'
    f'questions="$(find {PAIRS} -name "question_*.md" 2>/dev/null | grep -c .)"\n'
    'printf \'%s %s\\n\' "$sha" "$questions" >>"$commits_log"\n'
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$sha" "$subject"\n'
    'printf \'files_committed: %s\\nplan_flipped: %s\\n\' "$files" "$flipped"\n'
    "printf 'ledger_flipped: none\\npushed: no\\n'\n"
)

_RESTORE: Final = (
    'asked=no; if [ "$1" = --job ]; then asked=yes; shift; fi\n'
    '[ "$asked" = "$job_checkout" ] || { echo "restored: not a run copy"; exit 0; }\n'
    'cd "$1" || exit 1\n'
    "outside=(-- . ':(exclude)state')\n"
    'tracked="$(git diff --name-only --no-renames HEAD "${outside[@]}" | grep -c .)"\n'
    'untracked="$(git ls-files --others --exclude-standard "${outside[@]}" | grep -c .)"\n'
    'git restore --source=HEAD --staged --worktree "${outside[@]}" || exit 3\n'
    'git ls-files -z --others --exclude-standard "${outside[@]}" | xargs -0 rm -f || exit 3\n'
    'if [ "$tracked" -eq 0 ] && [ "$untracked" -eq 0 ]; then echo "restored: none"; exit 0; fi\n'
    'echo "restored: $tracked tracked, $untracked untracked"\n'
)


@dataclass(frozen=True)
class Fix:
    """`commit_type` is the finding file's `**Commit type:**`, `None` for no such line."""

    number: int
    title: str
    severity: Literal["Must Fix", "Should Fix", "Nice to Have"] = "Must Fix"
    layers: tuple[str, ...] = (APP,)
    commit_type: Literal["refactor", "chore"] | None = None


class FixItemRun(FixPlanRun):
    def __init__(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *fixes: Fix, qa: bool = False
    ) -> None:
        super().__init__(tmp_path, monkeypatch)
        self._qa = qa
        self._implementer: Sequence[Mapping[str, object]] = ()
        self._reviewer: Sequence[Mapping[str, object]] = ()
        for root in (self.copy, self._main):
            path = root / "devscene.config.json"
            config = json.loads(path.read_text(encoding="utf-8"))
            phases = {**config["phases"], "qa": qa}
            planted = {**config, "phases": phases, "layers": _LAYERS}
            path.write_text(json.dumps(planted), encoding="utf-8")
        self.write(".gitignore", _IGNORED)
        self.commit("devscene.config.json", ".gitignore")
        wrapper = self._main / "bin" / "commit-on-branch.sh"
        artifacts = wrapper.rename(wrapper.with_name("commit-artifact.sh"))
        settings = "".join(
            f"{name}={shlex.quote(str(path))}\n"
            for name, path in (
                ("commits_log", self._commits_log),
                ("kill_at", self._kill_at),
                ("refuse_at", self._refuse_at),
            )
        )
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            # `exec` keeps the driver the parent a kill is sent to.
            f'if [ "$3" = --artifact ]; then exec bash {shlex.quote(str(artifacts))} "$@"; fi\n'
            + settings
            + _UNIT_WRAPPER,
            encoding="utf-8",
        )
        wrapper.chmod(0o755)
        self.plant_round(*fixes)

    def plant_round(self, *fixes: Fix, number: int = 1) -> None:
        """Commits round `number` as its fix planning leaves it; `fixes` is in plan order."""
        suffix = "" if number == 1 else f"_{number}"
        review = f"state/user_reviews/feat_x_review{suffix}.md"
        text = f"1. An observation of round {number}\n"
        planted = {
            review: text,
            **plan_files(*fixes, number=number),
            LEDGER: _LEDGER_TEXT.format(
                number=number,
                qa="true" if self._qa else "false",
                remote_skipped="qa" if self._qa else "none",
                update=" " if self._qa else "-",
                digest=run_digest(_SCRIPTS / "flows", _ROUND_FLOWS),
                review=review,
                sha=hashlib.sha256(text.encode("utf-8")).hexdigest(),
            ),
        }
        for relative, content in planted.items():
            self.write(relative, content)
        self.commit(*planted)

    def restore_for_real(self, *, job_checkout: bool = False) -> None:
        script = self._main / "bin" / RESTORE_SCRIPT
        setting = f"job_checkout={'yes' if job_checkout else 'no'}\n"
        script.write_text(f"#!/usr/bin/env bash\n{setting}{_RESTORE}", encoding="utf-8")
        script.chmod(0o755)

    def drive(
        self,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        parity: Sequence[Mapping[str, object]] = (),
        refusing: str | None = None,
        implementer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
    ) -> Drive:
        self._implementer, self._reviewer = implementer, reviewer
        drive = super().drive(
            writer=writer, architecture=architecture, parity=parity, refusing=refusing
        )
        return replace(drive, sessions=self._sessions_in_order())

    def killed_drive(
        self,
        at: Cut | str,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        parity: Sequence[Mapping[str, object]] = (),
        implementer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
    ) -> Drive:
        self._implementer, self._reviewer = implementer, reviewer
        drive = super().killed_drive(at, writer=writer, architecture=architecture, parity=parity)
        return replace(drive, sessions=self._sessions_in_order())

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        implementer = [{"return": {"outcome": "implemented"}, **each} for each in self._implementer]
        scripted = {**returns, IMPLEMENTER: implementer, LAYER_REVIEWER: list(self._reviewer)}
        return super()._plant_cli(folder, calls_log, scripted, cut)

    def _sessions_in_order(self) -> tuple[Session, ...]:
        calls = fake_planning_agent.read_calls(self._agent / str(self._drives) / "calls.jsonl")
        return tuple(Session(str(call["agent"]), str(call["prompt"])) for call in calls)


def plan_files(*fixes: Fix, number: int = 1) -> dict[str, str]:
    """Round `number`'s plan index and finding files by path; `fixes` is in plan order."""
    folder = "feat_x_fix_plan" if number == 1 else f"feat_x_fix_plan_{number}"
    files = {f"state/user_reviews/{folder}.md": _index_text(fixes, folder)}
    for fix in fixes:
        files[f"state/user_reviews/{folder}/finding_{fix.number}.md"] = _finding_text(fix)
    return files


def _index_text(fixes: Sequence[Fix], folder: str) -> str:
    text = "# User-review fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
    for place, fix in enumerate(fixes, start=1):
        layers = ", ".join(fix.layers)
        text += f"{place}. [ ] **Finding {fix.number}** — {fix.title}. _(layer: {layers})_\n"
    if not fixes:
        text += "No findings.\n"
    for severity in _SEVERITIES:
        text += f"\n## {severity}\n"
        for fix in fixes:
            if fix.severity == severity:
                name = f"finding_{fix.number}.md"
                text += f"\n### {fix.number}. {fix.title}\n→ [{name}]({folder}/{name})\n"
    return text


def _finding_text(fix: Fix) -> str:
    stated = "" if fix.commit_type is None else f"**Commit type:** {fix.commit_type}\n"
    return f"### {fix.number}. {fix.title}\n\n`src/a.py`\n{stated}\nThe whole fix.\n"
