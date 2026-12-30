"""The rule this module exists to enforce: the suites that compare a user-review round's start, fix
planning, fixes, UI-test plan update, gates, documentation phase, statistics, observations,
clarification digest and completion on the two routes, and those that drive its interactive tests in
a terminal, share one planted round, whose `outcome_of` reads alike wherever it was planted. An
agent launched more often than scripted, or a call the planted wrapper or summary script does not
take, fails its case.

`RoundPlanningRun` is `fix_plan_drive_run.py`'s planted run, with its commit wrapper, the real
graphs, the real `plugin/` and the real screen script. It differs in this:
- Its one planted commit also holds the ignore file for the run's own state. `main` stands at it,
  since the closing observations read the commits since `main`. With `qa` the configuration has
  `phases.qa` on. A headless drive is then told that `qa` is remote-skipped, as the watcher tells
  it.
- With `docs`, `phases.docs` is on and `docs.root` is `docs`. The one commit then holds
  `docs_drive_run.py`'s `BASE_DOCUMENTS` too, and with `index` its `BASE_INDEX`, and the branch's
  next commit changes the files `changed` names. Without a name the round needs no survey. A ledger
  planted for a round at work then records `docs=true` with `R5d` open.
- `script` gives the agents their answers, which every later `drive_headless` goes on taking in
  order. The screen's reviewer finds every file safe.
- Inside `stops_after` the wrapper writes the `STOP` file once the commit that ticks an entry
  landed, so a drive of either route ends before the step after it. Without an entry given that is
  before the gates: with `qa` after `RU`, ticked by the plan's own commit or alone, and without it
  after `R3`. The file is gone once `stops_after` ends. Outside it the wrapper writes no such file,
  and a drive that finds the entry ticked at `HEAD` is not stopped. `stops_before_gates` is the same
  for a typed drive, but stops it after the tick of `R4` where the round has its interactive tests
  open. `assert_ended_before_gates` holds for either stop.
- `drive_headless` runs `devscene-run-driver --engine user_review` once in this process, inside
  `stops_after`: up to the gates, with `until="RG"` to the tick of `RG`, or with `docs` and
  `until="R5d"` to the commit that resolves `R5d`, the target list's own when that ticks it. With
  `until="R5s"`, `until="R5o"` or `until="R5c"` it is the commit of the statistics, of the
  observations or of the digest, or the entry's own tick when that is made alone. With `until="R5"`
  nothing stops it and it goes on to the round's end. The pairs on the drive's `consumed:` line are
  then archived, as the watcher does.
- A typed drive with nothing to stop it goes through the interactive tests, the gates, with `docs`
  the documentation phase, and the four closing steps to the round's end. Inside `stops_after` it
  ends once the entry given is committed: with `RG` before the documentation phase, and with `R5d`,
  which is open with `docs` alone, before the statistics.
- `with_ui_tests` commits `fake_interactive_tests.py`'s plan, one open test per title, and the
  configuration with that module's dev server in it. The server is gone when its block ends. Inside
  the block a typed call waits up to `_SERVER_CALL_SECONDS` for a server or a gate round, so no
  `wait` comes of a server that is slow to start. `task_planning_run.py`'s `answers_in_a_terminal`
  takes the answers of `UI_TESTER`, which no headless drive starts, as `tests`. A round with `qa`
  that is planted without a plan has none, so a typed drive ticks `R4` at once.
- When the push of the commit that ticks that entry is held, the drive is not ended there, so that
  it asks for the push. It ends once the screened answer's commit landed. `stop_at_the_answer` asks
  for that same end after any other question.
- `gates` gives the run copy's gate script the rounds it plays from here on, `ends`, `runs_on` or
  `refuse` of `fake_launcher.py`, and the main checkout's launcher the steps it plays before it
  answers `in-session`. Both are there from the start with nothing scripted, and a round nobody
  scripted is refused, so a drive that reaches the gates is asked about it. `finish_round` ends a
  round that runs on, and `starts` is the label of each round started. Git ignores the gate script
  and its lane.
- A poll of a gate round takes no time, and outside `with_ui_tests` a typed call ends at the first
  one that finds the round running.
- `resolve_closing_steps` commits `R5s`, `R5o`, `R5c` and `R5` ticked, so that a typed drive with
  nothing left to do before them ends by itself.
- `notes_tests` appends one note to the round's notes file, as a session of an earlier version did.
  Git ignores the file.
- The headless log is where the watcher puts it, under the main checkout's `state/autonomous_logs`,
  so each route finds the observations the other left.
- `started` is every session in launch order, the screen's included; a stand-in that plays the
  agents adds its own.
- `head` is the id of the run copy's `HEAD`, and `commits_since` the subject and files of each
  commit after a given one. It fails when the run asked for a commit the case had refused.
- `outcome_of` and `assert_same_outcome` are `task_planning_run.py`'s. A commit that holds the
  improvement observations, the one that ticks `R5o` included, is in `observations` alone.
- `writes_round_plan` is the writer's draft `n`, `0` the first one, `gate` a reviewer's answer.
  Either takes the round's `number`. A default plan lists its findings `[x]`, so `R3` is ticked with
  no implementer. With `fixes`, `fix_item_drive_run.py`'s `Fix`es, the plan lists those, open, each
  under its severity.
- With `layers` the configuration has the layers `app`, `server` and the catch-all `general`, which
  an open fix needs. `layer-implementer`, whose answer is `task_planning_run.py`'s `implements`, and
  `layer-reviewer`, whose answer is `reviews_fix`, are scripted as the planning's agents are.
- `ui-tests-plan-writer` is scripted the same way. `updates_ui_tests` is its answer with the plan
  files it changed, or with none when there is nothing to add, `finds_no_ui` its `no_ui`, and
  `asks_about_ui_tests` its questions, with or without an edit before them. A blocker is
  `task_planning_run.py`'s `blocks`.
- `plant_planned` commits a round whose planning is over: its review, its plan with `fixes` open,
  the gates' files and a ledger at `R3` with the graphs' own hash. With `phases.qa` on, that ledger
  is a headless round's, or with `typed` a session's. With a `prompt`, that text is the task prompt,
  committed and screened too.
- `plant_fixed` commits a round whose fixes are done: the files of `plant_planned`, with every
  finding `[x]` and `R3` ticked too, and `ui_tests`, the branch's UI-test plan by path. No fix's
  work or review is in it. Its ledger is a headless round's or a session's as `plant_planned`'s is.
  With a `number` above 1 it is that round's, and the first round's review and plan are there too.
- `plant_updated` commits the files of `plant_fixed` with every entry up to `R4` resolved, so that
  the first thing a drive starts is a gate round. With `phases.qa` on, `RU` is ticked, and `R4` is
  ticked with `typed` and skipped without; with it off both are skipped.
- `plant_gated` commits the files of `plant_updated` with `RG` ticked too, so that with `docs` the
  first agent out is the survey's. The target list first gets `sections`, in order, such as a task
  run's and an earlier round's. Each is a commit of its own, whose `surveyed` commit is the one
  before it and after which the `changed` files change again, so with a name in `changed` a survey
  is needed whatever the sections are. `surveyed` is those commits' ids in that order.
- `plant_documented` commits the files of `plant_gated` with `R5d` resolved too, ticked with `docs`
  and skipped without, so that the first agent out is the statistics writer. The commit also holds
  a statistics file, by default the one a task run left, or with `statistics=None` none. The target
  list has no section of the round itself.
- `plant_observed` commits the files of `plant_documented` with `R5s` and `R5o` ticked too, so that
  the first step is the digest and no agent goes out. The commit holds no observations file, and an
  earlier `digest` or `summary` when given. `clarifications` is the text of question and answer
  files by path under the branch's folder, as `question_2.md` or `answered/question_1.md`. Git
  ignores them, and the ledger has each answer as screened.
- `statistics-plan-writer` is scripted as the other agents are. `updates_statistics` is its answer
  that it wrote the file after the round, and `task_planning_run.py`'s `writes_no_statistics` its
  `not_written`.
- `docs-writer` and `docs-reviewer` are scripted as the other agents are. Their answers are
  `task_planning_run.py`'s: `surveys_documents`, `surveys_nothing`, `writes_document`,
  `reviews_document`, `finds_docs_off` and `blocks`.
- `test-fix-plan-writer` is scripted as the other agents are, and `architecture-reviewer` reviews
  its plan. `task_planning_run.py`'s `writes_fix_plan` and `checks_fix_plan` are their answers,
  given the `gate_key` of the round. A test fix's implementer answers by `implements`, and its
  `layer-reviewer` by `reviews_test_fix`.
- The fix of an interactive test's finding, which needs `layers`, is implemented and reviewed as
  `terminal_docs_run.py` states. `reviews_test_round_fix` is a scripted answer of its reviewer.
- `checks` are end-of-run checks, configured and scripted in the main checkout alone, so with
  `main_checkout` in the one checkout there is, committed with the rest. A headless drive runs them
  at the round's end, so one with `until="R5"` does.
- `await_push_of_a_workflow` commits a workflow file that `origin/feat_x` lacks, without which the
  flow host asks for no push by hand.
- An artifact's commit leaves a file staged before the call out, as the real wrapper's does.
- `docs-targets` takes records under the state directory as `--path`, and `docs-document` the
  document and then such records. A document that is no regular file is refused, and its subject is
  `ucl_document_subject`'s, `update` when `HEAD` has the document.
- `statistics-update` is taken with the tick of `R5s`, and `observations` with that of `R5o` or with
  none. `clarification-digest` is taken with the tick of `R5c` alone, and `run-summary` with that of
  `R5` alone. None of the four takes a `--path`, and a task run's `statistics` is refused.
- `end-of-run-fixes` takes at least one `--path` and no tick, and commits those paths alone, a
  deleted file as deleted.
- The main checkout's `run-summary.sh` takes `write-round feat_x` alone and runs this checkout's
  `devscene_run_report.commands.run_summary` in a process of its own, so the section is the one a
  round gets. Any other call exits `1` and fails its case. While `fail_summary_script` holds, it
  exits `2` and changes nothing.
- For `--unit review_item` the wrapper commits every change but those `--leave-out` lists, the
  observations and the run reports, deletions included, with the subject, the body record and the
  tick of the real `unit-commit-lib.sh`. It leaves a file staged before the call out of the commit.
  With nothing changed and the finding ticked it answers exit `3`, and with `--require-work` and no
  work file exit `5`, with nothing ticked. It takes a fix plan's index, the merged list of a failed
  test round, or a round's test fix plan's and no task run's.
- For `--unit review_plan_file` it commits what changed of a round's test fix plan's index or of
  such a merged list, its findings folder and the `--extra` folder, less what `--leave-out` lists.
- For `--unit ui_test_pass` it ticks the test and commits the UI-test index and the `--extra` file,
  which must be there, and nothing else.
- After `restore_at_start` the restore script, which otherwise changes nothing, puts every file
  outside the state directory back to `HEAD` and removes the untracked ones there.
- `plant_finished_task` and `plant_finished_round` commit what a finished run leaves, with an older
  graphs' hash in its ledger, and put its saved walks beside it, each at its graph's own end. With
  `typed` it is what a session leaves: a round has no walk after the fixes', or with `qa` after the
  update's, and with `qa` the tests are ticked and not skipped. Either returns the texts it
  committed by path.
- With `main_checkout`, `copy` is the main checkout too: one checkout, its scripts committed with
  the configuration.
- `walks` is every saved walk of the branch by its flow.
- `kill_at_commit` makes the `nth` call of the wrapper for one artifact kind or one finding's
  number, counted from then on, end the process that made it with `SIGKILL`, once: before anything
  is ticked or staged, with `ticked` once a finding's or a passed test's tick, or that of a commit
  of `TICKING_COMMITS`, is made and nothing staged, or right after the commit landed. The kind
  `ledger-flip-<entry>` is that entry's own `ledger-flip` alone, and `ui-test-plan-RU` the
  `ui-test-plan` commit that ticks `RU`. `statistics-update-R5s`, `observations-R5o`,
  `clarification-digest-R5c` and `run-summary-R5` are the commits of those four steps, and
  `observations` is any commit of that file.
  `GateCommit` names the commit of a gate round's test fix plan, or with a number that of a fix.
  `UiPass` names that of a passed interactive test, `UiFindings` that of a failed test round's list,
  or with a number that of a fix, and `ledger-flip-R4` that of the tests' tick.
  `docs-document-<path>` is that document's commit. `docs-targets-<n>` is the `n`th commit of the
  target list, counted by its subject over the branch, which a planted section's commit lacks:
  `docs-targets-1` the survey's, a later one a skipped target's.
- `kill_at_push_after`, `refuse_commit_of`, `hold_push_after` and `lose_branch_after` name a commit
  as `kill_at_commit` does. An artifact's commit is pushed by the wrapper itself, a finding's by the
  push script.
- `kill_at_push_after` ends the process that asks for the first push after that landed commit the
  same way, with nothing pushed.
- `refuse_commit_of` makes the wrapper refuse that commit, with nothing staged and nothing ticked by
  the wrapper, until `take_commits` or, given `times`, for that many calls; such a refusal is none
  `assert_no_refused_commit` finds. Several commits can be refused in one run.
- `answer_instead` changes one text in what the wrapper answers for the next landed commit whose
  arguments hold `call`, such as the number of files or how the push went. The commit is made.
- `hold_push_after` and `lose_branch_after` make every push from that landed commit on answer that
  it was held for a workflow file, or that the remote deleted the branch, until `take_pushes`. After
  a finding's commit that is every push of the push script alone: the wrapper's own still land.
- `hold_pushes` does that to the push script's pushes at once.
- `log` is what the headless drives narrated.
- `drive_until_killed` runs the driver as a process of its own, which must die of `SIGKILL`: at the
  commit `kill_at_commit` named, or at `cut`, the `call`-th session of an agent, the screen's
  reviewer included. That session is in `started`, and no `STOP` file is written.
- `RecordedGit` puts a `git` first on `PATH` that records every command, the case's own and the
  scripts' included, from when it is built or `forget` was last called.
  `assert_puts_no_file_back` fails on one that puts a file back or sets it aside. After `kill_once`
  the first command that finds a text in a file ends the process that ran it with `SIGKILL`.

Deliberately not covered:
- What each route prints or logs on the way.
- A ref lock, after which a closing step calls the wrapper once more with no tick: the planted
  wrapper never answers one, and refuses that call for the digest and the summary.
- A gate round's process, which a halt would end: a round that runs on is files alone.
- What the real commit wrapper refuses: the `cli` suite's.
- A process table: `with_ui_tests` plants none, so where `ps` is refused a dev server outlives its
  test round until the block ends, and the run notes that it could not be checked.
"""

import contextlib
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest
from graphscene import End, WalkState

import fake_interactive_tests
import fake_launcher
from devscene_flow_host.host.ledger_creation import render_ledger
from devscene_flow_host.host.phases import (
    FIX_ITEMS_PHASE,
    PHASE_TABLES,
    SETUP_TABLES,
    UI_TEST_PLAN_PHASE,
)
from devscene_flow_host.host.store import walk_state_path, walk_store
from devscene_flow_host.host.summary_script import SUMMARY_SCRIPT
from devscene_flow_host.records.branch_artifacts import FIX_ITEM_REVIEWS
from devscene_flow_host.records.session_notes import SESSION_ROUND_OBSERVATIONS
from docs_catalog_drive_run import DOCS_REVIEWER, DOCS_WRITER, FLOWS, SCREEN_REVIEWER, Session
from docs_drive_run import BASE_DOCUMENTS, BASE_INDEX, PRODUCT, section_list, survey_section
from drive_scripts import (
    PUSH_SCRIPT,
    RESTORE_SCRIPT,
    push_stdout_path,
    pushed,
    run_digest,
    set_push_stdout,
)
from fake_launcher import LauncherStep, Verdict
from fix_item_drive_run import APP, SERVER, Fix, plan_files
from fix_plan_drive_run import (
    ARCHITECTURE,
    LEDGER,
    PAIRS,
    PARITY,
    REVIEW,
    WRITER,
    Cut,
    FixPlanRun,
)
from observed_run import PlantedCheck
from review_docs_drive_run import PlantedSection, as_a_terminal_session_writes
from round_fixtures import FAIL_BODY, PASS_BODY, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    DIGEST,
    DOCS_LIST,
    FIX_PLAN_WRITER,
    HOLD,
    IGNORED,
    IMPLEMENTER,
    OBSERVATIONS,
    PARITY_REVIEWER,
    PROMPT,
    REPORTS,
    RESTORER,
    ROUND,
    SESSION_RECORDER,
    STATISTICS,
    STATISTICS_WRITER,
    SUMMARY,
    UI_INDEX,
    UI_WRITER,
    AgentAnswer,
    Finding,
    Script,
    asks,
    index_and_findings,
    marked,
    recorded_sessions,
    writes_plan,
    writes_statistics,
    writes_ui_tests,
)
from task_planning_run import INDEX as DOCS_INDEX
from task_planning_run import assert_same_outcome as assert_same_outcome
from task_planning_run import outcome_of as outcome_of
from terminal_docs_run import LAYER_REVIEWER as LAYER_REVIEWER
from terminal_docs_run import Action

ROUND_WRITER: Final = f"devscene:{WRITER}"
INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
FINDING: Final = "state/user_reviews/feat_x_fix_plan/finding_1.md"
LESSONS: Final = "state/lessons.md"
ANSWERS: Final = "state/plan_revisions/feat_x/fix_plan_1_answers.md"
OLD_DIGEST: Final = "sha256:" + "0" * 64
# An answer a finished run archived, and its record. Git ignores the file.
ARCHIVED_ANSWER: Final = f"{PAIRS}/answered/answer_1.md"
_ARCHIVED_TEXT: Final = "The settings screen.\n"
_NOTE: Final = "state/plan_revisions/feat_x/fix_plan_{number}_revision_{n}.md"
_GATE_FOLDERS: Final[Mapping[str, str]] = {
    PARITY_REVIEWER: "state/business_parity_user_review_reviews/feat_x/user_review_{number}",
    ARCHITECTURE_REVIEWER: "state/architecture_user_review_reviews/feat_x/user_review_{number}",
}
_WORKFLOW: Final = ".github/workflows/ci.yml"
_LATER_REVIEW: Final = "state/user_reviews/feat_x_review_{number}.md"
_FIX_REVIEW: Final = FIX_ITEM_REVIEWS + "item_{k}/review_{n}.md"
_LAYERS: Final = (
    {"name": APP, "path": "src", "conventions": "app.md"},
    {"name": SERVER, "path": "server", "conventions": "server.md"},
    {"name": "general", "path": ".", "conventions": "general.md"},
)
_ROUND_FLOWS: Final = tuple(
    phase.flow for phase in SETUP_TABLES["user_review"] + PHASE_TABLES["user_review"]
)
_PLANNED: Final = ("R0", "R1", "R2")
_FIXED: Final = (*_PLANNED, "R3")
_CONFIG: Final = "devscene.config.json"
_SCRIPTS_DIR: Final = "bin"
_STOP: Final = "state/STOP"
# The artifacts' commits that `kill_at_commit` can end once their entry is ticked.
TICKING_COMMITS: Final = (
    "ui-test-plan-RU",
    "statistics-update-R5s",
    "observations-R5o",
    "clarification-digest-R5c",
    "run-summary-R5",
)
# The round's last entry, after which nothing is left to stop.
_LAST_ENTRY: Final = "R5"
_CLOSING_ENTRIES: Final = ("R5s", "R5o", "R5c", _LAST_ENTRY)
_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_SUMMARY_SOURCES: Final = os.pathsep.join(
    str(_CHECKOUT / package / "src") for package in ("devscene-run-report", "devscene-flow-host")
)
_CONSUMED: Final = re.compile(r"^consumed:((?: \d+)+)$", re.MULTILINE)
_SHEBANG: Final = "#!/usr/bin/env bash\n"
_DRIVER: Final = (sys.executable, "-m", "devscene_flow_host.commands.run_driver")
_KILLED_WITHIN_SECONDS: Final = 60.0
_SERVER_CALL_SECONDS: Final = 60
_GONE: Final = (
    "push-branch.sh: origin no longer has feat_x, which this checkout tracks; not pushing it back "
    "(a branch deleted on its remote stays deleted). To publish it again on purpose: "
    "git push --set-upstream origin feat_x\n"
)
_TEST_PASS_UNIT: Final = "ui_test_pass"
_KILL_BEFORE: Final = "before"
_KILL_TICKED: Final = "ticked"
_KILL_AFTER: Final = "after"
_KILLED_ONCE_TICKED: Final = (
    f'if [ "$killed" = {_KILL_TICKED} ]; then trap - EXIT; kill -9 "$PPID"; exit 1; fi\n'
)
# Put in front of the planted wrapper, which stays the process the driver started. A commit is named
# `$made`, its kind, `finding-<k>`, `test-fix-<j>`, `test-fix-<j>-<k>`, `ui-pass-<test>`,
# `ui-findings-<j>` or `ui-findings-<j>-<k>`, or `$ticking`, its kind and the entry it ticks, the
# document it saves or its place among the target list's commits.
# The names are file names too, so a document's has no `/`. The file `kills` holds when to kill, one
# of those names, and how many of its calls are left up to the one meant. A file `refuses.<name>` is
# there for each commit refused and holds, when there is an end to it, how many calls are still
# refused. The file `stops` holds the entry whose tick ends the drive.
_AROUND_THE_COMMIT: Final = (
    'called="${*:3}"; made="$4"; stop_file="$2/' + _STOP + '"; killed=""\n'
    'if [ "$3 ${7-}" = "--unit --id" ]; then made="finding-$8"; fi\n'
    'case "$3 ${6-}" in "--unit state/test_fix_plans/"*)\n'
    '  made="${6##*_round_}"; made="test-fix-${made%.md}"\n'
    '  if [ "${7-}" = --id ]; then made="$made-$8"; fi ;;\n'
    '"--unit state/qa_reviews/"*)\n'
    # The first test round's folder has no number.
    '  made="${6%/*}"; made="${made##*_qa_review}"; made="${made#_}"\n'
    '  made="ui-findings-${made:-1}"\n'
    '  if [ "${7-}" = --id ]; then made="$made-$8"; fi ;;\n'
    '"--unit state/ui_test_plans/"*) made="ui-pass-${8-}" ;;\n'
    "esac\n"
    'last=""; if [ -e "$stops" ]; then last="$(cat "$stops")"; fi\n'
    'ticking="$made"; if [ "$3" = --artifact ]; then ticking="$made-${6-}"; fi\n'
    'case "$made" in\n'
    "  docs-targets)\n"
    '    . "$lib"; ucl_artifact docs-targets state feat_x || exit 2\n'
    '    listed="$(git -C "$2" log --format=%s | grep -cxF -- "$UCL_SUBJECT")"\n'
    '    ticking="docs-targets-$((listed + 1))" ;;\n'
    '  docs-document) ticking="${ticking//\\//-}" ;;\n'
    "esac\n"
    "ends_drive=no\n"
    # The list of a survey with nothing to write carries the tick.
    'if [ "$made ${5-} ${6-}" = "docs-targets --flip $last" ]; then ends_drive=yes; fi\n'
    'case "$ticking" in\n'
    '  "ledger-flip-$last" | "ui-test-plan-$last") ends_drive=yes ;;\n'
    '  "statistics-update-$last" | "observations-$last") ends_drive=yes ;;\n'
    '  "clarification-digest-$last") ends_drive=yes ;;\n'
    "esac\n"
    'if [ -e "$kills" ]; then\n'
    '  read -r when named left <"$kills"\n'
    '  case "$named" in "$made" | "$ticking")\n'
    '    if [ "$left" -gt 1 ]; then echo "$when $named $((left - 1))" >"$kills"\n'
    '    else rm "$kills"; killed="$when"; fi ;;\n'
    "  esac\n"
    "fi\n"
    f'if [ "$killed" = {_KILL_BEFORE} ]; then kill -9 "$PPID"; exit 1; fi\n'
    'for named in "$made" "$ticking"; do\n'
    '  if [ ! -e "$refuses.$named" ]; then continue; fi\n'
    '  read -r left <"$refuses.$named"\n'
    '  if [ "${left:-0}" -gt 1 ]; then echo "$((left - 1))" >"$refuses.$named"\n'
    '  elif [ -n "$left" ]; then rm "$refuses.$named"; fi\n'
    '  echo "error: this commit is refused"; exit 1\n'
    "done\n"
    # Sets `pushed` to what the push after an artifact's commit answers.
    "own_push() {\n"
    '  if [ "$pushed" != yes ] || [ ! -e "$own_pushes" ]; then return; fi\n'
    '  if grep -q "holding the push: " "$push_answer"; then pushed=held\n'
    '  elif grep -q " no longer has " "$push_answer"; then pushed=gone; fi\n'
    "}\n"
    "landed() {\n"
    "  local name\n"
    '  for name in "$made" "$ticking"; do\n'
    '    if [ -e "$push_next.$name" ]; then\n'
    '      mv "$push_next.$name" "$push_answer"\n'
    '      if [ "$made" != "$ticking" ]; then : >"$own_pushes"; fi\n'
    "    fi\n"
    "  done\n"
    "}\n"
    "ended() {\n"
    '  local status="$1" name\n'
    '  case "$status" in 0 | 3 | 5) ;; *) echo "$called" >>"$refused" ;; esac\n'
    '  if [ "$status" -eq 0 ]; then\n'
    "    landed\n"
    '    for name in "$made" "$ticking"; do\n'
    '      if [ ! -e "$kills_push.$name" ]; then continue; fi\n'
    '      if [ "$made" = "$ticking" ]; then mv "$kills_push.$name" "$kills_push"\n'
    f'      else rm "$kills_push.$name"; killed={_KILL_AFTER}; fi\n'
    "    done\n"
    "  fi\n"
    '  if [ "$status" -eq 0 ] && [ -e "$stops" ]; then\n'
    '    if [ "$ends_drive" = yes ] && [ "${pushed-}" = held ]; then : >"$stops_later"\n'
    '    elif [ "$ends_drive" = yes ]; then : >"$stop_file"\n'
    '    elif [ "$ticking" = ledger-flip-R0 ] && [ -e "$stops_later" ]; then\n'
    '      rm "$stops_later"; : >"$stop_file"\n'
    "    fi\n"
    "  fi\n"
    f'  if [ "$status" -eq 0 ] && [ "$killed" = {_KILL_AFTER} ]; then kill -9 "$PPID"; fi\n'
    "}\n"
    "trap 'ended $?' EXIT\n"
)
# Called as `--repo <copy> --unit review_item --plan <index> --id <k> [--findings <folder>]
# [--prefix <type>] [--leave-out <list>] [--require-work]`, for a round's test fix plan or a failed
# test round's list as `--repo <copy> --unit review_plan_file --plan <index> [--leave-out <list>]
# [--extra <folder>]`, or as `--repo <copy> --unit ui_test_pass --plan <index> --id <k> --extra
# <file>`. An artifact's call goes on to the planted wrapper after it.
_UNIT_COMMIT: Final = (
    'if [ "$3" = --unit ]; then\n'
    '. "$lib"\n'
    'fail() { echo "error: $1"; exit 1; }\n'
    'unit="$4"; plan="${6-}"\n'
    'case "$unit $5 ${7-} $plan" in\n'
    '  "review_item --plan --id state/user_reviews/"*) ;;\n'
    '  "review_item --plan --id state/test_fix_plans/feat_x_review_"*) ;;\n'
    '  "review_plan_file --plan "*" state/test_fix_plans/feat_x_review_"*) ;;\n'
    '  "review_item --plan --id state/qa_reviews/feat_x_qa_review"*) ;;\n'
    '  "review_plan_file --plan "*" state/qa_reviews/feat_x_qa_review"*) ;;\n'
    f'  "{_TEST_PASS_UNIT} --plan --id {UI_INDEX}")\n'
    '    if [ "$# ${9-}" != "10 --extra" ]; then fail "unexpected call $called"; fi ;;\n'
    '  *) fail "unexpected call $called" ;;\n'
    "esac\n"
    'cd "$2" || exit 1\n'
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    'ucl_index_kind state "$plan" || fail "no index $plan"\n'
    'index="$UCL_KIND"; folder="$UCL_FINDINGS_DIR"; index_only=""; flipped=none\n'
    # Commits `paths`, and ends the call.
    "land() {\n"
    "  staged=()\n"
    '  for path in "${paths[@]}"; do\n'
    # `git add` refuses the path of a deletion that is already staged.
    '    if [ -e "$path" ] || [ -L "$path" ] || [ -n "$(g ls-files -- "$path")" ]; then\n'
    '      g add -A -- "$path" || fail "git add failed"\n'
    "    fi\n"
    '    if ! g diff --cached --quiet --no-renames -- "$path"; then staged+=("$path"); fi\n'
    "  done\n"
    '  if [ "${#staged[@]}" -eq 0 ]; then echo "error: nothing to commit"; exit 3; fi\n'
    '  g commit -q "${messages[@]}" --only -- "${staged[@]}" >&2 || fail "git commit failed"\n'
    '  printf \'commit_sha: %s\\nsubject: %s\\n\' "$(g rev-parse HEAD)" "${messages[1]}"\n'
    '  printf \'files_committed: %s\\nplan_flipped: %s\\n\' "${#staged[@]}" "$flipped"\n'
    "  printf 'ledger_flipped: none\\npushed: no\\n'\n"
    '  if [ -n "$index_only" ]; then\n'
    '    echo "staged: index-only — $index_only was the whole diff; no work file was staged"\n'
    "  fi\n"
    "  exit 0\n"
    "}\n"
    # The entry `ucl_entry_find` found last, a `$1`.
    "tick_entry() {\n"
    '  if [ "$UCL_ENTRY_STATE" = done ]; then\n'
    '    flipped="already-[x]: $UCL_ENTRY_LINE — not flipped by this call"\n'
    "  else\n"
    '    ucl_tick "$plan" "$UCL_ENTRY_LINENO" && ucl_entry_find "$plan" "$1" "$number" \\\n'
    '      || fail "no tick"\n'
    '    flipped="$UCL_ENTRY_LINE"\n'
    "  fi\n"
    "}\n"
    f'if [ "$unit" = {_TEST_PASS_UNIT} ]; then\n'
    '  number="$8"; paths=("$plan" "${10}")\n'
    '  [ -f "${10}" ] || fail "no ${10}"\n'
    '  ucl_entry_find "$plan" Test "$number" || fail "no Test $number"\n'
    '  ucl_ui_pass_subject "$number" feat_x || fail "no subject"\n'
    '  messages=(-m "$UCL_SUBJECT")\n'
    "  tick_entry Test\n" + _KILLED_ONCE_TICKED + "  land\n"
    "fi\n"
    'if [ "$unit" = review_plan_file ]; then\n'
    '  shift 6; leave_out=""; extra=""\n'
    '  while [ "$#" -gt 0 ]; do\n'
    '    case "$1" in\n'
    '      --leave-out) leave_out="$2" ;;\n'
    '      --extra) extra="$2" ;;\n'
    '      *) fail "unexpected argument $1" ;;\n'
    "    esac\n"
    "    shift 2\n"
    "  done\n"
    '  [ -f "$plan" ] || fail "no plan $plan"\n'
    '  ucl_review_kind_subject feat_x || fail "no subject"\n'
    '  messages=(-m "$UCL_SUBJECT"); paths=(); UCL_LEAVE_OUT=()\n'
    '  if [ -n "$leave_out" ]; then ucl_read_leave_out "$leave_out" || fail "no list"; fi\n'
    '  of=(-- "$plan" "$folder" ${extra:+"$extra"})\n'
    "  while IFS= read -r -d '' path; do\n"
    '    if [ "$path" = "$plan" ] || ! ucl_left_out "$path"; then paths+=("$path"); fi\n'
    '  done < <(g diff --name-only -z --no-renames HEAD "${of[@]}"\n'
    '    g ls-files -z --others --exclude-standard "${of[@]}")\n'
    "  land\n"
    "fi\n"
    'number="$8"; shift 8\n'
    'findings=""; prefix=""; leave_out=""; severity=""; require_work=no\n'
    'while [ "$#" -gt 0 ]; do\n'
    '  case "$1" in\n'
    '    --findings) findings="${2%/}"; shift ;;\n'
    '    --prefix) prefix="$2"; shift ;;\n'
    '    --leave-out) leave_out="$2"; shift ;;\n'
    "    --require-work) require_work=yes ;;\n"
    '    *) fail "unexpected argument $1" ;;\n'
    "  esac\n"
    "  shift\n"
    "done\n"
    'ucl_entry_find "$plan" Finding "$number" || fail "no Finding $number"\n'
    'line="$UCL_ENTRY_LINE"; state="$UCL_ENTRY_STATE"\n'
    # Only a fix plan's severity changes the subject.
    'if [ "$index" = user_review ]; then\n'
    '  ucl_severity "$plan" "$number" || fail "no severity"; severity="$UCL_OUT"\n'
    "fi\n"
    'ucl_unit_label "$index" "$number" \\\n'
    '  && ucl_unit_prefix "$index" feat_x "$severity" "$prefix" && type="$UCL_OUT" \\\n'
    '  && ucl_short_title "$line" && ucl_subject "$type" "$UCL_LABEL" "$UCL_OUT" \\\n'
    '  || fail "no subject"\n'
    'messages=(-m "$UCL_SUBJECT")\n'
    'ucl_detail_file "$index" state feat_x "$number" "$plan" || fail "no detail file"\n'
    'detail="$UCL_OUT"\n'
    "{ g diff --name-status -z --no-renames HEAD && printf -- '--others\\0' \\\n"
    '  && g ls-files -z --others --exclude-standard; } >"$staging.listing" || fail "no listing"\n'
    'UCL_STAGE_FILE="$staging"\n'
    'ucl_stage_set "$staging.listing" "$plan" "$findings" "$detail" "$folder" \\\n'
    f'  {OBSERVATIONS} {REPORTS} "$leave_out" || fail "no stage set"\n'
    'if [ "$state" = done ] && [ "$UCL_CHANGED_COUNT" -eq 0 ]; then\n'
    '  echo "error: nothing to commit"; exit 3\n'
    "fi\n"
    'if [ "$UCL_WORK_COUNT" -eq 0 ]; then index_only="$UCL_INDEX_ONLY_SET"; fi\n'
    'if [ "$require_work" = yes ] && [ -n "$index_only" ]; then\n'
    '  echo "error: --require-work: no work file in the stage set"; exit 5\n'
    "fi\n"
    "paths=()\n"
    "while IFS= read -r -d '' path; do\n"
    '  if [ "$path" != "$findings" ]; then paths+=("$path"); continue; fi\n'
    # The stage set names this folder whole, so its left-out files are dropped here.
    "  while IFS= read -r -d '' path; do\n"
    '    ucl_left_out "$path" || paths+=("$path")\n'
    '  done < <(g diff --name-only -z --no-renames HEAD -- "$findings"\n'
    '    g ls-files -z --others --exclude-standard -- "$findings")\n'
    'done <"$staging"\n'
    'disposition=""; passing=""\n'
    'if printf \'%s\\n\' "${paths[@]}" | grep -qxF -- "$detail" && [ -f "$detail" ]; then\n'
    '  if ucl_record_cause "$detail" Disposition; then disposition="$UCL_OUT"\n'
    '  elif ucl_record_cause "$detail" "Already passing"; then passing="$UCL_OUT"; fi\n'
    "fi\n"
    'if ucl_body_record "$UCL_TOKEN" "$disposition" "$passing" "$UCL_WORK_COUNT" \\\n'
    '  "$UCL_INDEX_ONLY_SET"; then messages+=(-m "$UCL_OUT"); fi\n'
    "tick_entry Finding\n" + _KILLED_ONCE_TICKED + "land\nfi\n"
)
# The end of `fix_plan_drive_run.py`'s wrapper, which commits all that is staged, and what takes its
# place: the call's own paths alone.
_COMMITS_ALL_STAGED: Final = (
    'if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi\n'
    'files="$(g diff --cached --name-only | grep -c .)"\n'
    'g commit -q -m "$UCL_SUBJECT" >&2 || refuse "git commit failed"\n'
)
_COMMITS_ITS_PATHS: Final = (
    "staged=()\n"
    'for path in "${paths[@]}"; do\n'
    '  if ! g diff --cached --quiet --no-renames -- "$path"; then staged+=("$path"); fi\n'
    "done\n"
    'if [ "${#staged[@]}" -eq 0 ]; then\n'
    '  echo "error: nothing to commit"; own_push\n'
    '  if [ "$pushed" = held ]; then echo "pushed: held"; fi\n'
    "  exit 3\n"
    "fi\n"
    'files="$(g diff --cached --name-only -- "${staged[@]}" | grep -c .)"\n'
    'g commit -q -m "$UCL_SUBJECT" --only -- "${staged[@]}" >&2 || refuse "git commit failed"\n'
    "landed; own_push\n"
)
# Where that wrapper has the paths of a call and has ticked nothing, and what the kinds of the
# documentation phase, of the closing steps and of the end-of-run fixes need there. The real wrapper
# refuses a document that is no regular file too, so that refusal is not logged as a call the run
# should not have made.
_PATHS_TAKEN: Final = 'paths=(${UCL_PATHS[@]+"${UCL_PATHS[@]}"} ${given[@]+"${given[@]}"})\n'
_LATER_CALLS: Final = (
    'case "$kind ${#given[@]} $flip" in\n'
    '  "statistics-update 0 R5s" | "observations 0 R5o" | "observations 0 ") ;;\n'
    '  "clarification-digest 0 R5c" | "run-summary 0 R5" | "end-of-run-fixes "[1-9]*" ") ;;\n'
    "  statistics* | observations* | clarification-digest* | run-summary* | end-of-run-fixes*)\n"
    '    refuse "unexpected call $called" ;;\n'
    "esac\n"
    "records=()\n"
    'case "$kind" in\n'
    '  docs-targets) records=("${given[@]}") ;;\n'
    "  docs-document)\n"
    '    document="${given[0]-}"; records=("${given[@]:1}")\n'
    '    if [ -z "$document" ]; then refuse "unexpected call $called"; fi ;;\n'
    "esac\n"
    'for record in "${records[@]}"; do\n'
    '  case "$record" in state/*) ;; *) refuse "unexpected call $called" ;; esac\n'
    "done\n"
    'if [ "$kind" = docs-document ]; then\n'
    '  if [ ! -f "$document" ] || [ -L "$document" ]; then\n'
    "    trap - EXIT\n"
    "    refuse \"refusing to commit: --path '$document' is not a regular file\"\n"
    "  fi\n"
    '  word=new; if git cat-file -e "HEAD:$document" 2>/dev/null; then word=update; fi\n'
    '  ucl_document_subject "$word" "$document" "$document" || refuse "no document title"\n'
    "fi\n"
)
# Where that wrapper has ticked the entry `--flip` names and has staged nothing.
_ENTRY_TICKED: Final = f"  paths+=({LEDGER})\nfi\n"
# Called as `write-round feat_x`, from the run copy.
_SUMMARY_SCRIPT: Final = (
    'if [ "$*" != "write-round feat_x" ]; then\n'
    '  echo "run-summary.sh $*" >>"$refused"\n'
    '  echo "run-summary: unexpected call $*" >&2; exit 1\n'
    "fi\n"
    'if [ -e "$fails" ]; then echo "run-summary: planted failure" >&2; exit 2; fi\n'
    'PYTHONPATH="$sources" exec "$python" -m devscene_run_report.commands.run_summary "$@"\n'
)
_PUTS_BACK: Final = {
    *("apply", "checkout", "checkout-index", "clean", "mv", "read-tree", "reset", "restore"),
    *("rm", "stash", "switch"),
}


class RecordedGit:
    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """`root` is outside the run copy and the main checkout."""
        real = shutil.which("git")
        assert real is not None
        self._log = root / "git-commands.log"
        self._kill = root / "git-kill.sh"
        path = root / "recording-git" / "git"
        path.parent.mkdir()
        log, kill = shlex.quote(str(self._log)), shlex.quote(str(self._kill))
        path.write_text(
            f"{_SHEBANG}printf '%s\\n' \"$*\" >>{log}\n"
            f"if [ -e {kill} ]; then . {kill}; fi\n"
            f'exec {shlex.quote(real)} "$@"\n',
            encoding="utf-8",
        )
        path.chmod(0o755)
        monkeypatch.setenv("PATH", str(path.parent), prepend=os.pathsep)

    def forget(self) -> None:
        self._log.unlink(missing_ok=True)

    def kill_once(self, text: str, path: Path) -> None:
        kill = shlex.quote(str(self._kill))
        self._kill.write_text(
            f"if grep -qF -- {shlex.quote(text)} {shlex.quote(str(path))} 2>/dev/null; then\n"
            f'  rm {kill}; kill -9 "$PPID"; exit 1\n'
            "fi\n",
            encoding="utf-8",
        )

    def assert_puts_no_file_back(self, recorded: str = " diff ") -> None:
        """`recorded` is in a command the run makes itself, so its commands are recorded."""
        commands = self._log.read_text(encoding="utf-8").splitlines()
        assert any(recorded in command for command in commands)
        for command in commands:
            assert _subcommand(command) not in _PUTS_BACK, command


def _subcommand(command: str) -> str | None:
    """The first word that is no option of `git` itself."""
    words = iter(command.split(" "))
    for word in words:
        if word in ("-C", "-c"):
            next(words)
        elif not word.startswith("-"):
            return word
    return None


@dataclass(frozen=True)
class GateCommit:
    """The commit of gate round `j`'s test fix plan, or of its fix `k`."""

    j: int
    k: int | None = None


@dataclass(frozen=True)
class UiPass:
    """The commit of interactive test `test`'s pass."""

    test: int


@dataclass(frozen=True)
class UiFindings:
    """The commit of the merged list of failed test round `j`, the number its folder has, or of the
    fix of its finding `k`."""

    j: int
    k: int | None = None


CommitName: TypeAlias = str | int | GateCommit | UiPass | UiFindings
# A commit's subject and files.
CommitFiles: TypeAlias = tuple[str, tuple[str, ...]]


class RoundPlanningRun(FixPlanRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        parity: bool = False,
        qa: bool = False,
        layers: bool = False,
        main_checkout: bool = False,
        docs: bool = False,
        index: bool = False,
        changed: Sequence[str] = PRODUCT,
        checks: Sequence[PlantedCheck] = (),
    ) -> None:
        root = tmp_path.resolve()
        super().__init__(root, monkeypatch, parity=parity)
        monkeypatch.setenv("PD_GATE_POLL_SECS", "0")
        monkeypatch.setenv("PD_TERMINAL_CALL_SECS", "0")
        self._monkeypatch = monkeypatch
        self.started: list[Session] = []
        self._qa = qa
        self._parity = parity
        self._docs = docs
        self._changed = tuple(changed)
        self.surveyed: tuple[str, ...] = ()
        self._left: dict[str, list[AgentAnswer]] = {}
        self._launched = root / "argv.jsonl"
        self._launched_read = 0
        self._refused = root / "refused-commits.log"
        self._stops = root / "stop-after-last"
        self._stops_later = root / "stop-after-answer"
        self._kills = root / "kill-at-commit"
        self._restores = root / "restore-at-start"
        self._summary_fails = root / "summary-fails"
        self._refuses = root / "refuse-commit"
        self._push_next = root / "push-next"
        self._own_pushes = root / "own-pushes"
        self._kills_push = root / "kill-at-push"
        self._records = root / "records"
        self._layers = layers
        # A killed driver leaves its scratch directory behind; here it is under `tmp_path`.
        self._scratch = root / "driver-scratch"
        self._scratch.mkdir()
        for checkout in (self.copy, self._main):
            path = checkout / _CONFIG
            config = json.loads(path.read_text(encoding="utf-8"))
            config["phases"] |= {"qa": qa, "docs": docs}
            if docs:
                config["docs"] = {"root": "docs"}
            if layers:
                config["layers"] = _LAYERS
            if checks and (main_checkout or checkout == self._main):
                config["endOfRunChecks"] = [check.entry() for check in checks]
            path.write_text(json.dumps(config), encoding="utf-8")
        wrapper = self._main / _SCRIPTS_DIR / "commit-on-branch.sh"
        planted = wrapper.read_text(encoding="utf-8")
        assert planted.startswith(_SHEBANG)
        assert planted.count(_COMMITS_ALL_STAGED) == 1
        planted = planted.replace(_COMMITS_ALL_STAGED, _COMMITS_ITS_PATHS)
        assert planted.count(_ENTRY_TICKED) == 1
        planted = planted.replace(_ENTRY_TICKED, _ENTRY_TICKED + _KILLED_ONCE_TICKED)
        assert planted.count(_PATHS_TAKEN) == 1
        planted = planted.replace(_PATHS_TAKEN, _PATHS_TAKEN + _LATER_CALLS)
        settings = "".join(
            f"{name}={shlex.quote(str(path))}\n"
            for name, path in (
                ("refused", self._refused),
                ("stops", self._stops),
                ("stops_later", self._stops_later),
                ("kills", self._kills),
                ("refuses", self._refuses),
                ("push_next", self._push_next),
                ("own_pushes", self._own_pushes),
                ("kills_push", self._kills_push),
                ("push_answer", push_stdout_path(self._records)),
                ("lib", FLOWS.parent / "lib" / "unit-commit-lib.sh"),
                ("staging", root / "fix-commit.stage"),
            )
        )
        around = _AROUND_THE_COMMIT + _UNIT_COMMIT
        wrapper.write_text(
            _SHEBANG + settings + around + planted.removeprefix(_SHEBANG), encoding="utf-8"
        )
        pusher = self._main / _SCRIPTS_DIR / PUSH_SCRIPT
        kills_push = shlex.quote(str(self._kills_push))
        ends = f'if [ -e {kills_push} ]; then rm {kills_push}; kill -9 "$PPID"; exit 1; fi\n'
        pushes = pusher.read_text(encoding="utf-8").removeprefix(_SHEBANG)
        pusher.write_text(_SHEBANG + ends + pushes, encoding="utf-8")
        restores = f"restores={shlex.quote(str(self._restores))}\n"
        restorer = self._main / _SCRIPTS_DIR / RESTORE_SCRIPT
        restorer.write_text(_SHEBANG + restores + RESTORER, encoding="utf-8")
        summarizes = "".join(
            f"{name}={shlex.quote(value)}\n"
            for name, value in (
                ("refused", str(self._refused)),
                ("fails", str(self._summary_fails)),
                ("python", sys.executable),
                ("sources", _SUMMARY_SOURCES),
            )
        )
        summarizer = self._main / _SCRIPTS_DIR / SUMMARY_SCRIPT
        summarizer.write_text(_SHEBANG + summarizes + _SUMMARY_SCRIPT, encoding="utf-8")
        summarizer.chmod(0o755)
        for check in checks:
            entry = check.entry()
            for script, body in ((entry["check"], check.check), (entry["fix"], check.fix)):
                if body is not None:
                    planted_script = self._main / script
                    planted_script.write_text(_SHEBANG + body, encoding="utf-8")
                    planted_script.chmod(0o755)
        committed = [".gitignore", _CONFIG]
        self._gates = root / "gates"
        # The launcher is tracked with `main_checkout`, so it is there before the commit. Its text
        # stays the same however it is scripted.
        self._plant_launcher(())
        if main_checkout:
            shutil.copytree(self._main / _SCRIPTS_DIR, self.copy / _SCRIPTS_DIR)
            self._main = self.copy
            committed.append(_SCRIPTS_DIR)
        self.main_repo = self._main
        self._log = self._main / "state/autonomous_logs/feat_x.log"
        self._log.parent.mkdir(parents=True)
        self.write(".gitignore", IGNORED)
        # Neither in `.gitignore`, which is in every commit's tree, nor in `info/exclude`, which a
        # case may write.
        ignored = root / "ignored"
        ignored.write_text(f"/{_SCRIPTS_DIR}/run-test-suite.sh\n", encoding="utf-8")
        git(self.copy, "config", "core.excludesFile", str(ignored))
        self.gates()
        if docs:
            documents = {**BASE_DOCUMENTS, **({DOCS_INDEX: BASE_INDEX} if index else {})}
            for relative, text in documents.items():
                self.write(relative, text)
            committed.extend(documents)
        git(self.copy, "add", "--", *committed)
        git(self.copy, "commit", "-q", "--amend", "--no-edit")
        git(self.copy, "branch", "main")
        if docs:
            self._change_the_source("changed\n")

    def exists(self, relative: str) -> bool:
        return (self.copy / relative).exists()

    def assert_no_refused_commit(self) -> None:
        refused = self._refused.read_text(encoding="utf-8") if self._refused.exists() else ""
        assert refused == "", f"the run asked for another commit: {refused}"

    def head(self) -> str:
        return git(self.copy, "rev-parse", "HEAD").strip()

    def commits_since(self, before: str) -> list[CommitFiles]:
        """Those after the commit `before`, oldest first."""
        self.assert_no_refused_commit()
        found = []
        for sha in git(self.copy, "rev-list", "--reverse", f"{before}..HEAD").splitlines():
            files = git(self.copy, "show", "--no-renames", "--format=", "--name-only", sha)
            subject = git(self.copy, "show", "--no-patch", "--format=%s", sha).strip()
            found.append((subject, tuple(files.splitlines())))
        return found

    def fail_summary_script(self, fails: bool = True) -> None:
        if fails:
            self._summary_fails.touch()
        else:
            self._summary_fails.unlink()

    def restore_at_start(self) -> None:
        self._restores.touch()

    def log(self) -> str:
        return self._log.read_text(encoding="utf-8")

    # --- the gates ------------------------------------------------------------------------------

    def gates(self, *rounds: LauncherStep, launcher: Sequence[LauncherStep] = ()) -> None:
        self._plant_launcher(launcher)
        self._rounds = fake_launcher.plant_rounds(
            self.copy / _SCRIPTS_DIR, self._gates / "suite", self.copy, "state", "feat_x", rounds
        )

    def _plant_launcher(self, script: Sequence[LauncherStep]) -> None:
        scripts = self._main / _SCRIPTS_DIR
        play = self._gates / "launcher"
        fake_launcher.plant_standing_launcher(scripts, play, self.copy, "state", "feat_x", script)

    def finish_round(self, verdict: Verdict, *, j: int = 1, number: int = 1) -> None:
        label = ROUND.format(gate_key=gate_key(number), j=j)
        fake_launcher.finish_round(self._rounds, label, verdict)

    def starts(self) -> list[str]:
        """In order, over every script `gates` was given."""
        return self._rounds.read_text(encoding="utf-8").splitlines()

    @contextlib.contextmanager
    def with_ui_tests(
        self, titles: Sequence[str], how: fake_interactive_tests.How = "wrapper"
    ) -> Iterator[fake_interactive_tests.DevServers]:
        """`how` is the dev server's kind."""
        with (
            self._monkeypatch.context() as patched,
            fake_interactive_tests.plant_dev_server(self.copy, how) as servers,
        ):
            patched.setenv("PD_TERMINAL_CALL_SECS", str(_SERVER_CALL_SECONDS))
            config = json.loads(self.read(_CONFIG))
            config["commands"] = {"devServer": servers.command}
            config["qa"] = {"portSeed": fake_interactive_tests.free_port()}
            self.write(_CONFIG, json.dumps(config))
            planted = fake_interactive_tests.plant_ui_test_plan(self.copy, titles)
            self.commit(_CONFIG, *(path.relative_to(self.copy).as_posix() for path in planted))
            yield servers

    def resolve_closing_steps(self) -> None:
        ledger = self.read(LEDGER)
        for entry in _CLOSING_ENTRIES:
            assert ledger.count(f"- [ ] {entry}. ") == 1, ledger
            ledger = ledger.replace(f"- [ ] {entry}. ", f"- [x] {entry}. ")
        self.write(LEDGER, ledger)
        self.commit(LEDGER)

    def notes_tests(
        self,
        problem: str = "The test server was started twice",
        *,
        number: int = 1,
        evidence: str = "two starts",
    ) -> None:
        """A note about the interactive tests of round `number`."""
        notes = self.copy / SESSION_ROUND_OBSERVATIONS.format(
            state_dir="state", branch="feat_x", review_round=number
        )
        notes.parent.mkdir(parents=True, exist_ok=True)
        with notes.open("a", encoding="utf-8") as handle:
            handle.write(
                f"## {problem}\n- **category:** flow-efficiency\n"
                f"- **evidence:** {evidence}\n- **cost this run:** one minute\n\n"
            )

    # --- commits and pushes that fail -----------------------------------------------------------

    def refuse_commit_of(self, kind: CommitName, *, times: int | None = None) -> None:
        assert times is None or times > 0
        left = "" if times is None else str(times)
        Path(f"{self._refuses}.{_commit_name(kind)}").write_text(f"{left}\n", encoding="utf-8")

    def take_commits(self) -> None:
        refused = list(self._refuses.parent.glob(f"{self._refuses.name}.*"))
        assert refused, "no commit is refused"
        for path in refused:
            path.unlink()

    def answer_instead(self, call: str, was: str, now: str) -> None:
        """Once a run."""
        wrapper = self.main_repo / _SCRIPTS_DIR / "commit-on-branch.sh"
        real = wrapper.with_name("commit-on-branch.real.sh")
        assert not real.exists()
        armed = self.copy.parent / "answer-instead"
        armed.touch()
        wrapper.rename(real)
        wrapper.write_text(
            f"{_SHEBANG}"
            f'out="$(bash {shlex.quote(str(real))} "$@")"; status=$?\n'
            f"armed={shlex.quote(str(armed))}; call={shlex.quote(call)}\n"
            'if [ "$status" -eq 0 ] && [ -e "$armed" ]; then\n'
            '  case "$*" in *"$call"*)\n'
            f'    rm "$armed"; out="${{out/{was}/{now}}}" ;;\n'
            "  esac\n"
            "fi\n"
            'printf \'%s\\n\' "$out"; exit "$status"\n',
            encoding="utf-8",
        )
        wrapper.chmod(0o755)

    def hold_push_after(self, kind: CommitName) -> None:
        self._answer_push_after(kind, HOLD)

    def lose_branch_after(self, kind: CommitName) -> None:
        self._answer_push_after(kind, _GONE)

    def await_push_of_a_workflow(self) -> None:
        git(self.copy, "update-ref", "refs/remotes/origin/feat_x", "HEAD")
        self.write(_WORKFLOW, "on: push\n")
        self.commit(_WORKFLOW)

    def _answer_push_after(self, kind: CommitName, text: str) -> None:
        Path(f"{self._push_next}.{_commit_name(kind)}").write_text(text, encoding="utf-8")

    def hold_pushes(self) -> None:
        set_push_stdout(self._records, HOLD)

    def take_pushes(self) -> None:
        self._own_pushes.unlink(missing_ok=True)
        set_push_stdout(self._records, pushed("feat_x"))

    # --- a round already planned or fixed -------------------------------------------------------

    def plant_planned(self, *fixes: Fix, typed: bool = False, prompt: str | None = None) -> None:
        """`fixes` is in plan order."""
        assert self._layers, "an open fix needs `layers`"
        plan = writes_round_plan(fixes=fixes).writes
        self._plant_round(plan, _PLANNED, typed=typed, prompt=prompt)

    def plant_fixed(
        self,
        *fixes: Fix,
        typed: bool = False,
        prompt: str | None = None,
        ui_tests: Mapping[str, str] | None = None,
        number: int = 1,
    ) -> None:
        """`fixes` is in plan order; without any the plan lists one finding."""
        files = self._fixed_files(fixes, ui_tests, number)
        self._plant_round(files, _FIXED, typed=typed, prompt=prompt, number=number)

    def plant_updated(
        self,
        *fixes: Fix,
        typed: bool = False,
        prompt: str | None = None,
        ui_tests: Mapping[str, str] | None = None,
        number: int = 1,
    ) -> None:
        """Takes what `plant_fixed` does."""
        files = self._fixed_files(fixes, ui_tests, number)
        ticked = self._updated(typed=typed)
        self._plant_round(files, ticked, typed=typed, prompt=prompt, number=number)

    def plant_gated(
        self,
        *fixes: Fix,
        typed: bool = False,
        prompt: str | None = None,
        ui_tests: Mapping[str, str] | None = None,
        number: int = 1,
        sections: Sequence[PlantedSection] = (),
    ) -> None:
        """Takes what `plant_fixed` does, and the target list's `sections` in file order."""
        self._plant_sections(sections)
        files = self._fixed_files(fixes, ui_tests, number)
        ticked = (*self._updated(typed=typed), "RG")
        self._plant_round(files, ticked, typed=typed, prompt=prompt, number=number)

    def plant_documented(
        self,
        *fixes: Fix,
        typed: bool = False,
        prompt: str | None = None,
        ui_tests: Mapping[str, str] | None = None,
        number: int = 1,
        sections: Sequence[PlantedSection] = (),
        statistics: str | None = "# Statistics\n",
    ) -> None:
        """Takes what `plant_gated` does, and the text of the statistics file."""
        self._plant_sections(sections)
        files = self._fixed_files(fixes, ui_tests, number)
        if statistics is not None:
            files[STATISTICS] = statistics
        ticked = self._documented(typed=typed)
        self._plant_round(files, ticked, typed=typed, prompt=prompt, number=number)

    def plant_observed(
        self,
        *fixes: Fix,
        typed: bool = False,
        prompt: str | None = None,
        ui_tests: Mapping[str, str] | None = None,
        number: int = 1,
        sections: Sequence[PlantedSection] = (),
        statistics: str | None = "# Statistics\n",
        clarifications: Mapping[str, str] | None = None,
        digest: str | None = None,
        summary: str | None = None,
    ) -> None:
        """Takes what `plant_documented` does, the question and answer files, and the texts of an
        earlier digest and summary."""
        self._plant_sections(sections)
        files = self._fixed_files(fixes, ui_tests, number)
        for path, text in ((STATISTICS, statistics), (DIGEST, digest), (SUMMARY, summary)):
            if text is not None:
                files[path] = text
        ticked = (*self._documented(typed=typed), "R5s", "R5o")
        self._plant_round(
            files,
            ticked,
            typed=typed,
            prompt=prompt,
            number=number,
            clarifications=clarifications,
        )

    def _documented(self, *, typed: bool) -> tuple[str, ...]:
        # Without the phase the ledger has `R5d` skipped from the start.
        return (*self._updated(typed=typed), "RG", *(["R5d"] if self._docs else []))

    def _updated(self, *, typed: bool) -> tuple[str, ...]:
        updated = ("RU", *(["R4"] if typed else [])) if self._qa else ()
        return (*_FIXED, *updated)

    def _plant_sections(self, sections: Sequence[PlantedSection]) -> None:
        assert self._docs or not sections, "a target list needs `docs`"
        texts: list[str] = []
        for k, section in enumerate(sections, start=1):
            surveyed = git(self.copy, "rev-parse", "HEAD").strip()
            self.surveyed = (*self.surveyed, surveyed)
            text = survey_section(section.run, surveyed, *section.entries)
            looser = section.by_terminal_session
            texts.append(as_a_terminal_session_writes(text) if looser else text)
            self.write(DOCS_LIST, section_list(*texts))
            self.commit(DOCS_LIST)
            self._change_the_source(f"changed after survey {k}\n")

    def _change_the_source(self, text: str) -> None:
        for relative in self._changed:
            self.write(relative, text)
        if self._changed:
            self.commit(*self._changed)

    def _fixed_files(
        self, fixes: Sequence[Fix], ui_tests: Mapping[str, str] | None, number: int
    ) -> dict[str, str]:
        index = round_index(number)
        plan = dict(writes_round_plan(fixes=fixes, number=number).writes)
        plan[index] = plan[index].replace(". [ ] **", ". [x] **")
        earlier = {} if number == 1 else writes_round_plan().writes
        return {**earlier, **plan, **(ui_tests or {})}

    def _plant_round(
        self,
        files: Mapping[str, str],
        ticked: Sequence[str],
        *,
        typed: bool,
        prompt: str | None,
        number: int = 1,
        clarifications: Mapping[str, str] | None = None,
    ) -> None:
        asked = {f"{PAIRS}/{name}": text for name, text in (clarifications or {}).items()}
        answers = {path: text for path, text in asked.items() if "/answer_" in path}
        inputs = {**({} if prompt is None else {PROMPT: prompt}), REVIEW: self.read(REVIEW)}
        if number > 1:
            inputs[_LATER_REVIEW.format(number=number)] = "1. The label is cut\n"
        planted = {**inputs, **files}
        for agent in (ARCHITECTURE_REVIEWER, *([PARITY_REVIEWER] if self._parity else [])):
            planted |= gate(agent, number=number).writes
        ledger = render_ledger(
            "user_review",
            "feat_x",
            phases={"parity": self._parity, "qa": self._qa, "docs": self._docs},
            remote_skipped=("qa",) if self._qa and not typed else (),
            digest=run_digest(FLOWS, _ROUND_FLOWS),
            round_number=number,
            screened=[screened_line(path, text) for path, text in {**inputs, **answers}.items()],
        )
        for entry in ticked:
            assert ledger.count(f"- [ ] {entry}. ") == 1, ledger
            ledger = ledger.replace(f"- [ ] {entry}. ", f"- [x] {entry}. ")
        planted[LEDGER] = ledger
        for relative, text in {**planted, **asked}.items():
            self.write(relative, text)
        self.commit(*planted)

    # --- what an earlier run left ---------------------------------------------------------------

    def plant_finished_task(self, *, typed: bool) -> dict[str, str]:
        texts = {**writes_plan().writes, PROMPT: "# Task\n", OBSERVATIONS: "# Task run\n"}
        return self._plant_finished("task", None, texts, (PROMPT,), typed=typed)

    def plant_finished_round(self, *, typed: bool) -> dict[str, str]:
        """Round 1, with two findings."""
        texts = {**writes_round_plan(findings=2).writes, **gate(ARCHITECTURE_REVIEWER).writes}
        texts |= {REVIEW: self.read(REVIEW), OBSERVATIONS: "# User-review fix round 1\n"}
        return self._plant_finished("user_review", 1, texts, (REVIEW,), typed=typed)

    def _plant_finished(
        self,
        engine: str,
        number: int | None,
        texts: Mapping[str, str],
        inputs: Sequence[str],
        *,
        typed: bool,
    ) -> dict[str, str]:
        ledger = render_ledger(
            engine,
            "feat_x",
            phases={"parity": self._parity, "qa": self._qa, "docs": self._docs},
            remote_skipped=("qa",) if self._qa and not typed else (),
            digest=OLD_DIGEST,
            round_number=number,
            screened=[
                *(screened_line(path, texts[path]) for path in inputs),
                screened_line(ARCHIVED_ANSWER, _ARCHIVED_TEXT),
            ],
        )
        planted = {**texts, LEDGER: ledger.replace("- [ ] ", "- [x] ")}
        for relative, text in {**planted, ARCHIVED_ANSWER: _ARCHIVED_TEXT}.items():
            self.write(relative, text)
        self.commit(*planted)
        table = PHASE_TABLES[engine]
        if typed and number is not None:
            last = UI_TEST_PLAN_PHASE if self._qa else FIX_ITEMS_PHASE
            table = table[: table.index(last) + 1]
        for phase in SETUP_TABLES[engine] + table:
            walk_store(self.copy, "state", "feat_x", phase.flow).write(_ended_walk(phase.flow))
        return planted

    def walks(self) -> dict[str, bytes]:
        flows = [
            phase.flow
            for tables in (SETUP_TABLES, PHASE_TABLES)
            for table in tables.values()
            for phase in table
        ]
        paths = {flow: walk_state_path(self.copy, "state", "feat_x", flow) for flow in flows}
        return {flow: path.read_bytes() for flow, path in paths.items() if path.exists()}

    # --- driving --------------------------------------------------------------------------------

    def script(self, script: Script) -> None:
        self._left = {agent: list(answers) for agent, answers in script.items()}

    @contextlib.contextmanager
    def stops_after(self, entry: str | None = None) -> Iterator[None]:
        """Without an `entry` it is `RU` with `qa` and `R3` without."""
        assert entry != _LAST_ENTRY, "nothing is left to stop after the round's last entry"
        self._stops.write_text(entry or ("RU" if self._qa else "R3"), encoding="utf-8")
        try:
            yield
        finally:
            self._stops.unlink()
            (self.copy / _STOP).unlink(missing_ok=True)

    def stop_at_the_answer(self) -> None:
        """Ends a drive inside `stops_after` once the commit of the answer's screen landed, as after
        a held push: for an entry whose tick is made by then. A `STOP` already there is gone."""
        (self.copy / _STOP).unlink(missing_ok=True)
        self._stops_later.touch()

    def _tests_are_open(self) -> bool:
        if not self.exists(LEDGER):
            return self._qa
        return "R4" in marked(self.read(LEDGER), " ")

    def stops_before_gates(self) -> contextlib.AbstractContextManager[None]:
        """For a typed drive, stopped after `R4` where the interactive tests are open."""
        return self.stops_after("R4" if self._tests_are_open() else None)

    def assert_ended_before_gates(self, action: Action) -> None:
        """`action` is what a typed drive inside `stops_before_gates` ended in."""
        assert (action.kind, action.reason) == ("stopped", "stop"), action
        assert self.starts() == []

    def drive_headless(self, *, until: str | None = None) -> tuple[int, str, str]:
        """The exit status, stdout and stderr. `until` is `stops_after`'s entry, or `R5` for a drive
        to the round's end."""
        to_the_end = until == _LAST_ENTRY
        with contextlib.nullcontext() if to_the_end else self.stops_after(until):
            drive = self.drive(
                writer=self._entries(ROUND_WRITER),
                architecture=self._entries(ARCHITECTURE_REVIEWER),
                parity=self._entries(PARITY_REVIEWER),
            )
        self._take_sessions()
        self._archive(drive.answer[1])
        return drive.answer

    def kill_at_commit(
        self,
        kind: CommitName,
        nth: int = 1,
        *,
        landed: bool,
        ticked: bool = False,
    ) -> None:
        """`kind` is an artifact's, `ledger-flip-<entry>`, one of `TICKING_COMMITS`,
        `docs-targets-<n>`, `docs-document-<path>`, a finding's number, or a commit of the gates or
        of the interactive tests. One of `TICKING_COMMITS`, a finding, a fix of either tests and a
        passed test alone take `ticked`."""
        test_fix = isinstance(kind, GateCommit | UiFindings) and kind.k is not None
        ticks = isinstance(kind, int | UiPass) or kind in TICKING_COMMITS or test_fix
        assert not ticked or (ticks and not landed)
        when = _KILL_AFTER if landed else _KILL_TICKED if ticked else _KILL_BEFORE
        self._kills.write_text(f"{when} {_commit_name(kind)} {nth}\n", encoding="utf-8")

    def kill_at_push_after(self, kind: CommitName) -> None:
        Path(f"{self._kills_push}.{_commit_name(kind)}").touch()

    def drive_until_killed(self, cut: Cut | None = None) -> None:
        argv, _ = self._planted(
            self._entries(ROUND_WRITER),
            self._entries(ARCHITECTURE_REVIEWER),
            self._entries(PARITY_REVIEWER),
            cut,
        )
        ended = subprocess.run(
            [*_DRIVER, *argv],
            env={**os.environ, "TMPDIR": str(self._scratch)},
            capture_output=True,
            text=True,
            timeout=_KILLED_WITHIN_SECONDS,
            check=False,
        )
        assert (ended.returncode, ended.stdout, ended.stderr) == (-signal.SIGKILL, "", "")
        self._take_sessions()

    def _entries(self, agent: str) -> list[dict[str, object]]:
        return [each.for_a_session() for each in self._left.get(agent, [])]

    def _take_sessions(self) -> None:
        launched = recorded_sessions(self._launched)[self._launched_read :]
        self._launched_read += len(launched)
        self.started.extend(launched)
        counts = Counter(each.agent for each in launched if each.agent != SCREEN_REVIEWER)
        for agent, count in counts.items():
            left = self._left.get(agent, [])
            assert count <= len(left), f"{count} sessions of {agent}, {len(left)} scripted"
            del left[:count]

    def _archive(self, stdout: str) -> None:
        found = _CONSUMED.search(stdout)
        folder = self.copy / PAIRS
        for number in found[1].split() if found else ():
            (folder / "answered").mkdir(exist_ok=True)
            for name in (f"question_{number}.md", f"answer_{number}.md"):
                (folder / name).rename(folder / "answered" / name)

    def _planted(
        self,
        writer: Sequence[Mapping[str, object]],
        architecture: Sequence[Mapping[str, object]],
        parity: Sequence[Mapping[str, object]],
        cut: Cut | None = None,
    ) -> tuple[list[str], Path]:
        argv, calls_log = super()._planted(writer, architecture, parity, cut)
        if self._qa:
            at = argv.index("--")
            argv[at:at] = ["--remote-skipped", "qa"]
        return argv, calls_log

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        assert set(returns) == {WRITER, ARCHITECTURE, PARITY}
        agents = (IMPLEMENTER, LAYER_REVIEWER, UI_WRITER, FIX_PLAN_WRITER)
        later = {
            agent.partition(":")[2]: self._entries(agent)
            for agent in (*agents, DOCS_WRITER, DOCS_REVIEWER, STATISTICS_WRITER)
        }
        cli = super()._plant_cli(folder, calls_log, {**returns, **later}, None)
        if cut is not None:
            # In front of the whole CLI: the one planted above answers the screen before any cut.
            ends = f'{self._cut(folder, cut)}exec {shlex.quote(str(cli))} "$@"\n'
            cli = folder / "cut-cli"
            cli.write_text(_SHEBANG + ends, encoding="utf-8")
            cli.chmod(0o755)
        # The recorder logs what follows the three words of the command it becomes.
        command = ("/usr/bin/env", "bash", str(cli))
        recorder = (sys.executable, "-c", SESSION_RECORDER, str(self._launched), *command)
        recorded = folder / "recorded-cli"
        recorded.write_text(f'{_SHEBANG}exec {shlex.join(recorder)} "$@"\n', encoding="utf-8")
        recorded.chmod(0o755)
        return recorded


def _commit_name(kind: CommitName) -> str:
    if isinstance(kind, GateCommit):
        return f"test-fix-{kind.j}" + ("" if kind.k is None else f"-{kind.k}")
    if isinstance(kind, UiPass):
        return f"ui-pass-{kind.test}"
    if isinstance(kind, UiFindings):
        return f"ui-findings-{kind.j}" + ("" if kind.k is None else f"-{kind.k}")
    return f"finding-{kind}" if isinstance(kind, int) else kind.replace("/", "-")


def _ended_walk(flow: str) -> WalkState:
    graph = json.loads((FLOWS / f"{flow}.graph.json").read_text(encoding="utf-8"))
    (node, binding), *_ = [
        (name, each["binding"])
        for name, each in graph["nodes"].items()
        if each["kind"] == "terminal"
        and graph["vocabulary"]["bindings"][each["binding"]]["primitive"] == "end"
    ]
    return WalkState(
        flow=flow,
        node=node,
        awaiting="done",
        pending=End(binding=binding, node=node, reports=(), passed=()),
        counters={},
        round_numbers={},
        open_round=None,
        prompts={},
        reports={},
        skipped={},
    )


def screened_line(path: str, text: str) -> str:
    return f"  - screened: {path} sha256={hashlib.sha256(text.encode('utf-8')).hexdigest()}"


def round_index(number: int) -> str:
    return INDEX if number == 1 else f"{INDEX.removesuffix('.md')}_{number}.md"


def writes_round_plan(
    n: int = 0,
    *,
    findings: int = 1,
    fixes: Sequence[Fix] = (),
    lessons: str | None = None,
    number: int = 1,
) -> AgentAnswer:
    """`findings` counts the findings of a plan without `fixes`, each `[x]`. `lessons` is the whole
    text the writer leaves in the lessons ledger."""
    index = round_index(number)
    if fixes:
        severities = Counter(each.severity for each in fixes)
        writes = {
            path: text.replace("\n\n", f"\n\nDraft {n}.\n\n", 1)
            for path, text in plan_files(*fixes, number=number).items()
        }
    else:
        severities = Counter({"Must Fix": findings})
        planned = [Finding(k, f"Fix {k}") for k in range(1, findings + 1)]
        writes = index_and_findings(index, "User-review fix plan", planned, n, ())
        writes[index] = writes[index].replace(". [ ] **", ". [x] **")
    if n:
        writes[revision_note(n, number=number)] = f"- Revision {n}\n"
    if lessons is not None:
        writes[LESSONS] = lessons
    document: dict[str, object] = {
        "outcome": "returned",
        "fix_plan_file": index,
        "fix_plan_dir": f"{index.removesuffix('.md')}/",
        "valid_must_fix": severities["Must Fix"],
        "valid_should_fix": severities["Should Fix"],
        "valid_nice_to_have": severities["Nice to Have"],
        "invalid": 0 if severities.total() else 1,
    }
    return AgentAnswer(document, writes)


def revision_note(n: int, *, number: int = 1) -> str:
    return _NOTE.format(number=number, n=n)


def gate_file(agent: str, n: int = 0, *, number: int = 1) -> str:
    return f"{_GATE_FOLDERS[agent].format(number=number)}/review_{n}.md"


def gate(
    agent: str, n: int = 0, *, passed: bool = True, text: str | None = None, number: int = 1
) -> AgentAnswer:
    """The answer of `agent` in review round `n`; `text` is the whole review file."""
    findings = gate_file(agent, n, number=number)
    document: dict[str, object] = {"outcome": "PASS", "findings_file": findings}
    if not passed:
        document |= {"outcome": "FAIL", "must_fix_count": 1}
    body = PASS_BODY if passed else FAIL_BODY
    return AgentAnswer(document, {findings: body if text is None else text})


def fix_review_file(k: int, n: int = 0) -> str:
    return _FIX_REVIEW.format(state_dir="state", branch="feat_x", k=k, n=n)


def reviews_fix(
    k: int, n: int = 0, *, passed: bool = True, layer: str | None = None, saved: bool = True
) -> AgentAnswer:
    """`LAYER_REVIEWER`'s answer about finding `k`; `n` counts on over the finding's layers. A
    file with no `layer` in its title is, once failed, every layer's. With `saved` false the answer
    names its review file and writes none."""
    return _reviews_a_fix(fix_review_file(k, n), k, n, passed=passed, layer=layer, saved=saved)


def _reviews_a_fix(
    findings: str, k: int, n: int, *, passed: bool, layer: str | None, saved: bool
) -> AgentAnswer:
    document: dict[str, object] = {"outcome": "PASS", "findings_file": findings}
    if not passed:
        document |= {"outcome": "FAIL", "must_fix_count": 1}
    title = "" if layer is None else f"# {layer} review — finding {k} — iteration {n}\n\n"
    body = title + (PASS_BODY if passed else FAIL_BODY)
    return AgentAnswer(document, {findings: body} if saved else {})


def gate_key(number: int = 1) -> str:
    """The gates' key of round `number`, for `task_planning_run.py`'s answers about a test fix
    plan."""
    return f"review_{number}"


def gate_fix_review_file(k: int, n: int = 0, *, j: int = 1, number: int = 1) -> str:
    label = ROUND.format(gate_key=gate_key(number), j=j)
    return f"state/test_fix_point_reviews/feat_x_{label}/item_{k}/review_{n}.md"


def reviews_test_fix(
    k: int,
    n: int = 0,
    *,
    j: int = 1,
    number: int = 1,
    passed: bool = True,
    layer: str | None = None,
    saved: bool = True,
) -> AgentAnswer:
    """`reviews_fix` about fix `k` of gate round `j` of round `number`."""
    findings = gate_fix_review_file(k, n, j=j, number=number)
    return _reviews_a_fix(findings, k, n, passed=passed, layer=layer, saved=saved)


def reviews_test_round_fix(
    n: int, i: int = 0, *, folder: int = 1, passed: bool = True, layer: str | None = None
) -> AgentAnswer:
    """`reviews_fix` about the finding at place `n` of the list in test round folder `folder`, `i`
    counting on over the finding's layers."""
    name = "feat_x_qa_review" + ("" if folder == 1 else f"_{folder}")
    findings = f"state/qa_review_point_reviews/{name}/item_{n}/review_{i}.md"
    return _reviews_a_fix(findings, n, i, passed=passed, layer=layer, saved=True)


def updates_ui_tests(
    writes: Mapping[str, str] | None = None, *, deletes: Sequence[str] = ()
) -> AgentAnswer:
    """`UI_WRITER`'s answer that the plan is up to date, once it changed these files, if any."""
    return replace(writes_ui_tests(), writes=dict(writes or {}), deletes=deletes)


def updates_statistics(
    text: str | None = "# Statistics\n\nAfter the review.\n",
) -> AgentAnswer:
    """`STATISTICS_WRITER`'s answer after a round of one issue. With `None` it wrote no file."""
    return writes_statistics(text, issues=1)


def finds_no_ui(reason: str) -> AgentAnswer:
    return AgentAnswer({"outcome": "no_ui", "reason": reason})


def asks_about_ui_tests(*questions: str, writes: Mapping[str, str] | None = None) -> AgentAnswer:
    """`UI_WRITER`'s questions; an edit it made first, `writes`, is one it names the index of."""
    asked = asks(*questions)
    if not writes:
        return asked
    return replace(asked, document={**asked.document, "ui_test_index": UI_INDEX}, writes=writes)
