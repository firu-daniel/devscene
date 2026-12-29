"""The rule this module exists to enforce: the suites that drive a task run's start, planning,
implementation, reviews, gates, documentation phase and closing steps end to end share one planted
run, over the real graphs, the real `plugin/` and the real screen script, whose commits are real
ones of the paths `unit-commit-lib.sh` gives them: `ucl_artifact` an artifact's, `ucl_stage_set` a
task's and a finding's, `ucl_index_kind` a review's. An agent launched more often than scripted, or
a commit of anything else, fails its case.

`TaskPlanningRun` plants, under `tmp_path`: the run copy `copy`, a git repository on `feat_x` with
the configuration, an ignore file for the run's own state and the task prompt committed; and the
main checkout `main`, with the same configuration, the commit wrapper and the restore script below,
a screen script that hands every call to the real one, and `drive_scripts.py`'s push fake. There is
no ledger yet. The configuration's layers are `app`, at `app`, and the catch-all `general`.
- With `docs`, `phases.docs` is on and `docs.root` is `docs`. The first commit then holds
  `docs_drive_run.py`'s `BASE_DOCUMENTS` too, and with `index` its `BASE_INDEX` at `INDEX`; `main`
  stands at it, and the branch's next commit changes the files `changed` names. Without a name the
  branch needs no survey.
- `writes_plan` lists one task already `[x]`, so the run ticks `A` and no implementer goes out. With
  `tasks`, the list is those, open. `implements` is an implementer's answer.
- `commit_plan` puts such a plan in the run copy as one commit, with the ledger of a run without the
  QA phase at `A`, so nothing is planned or screened before the first task.
- `commit_implementation` puts a plan whose one task is `[x]` there the same way, with `A` ticked,
  so the first agent out is a reviewer.
- `commit_reviews` puts the same there with every review clean and every entry up to `C2f` ticked,
  so the first thing a drive starts is a gate round.
- `commit_gates` puts the same there with `G` ticked too, so with `docs` the first agent out is the
  survey's.
- `commit_docs` puts the same there with every entry up to `Dd` resolved, so with `closes` the first
  agent out is the statistics writer.
- Each ledger planted so has `Ds` to `D` ticked, so a run that starts from it ends after `Dd`:
  `drive(until="Dd")` hands off instead of stopping. With `Do` ticked at `HEAD`, each typed call
  that has observations commits them at its end.
- With `closes` those entries are open, and the branch is cut from a `main`, since the closing
  observations read the commits since it.
- With `tests_open`, `commit_implementation` and `commit_reviews` plant the ledger's `E` open, as a
  run with the QA phase on has it. A typed run with no UI-test plan ticks it and goes on to the
  gates; a headless one skips it.
- `with_ui_tests` commits `fake_interactive_tests.py`'s plan, one open test per title, and the
  configuration with that module's dev server in it, as `ui tests`. The server is gone when its
  block ends. Inside the block a typed call waits up to `_SERVER_CALL_SECONDS` for a server or a
  gate round, so no `wait` comes of a server that is slow to start. `UI_TESTER` is the agent that
  plays the tests, and `answers_in_a_terminal` takes its answers as `tests`.
- `finds_no_ui` is the UI-test plan writer's answer that the branch needs no plan.
- `gates` gives the run copy's gate script the rounds it plays from here on, `ends`, `runs_on` or
  `refuse` of `fake_launcher.py`, and the main checkout's launcher the steps it plays before it
  answers `in-session`. Both are there from the start with nothing scripted, and a round nobody
  scripted is refused. `finish_round` ends a round that runs on, and `starts` is the label of each
  round started. Git ignores the gate script and its lane, so neither is in a commit or a status.
- `writes_fix_plan` is the test fix plan writer's answer, with findings or with none to fix;
  `asks` its questions, `checks_fix_plan` its reviewer's, and `blocks` any agent's blocker. The
  plan and its reviews are a task run's, or with a `gate_key` those of that key's gate rounds.
- `surveys_documents` and `surveys_nothing` are the survey's answer, `writes_document` a writer's
  and a reviser's, and `reviews_document` a document's reviewer's: passed, or failed with its
  findings, and with the documents it `missed`. `finds_docs_off` is any of them that reports the
  phase off, and `blocks` serves them too.
- `writes_statistics` is the statistics writer's answer that it wrote the file, given with no file
  when the text is `None`, and with `issues` the answer after a user review that raised so many.
  `writes_no_statistics` is its `not_written`.
- `checks` are end-of-run checks, configured and scripted in the main checkout alone.
- A poll of a gate round takes no time, and a typed call ends at the first one that finds the round
  running.
- `reviews` is the answer of one of the four reviewers of the implemented branch: clean or with
  findings, and with questions. `checks` is `REVIEW_CHECKER`'s about the code review or the skeptic
  review, passed or failed.
- With `main_checkout`, `copy` is the main checkout too: one checkout, its scripts committed with
  the rest.
- The wrapper takes subjects, paths and both ticks from the real `unit-commit-lib.sh`. It leaves a
  file staged before the call out of the commit, and answers exit `3` with nothing staged.
  - For an artifact it skips a path that does not exist, and ticks the entry `--flip` names unless
    it is ticked.
  - `statistics`, `clarification-digest` and `run-summary` take no `--path`. `end-of-run-fixes`
    takes at least one, and commits a deleted file as deleted.
  - `--hold-workflows` is taken with an artifact and changes nothing: `hold_pushes` alone decides.
  - `docs-targets` takes records under the state directory as `--path`, and `docs-document` the
    document and then such records. A document that is no regular file is refused, and its subject
    is `ucl_document_subject`'s, `update` when `HEAD` has the document.
  - For `--unit task` and `--unit review_item` it commits every change but those `--leave-out`
    lists, the observations and the run reports, deletions included, with the body record the task's
    or the finding's file gives. With `--require-work` and no work file it answers exit `5`, with
    nothing ticked.
  - For `--unit review_plan_file` it commits what changed of the index, its findings folder and the
    `--extra` folder, less what `--leave-out` lists, and the ledger once `--flip` names an entry.
  - The last two take a review's index, a test fix plan's or a round's of the interactive tests,
    whose finding the session itself fixes and commits.
  - For `--unit ui_test_pass` it ticks the test and commits the UI-test index and the `--extra`
    file, which must be there, and nothing else.
- The restore script answers `restored: none` and changes nothing. After `restore_at_start` it has
  the real `restore-run-copy.sh`'s effect: every file outside the state directory is put back to
  `HEAD`, and the untracked ones are removed.
- The main checkout's `run-summary.sh` takes `write feat_x` alone and refuses any other call with
  exit `1`. It appends a `## Task run` section to `SUMMARY`, after a title when there is no file,
  unless the file has one, and prints the section. That holds the number of commits up to `HEAD` and
  the mark of `E`. While `fail_summary_script` holds, it exits `2` and changes nothing.
- `kill_at_commit` makes the next commit of the kind named, and of its round, its task's or
  finding's number or its ledger entry, end the process that asked for it with `SIGKILL`, once:
  before anything is ticked or staged, with `ticked` once a task's, a finding's, a review's or a
  closing step's tick is made and nothing staged, or right after the commit landed. A test fix
  plan's commit and its fixes' are named by their gate round too, the list of a failed round of the
  interactive tests by its round, a passed test's by the test's number, a document's by its path,
  and the target list's own by its number: `1` until the branch has one.
- `refuse_commits` makes the wrapper refuse every commit until it is called with `False`, and
  `hold_pushes` makes the push fake hold every push the same way. A commit of the documentation
  phase, of a closing step or of the end-of-run fixes asked for with its push then answers
  `pushed: held`.
- `fail_next_push` makes the next commit of one kind that lands and is pushed answer
  `pushed: failed`.
- `refuse_next_commits` makes it refuse the next calls of one kind, as many as given, and lets the
  one after them through.
- `drive` runs `devscene-run-driver --engine task` once in this process, `qa` remote-skipped when
  that phase is on, as the watcher passes it. It stops once the ledger entry `until` is ticked: `A`,
  where the implementation ends, `C2f`, where the reviews do, `G`, where the gates do, or, with
  `docs`, `Dd`, where that phase does. With `D` nothing stops it: it goes on through the closing
  steps and the end-of-run checks to the run's end.
- A headless drive's log is where the watcher puts it, under `state/autonomous_logs` of the main
  checkout, so each route finds the observations the other left. Git ignores that folder and
  `state/scratch`, which holds the session's notes, in either checkout.
- Inside `stops_after`, the wrapper writes the `STOP` file once a commit landed with that entry
  ticked or skipped, which is how `drive` stops and how a typed run is stopped before the gates.
- `drive_until_killed` runs the driver as a process of its own, which must die of `SIGKILL`: at the
  commit `kill_at_commit` named, at a round that `runs_on(kills_driver=True)`, or at `cut`. With a
  `cut` it is the first drive of its script.
- `script` gives the agents their answers from here on, which every later `drive` goes on taking in
  order. The screen's reviewer answers `SAFE` each time.
- `started` is every session in launch order; a stand-in that plays the agents adds its own.
- `outcome_of` is what a run did and left, a `RecordedRun` planted elsewhere included, in values two
  runs planted at different places share: the run copy's path reads `<copy>` and the main checkout's
  `<main>`. A full id of a commit of the branch reads `<commit n>`, its place among the commits that
  hold no improvement observations; one that holds them has the place of the commit before it.
  - The target list, the needs-review register and the documents' reviews are in `files`, and so are
    the documents.
  - Agents of one round of the plan go out together, so `prompts` holds one group per set, each
    sorted.
  - The improvement observations are apart from everything else, in `observations`.
  - The statistics and the digest are in `files` and in each commit's tree. The run summary is apart
    from both, in `summary`, since what its section counts may differ between the routes.
  - A pair counts the same before and after it is archived, which the watcher does for a headless
    run.
- `assert_same_outcome` compares two outcomes field by field, a prompt by its whole text and a
  commit by its whole tree, the target list in it by its text. `with_qa_skipped` is a terminal run's
  outcome with the ledger a headless run has when the QA phase is on: `E` at `[-]` and
  `remote-skipped:` at `qa`, where the terminal has `E` open, or ticked once no test was left, and
  says `none`. It fails when either line is not there once. A user-review round's `entry` is `R4`.
- `set_aside_copies` is what a session kept of the interrupted tasks or fixes it put back.
- `forbid_agent_cli` puts an agent CLI first on `PATH` that notes each call in the file returned.

Deliberately not covered:
- A process table: `with_ui_tests` plants none, so where `ps` is refused a dev server outlives its
  round, the next round uses it again, and the run notes that it could not be checked.
- The push after the commit of `until`: a headless drive meets the `STOP` file before it.
- What each route prints or logs on the way.
- What the real commit and restore scripts refuse: the `cli` suite's.
- A gate round's process, which a halt would end: a round that runs on is files alone.
"""

import contextlib
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from pathlib import Path
from typing import Final, Protocol, TypeAlias

import pytest

import fake_claude
import fake_interactive_tests
import fake_launcher
import fake_planning_agent
from devscene_flow_host.commands.run_driver import main
from devscene_flow_host.host.ledger_creation import render_ledger
from docs_catalog_drive_run import (
    FLOWS,
    SAFE,
    SCREEN_REVIEWER,
    ScriptedAnswer,
    Session,
    scripted_answers,
)
from docs_catalog_drive_run import reviews as _document_review
from docs_drive_run import BASE_DOCUMENTS, BASE_INDEX, PRODUCT, surveys, writes
from drive_scripts import (
    RESTORE_SCRIPT,
    plant_drive_scripts,
    push_stdout_path,
    pushed,
    run_digest,
    set_push_stdout,
)
from fake_launcher import LauncherStep, Verdict
from observed_run import PlantedCheck
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from session_events import return_block

PLAN_WRITER: Final = "devscene:task-plan-writer"
PARITY_REVIEWER: Final = "devscene:business-parity-reviewer"
ARCHITECTURE_REVIEWER: Final = "devscene:architecture-reviewer"
PLAN_REVIEWER: Final = "devscene:task-plan-reviewer"
UI_WRITER: Final = "devscene:ui-tests-plan-writer"
UI_REVIEWER: Final = "devscene:ui-tests-plan-reviewer"
IMPLEMENTER: Final = "devscene:layer-implementer"
BRANCH_REVIEWER: Final = "devscene:branch-reviewer"
SKEPTIC_REVIEWER: Final = "devscene:skeptic-reviewer"
REVIEW_CHECKER: Final = "devscene:review-plan-reviewer"
# Its plan is reviewed by the architecture reviewer.
FIX_PLAN_WRITER: Final = "devscene:test-fix-plan-writer"
STATISTICS_WRITER: Final = "devscene:statistics-plan-writer"
UI_TESTER: Final = "devscene:qa-tester"

PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
LEDGER: Final = "state/flow_progress/feat_x_progress.md"
STORY: Final = "state/story_plans/feat_x_story_plan.md"
TASK: Final = "state/task_plans/feat_x/task_1_plan.md"
TASK_FILE: Final = "state/task_plans/feat_x/task_{k}_plan.md"
REVISION_NOTE: Final = "state/plan_revisions/feat_x/task_plan_revision_{n}.md"
UI_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
UI_TEST: Final = "state/ui_test_plans/feat_x/ui_test_1.md"
REPORTS: Final = "state/run_summaries/feat_x_reports.json"
OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
STATISTICS: Final = "state/branch_statistics/feat_x/statistics.md"
DIGEST: Final = "state/clarification_digests/feat_x.md"
SUMMARY: Final = "state/run_summaries/feat_x.md"
PAIRS: Final = "state/clarifications/feat_x"
DOCS_LIST: Final = "state/docs_catalog/feat_x_doc_targets.md"
INDEX: Final = "docs/INDEX.md"
_SET_ASIDE: Final = "state/scratch/set-aside-feat_x"
_REVIEW_FOLDERS: Final[Mapping[str, str]] = {
    PARITY_REVIEWER: "state/business_parity_reviews/feat_x",
    ARCHITECTURE_REVIEWER: "state/architecture_reviews/feat_x",
    PLAN_REVIEWER: "state/task_plan_reviews/feat_x",
    UI_REVIEWER: "state/ui_test_plan_reviews/feat_x",
}
# The node that hands a reviewer of the implemented branch out, in each review's graph.
REVIEW_NODE: Final = "generate"
# Each review of the implemented branch by its reviewer: the index without `.md`, which is the
# findings folder too.
_BRANCH_REVIEWS: Final[Mapping[str, str]] = {
    PARITY_REVIEWER: "state/business_parity_branch_reviews/feat_x_parity_review",
    ARCHITECTURE_REVIEWER: "state/architecture_branch_reviews/feat_x_arch_review",
    BRANCH_REVIEWER: "state/code_reviews/feat_x_code_review",
    SKEPTIC_REVIEWER: "state/skeptic_reviews/feat_x_skeptic_review",
}
_CHECK_FOLDERS: Final[Mapping[str, str]] = {
    BRANCH_REVIEWER: "state/review_plan_reviews/feat_x",
    SKEPTIC_REVIEWER: "state/skeptic_review_plan_reviews/feat_x",
}
# What `unit-commit-lib.sh` → `ucl_index_kind` calls their indexes, and a test fix plan's.
_REVIEW_KINDS: Final = ("parity_review", "arch_review", "code_review", "skeptic_review")
_FIX_PLAN_KIND: Final = "test_fix"
_TEST_ROUND_KIND: Final = "qa_review"
_TEST_PASS_UNIT: Final = "ui_test_pass"
_SERVER_CALL_SECONDS: Final = 60
# A gate round's label, its test fix plan without `.md`, and the folder of that plan's reviews.
ROUND: Final = "{gate_key}_round_{j}"
_TASK_GATES: Final = "task"
_FIX_PLAN: Final = f"state/test_fix_plans/feat_x_{ROUND}"
_FIX_PLAN_REVIEWS: Final = f"state/test_fix_plan_reviews/feat_x_{ROUND}"
_GATES: Final = (PARITY_REVIEWER, ARCHITECTURE_REVIEWER, PLAN_REVIEWER)
_LIST_HEADING: Final = "\n## Phase 2 Readiness — Ordered Fix List\n\n"
# How the story index of a plan with nothing left to implement ends.
CLOSED_LIST: Final = f"{_LIST_HEADING}1. [x] **Task 1** — one _(layer: general)_\n"

# Every row of the task engine, in order.
_RUN_FLOWS: Final = (
    "task_setup",
    "task_plan_writing",
    "task_implementation",
    "task_parity_review",
    "task_architecture_review",
    "task_branch_review",
    "task_skeptic_review",
    "task_interactive_tests",
    "task_interactive_test_fixes",
    "task_run_gates",
    "task_docs_survey",
    "task_branch_statistics",
    "task_improvement_observations",
    "task_clarification_digest",
    "task_run_complete",
)
_DOCS_KINDS: Final = ("docs-targets", "docs-document")
# The closing steps' entries, and the kinds of the commits that hold a step's file and its tick.
_CLOSING_ENTRIES: Final = ("Ds", "Do", "Dc", "D")
_CLOSING_KINDS: Final = ("statistics", "observations", "clarification-digest", "run-summary")
_COMMIT_ID: Final = re.compile(r"\b[0-9a-f]{40}\b")
_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_BRANCH: Final = "feat_x"
_CONFIG: Final = "devscene.config.json"
IGNORED: Final = (
    "state/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\nstate/scratch/\n"
    "state/PAUSE*\nstate/STOP\nstate/test_run_logs/\nstate/autonomous_logs/\n"
)
_RUN_LOG: Final = "state/autonomous_logs/feat_x.log"
_SCRIPTS_DIR: Final = "bin"
_IGNORED_GATE_SCRIPT: Final = "/bin/run-test-suite.sh\n"
_DRIVER: Final = (sys.executable, "-m", "devscene_flow_host.commands.run_driver")
_DEADLINE_SECONDS: Final = 60.0
HOLD: Final = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
    "push-branch.sh: held workflow path: .github/workflows/ci.yml\n"
)
_KILL_BEFORE: Final = "before"
_KILL_TICKED: Final = "ticked"
_KILL_AFTER: Final = "after"
# Called as `--repo <copy> --artifact <kind> [<flag> <value>]… [--push [--hold-workflows]]`, or as
# `--repo <copy> --unit <unit> --plan <index> [--leave-out <list>]` with, for `task` and
# `review_item`, `--id <k> [--require-work]` and, for `review_plan_file`, `[--extra <folder>]
# [--flip <entry>]`, or as `--repo <copy> --unit ui_test_pass --plan <index> --id <k>
# --extra <file>`.
_WRAPPER: Final = (
    '. "$lib"\n'
    'repo="$2"; form="$3"; kind="$4"; asked="${*:3}"; shift 4\n'
    'number=""; entry=""; flip=""; plan=""; leave_out=""; extra=""; require_work=no; pushed=no\n'
    "given=(); records=()\n"
    'while [ "$#" -gt 0 ]; do\n'
    '  case "$form $1" in\n'
    '    "--artifact --round" | "--unit --id") number="$2"; shift ;;\n'
    '    "--artifact --entry") entry="$2"; shift ;;\n'
    '    "--artifact --flip" | "--unit --flip") flip="$2"; shift ;;\n'
    '    "--unit --extra") extra="$2"; shift ;;\n'
    '    "--artifact --path") given+=("$2"); shift ;;\n'
    '    "--artifact --push") pushed=yes ;;\n'
    '    "--artifact --hold-workflows") ;;\n'
    '    "--unit --plan") plan="$2"; shift ;;\n'
    '    "--unit --leave-out") leave_out="$2"; shift ;;\n'
    '    "--unit --require-work") require_work=yes ;;\n'
    '    *) kind="" ;;\n'
    "  esac\n"
    "  shift\n"
    "done\n"
    'index=""; folder=""; word=Finding; named="$kind"\n'
    'if [ "$form" = --unit ] && ucl_index_kind state "$plan"; then\n'
    '  index="$UCL_KIND"; folder="$UCL_FINDINGS_DIR"\n'
    "fi\n"
    'gate_round=""\n'
    f'if [ "$index" = {_FIX_PLAN_KIND} ]; then\n'
    '  gate_round="${plan##*_round_}"; gate_round=" ${gate_round%.md}"\n'
    f'elif [ "$index" = {_TEST_ROUND_KIND} ]; then\n'
    f'  gate_round="${{plan%/*}}"; gate_round="${{gate_round##*_{_TEST_ROUND_KIND}}}"\n'
    '  gate_round="${gate_round#_}"; gate_round=" ${gate_round:-1}"\n'
    "fi\n"
    'case "$form $kind${index:+ $index}" in\n'
    '  "--unit task story") word=Task; folder=""\n'
    f'    if [ "$plan$flip$extra" != {STORY} ]; then kind=""; fi ;;\n'
    '  *" user_review") kind="" ;;\n'
    f'  "--unit {_TEST_PASS_UNIT} ui_test")\n'
    '    if [ -z "$number" ] || [ -z "$extra" ] || [ -n "$flip$leave_out" ] \\\n'
    '      || [ "$require_work" = yes ]; then kind=""; fi ;;\n'
    f'  "--unit review_item "*_review | "--unit review_item {_FIX_PLAN_KIND}")\n'
    '    named="$index$gate_round"\n'
    '    if [ -z "$number" ] || [ -n "$flip$extra" ]; then kind=""; fi ;;\n'
    f'  "--unit review_plan_file "*_review | "--unit review_plan_file {_FIX_PLAN_KIND}")\n'
    '    named="$index$gate_round"\n'
    '    if [ -n "$number" ] || [ "$require_work" = yes ]; then kind=""; fi ;;\n'
    '  "--artifact ledger" | "--artifact ledger-flip" | "--artifact plan-round") ;;\n'
    '  "--artifact ui-test-plan" | "--artifact task-plan" | "--artifact rescreened-input") ;;\n'
    '  "--artifact plan-round-partial" | "--artifact run-reports" | "--artifact graph-hash") ;;\n'
    '  "--artifact observations") ;;\n'
    '  "--artifact statistics" | "--artifact clarification-digest" | "--artifact run-summary")\n'
    '    if [ "${#given[@]}" -gt 0 ]; then kind=""; fi ;;\n'
    '  "--artifact end-of-run-fixes")\n'
    '    if [ "${#given[@]}" -eq 0 ]; then kind=""; fi ;;\n'
    '  "--artifact docs-targets")\n'
    f"    ucl_artifact docs-targets state {_BRANCH} || exit 2\n"
    '    made="$(git -C "$repo" log --format=%s | grep -cxF -- "$UCL_SUBJECT")"\n'
    '    named="docs-targets $((made + 1))"; records=("${given[@]}") ;;\n'
    '  "--artifact docs-document")\n'
    '    named="docs-document ${given[0]}"; records=("${given[@]:1}")\n'
    '    if [ "${#given[@]}" -eq 0 ]; then kind=""; fi ;;\n'
    '  *) kind="" ;;\n'
    "esac\n"
    'for record in "${records[@]}"; do\n'
    '  case "$record" in state/*) ;; *) kind="" ;; esac\n'
    "done\n"
    'if [ -z "$kind" ]; then\n'
    '  printf \'%s\\n\' "$asked" >>"$refused"; echo "error: unexpected call $asked"; exit 1\n'
    "fi\n"
    'killed=""\n'
    'if [ -e "$refuses" ]; then echo "error: this commit is refused"; exit 1; fi\n'
    'refusals="$refuses_next.${named%% *}"\n'
    'if [ -e "$refusals" ]; then\n'
    '  left="$(cat "$refusals")"\n'
    '  if [ "$left" -gt 1 ]; then echo "$((left - 1))" >"$refusals"; else rm "$refusals"; fi\n'
    '  echo "error: this commit is refused"; exit 1\n'
    "fi\n"
    # A closing step's own commit has a tick, and the observations' other ones have none.
    'case "$kind${flip:+ +tick} $pushed" in\n'
    '  "docs-targets yes" | "docs-targets +tick yes" | "docs-document yes" | "ledger-flip yes" \\\n'
    '    | "statistics +tick yes" | "observations +tick yes" | "run-summary +tick yes" \\\n'
    '    | "clarification-digest +tick yes" | "end-of-run-fixes yes")\n'
    '  if grep -q "holding the push" "$push_answer"; then pushed=held; fi ;;\n'
    "esac\n"
    f"for at in {_KILL_BEFORE} {_KILL_TICKED} {_KILL_AFTER}; do\n"
    '  commit="$at $named${number:+ $number}${entry:+ $entry}"\n'
    '  if [ "$(cat "$kill_at" 2>/dev/null)" = "$commit" ]; then\n'
    '    killed="$at"; rm "$kill_at"\n'
    "  fi\n"
    "done\n"
    f'if [ "$killed" = {_KILL_BEFORE} ]; then kill -9 "$PPID"; exit 1; fi\n'
    'cd "$repo" || exit 1\n'
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    'flipped=none; ticked=none; index_only=""; paths=(); messages=()\n'
    "flip_entry() {\n"
    f'  ucl_ledger_entry {LEDGER} "$flip" || exit 1\n'
    '  if [ "$UCL_LEDGER_STATE" = done ]; then\n'
    '    flipped="already-[x]: $UCL_LEDGER_LINE — not flipped by this call"\n'
    "  else\n"
    f'    ucl_ledger_tick {LEDGER} "$UCL_LEDGER_LINENO" || exit 1\n'
    f'    ucl_ledger_entry {LEDGER} "$flip" || exit 1\n'
    '    flipped="$UCL_LEDGER_LINE"\n'
    "  fi\n"
    "}\n"
    "artifact() {\n"
    f'  ucl_artifact "$kind" state {_BRANCH} "$number" "" "$entry" || exit 2\n'
    '  if [ "$kind" = docs-document ]; then\n'
    '    local document="${given[0]}" word=new\n'
    '    if [ ! -f "$document" ] || [ -L "$document" ]; then\n'
    "      echo \"error: refusing to commit: --path '$document' is not a regular file\"; exit 1\n"
    "    fi\n"
    '    if g cat-file -e "HEAD:$document" 2>/dev/null; then word=update; fi\n'
    '    ucl_document_subject "$word" "$document" "$document" || exit 1\n'
    "  fi\n"
    '  messages=(-m "$UCL_SUBJECT")\n'
    f'  if [ -n "$flip" ]; then flip_entry; UCL_PATHS+=({LEDGER}); fi\n'
    '  for path in "${UCL_PATHS[@]}" "${given[@]}"; do\n'
    '    if [ -e "$path" ] || [ "$kind" = end-of-run-fixes ]; then paths+=("$path"); fi\n'
    "  done\n"
    "}\n"
    "review() {\n"
    '  [ -f "$plan" ] || { echo "error: no $plan"; exit 1; }\n'
    f"  ucl_review_kind_subject {_BRANCH} || exit 1\n"
    '  messages=(-m "$UCL_SUBJECT"); UCL_LEAVE_OUT=()\n'
    '  if [ -n "$leave_out" ]; then ucl_read_leave_out "$leave_out" || exit 1; fi\n'
    '  local of=(-- "$plan" "$folder" ${extra:+"$extra"})\n'
    "  while IFS= read -r -d '' path; do\n"
    '    if [ "$path" = "$plan" ] || ! ucl_left_out "$path"; then paths+=("$path"); fi\n'
    '  done < <(g diff --name-only -z --no-renames HEAD "${of[@]}"\n'
    '    g ls-files -z --others --exclude-standard "${of[@]}")\n'
    f'  if [ -n "$flip" ]; then flip_entry; paths+=({LEDGER}); fi\n'
    "}\n"
    # The entry `ucl_entry_find` found last, a `$1`.
    "tick_entry() {\n"
    '  if [ "$UCL_ENTRY_STATE" = done ]; then\n'
    '    ticked="already-[x]: $UCL_ENTRY_LINE — not flipped by this call"\n'
    "  else\n"
    '    ucl_tick "$plan" "$UCL_ENTRY_LINENO" && ucl_entry_find "$plan" "$1" "$number" || exit 1\n'
    '    ticked="$UCL_ENTRY_LINE"\n'
    "  fi\n"
    "}\n"
    "test_pass() {\n"
    '  [ -f "$extra" ] || { echo "error: no $extra"; exit 1; }\n'
    '  ucl_entry_find "$plan" Test "$number" || { echo "error: no Test $number"; exit 1; }\n'
    f'  ucl_ui_pass_subject "$number" {_BRANCH} || exit 1\n'
    '  messages=(-m "$UCL_SUBJECT"); paths=("$plan" "$extra")\n'
    "  tick_entry Test\n"
    "}\n"
    # A task's or a finding's.
    "item() {\n"
    '  local work line state detail cause already=""\n'
    '  ucl_entry_find "$plan" $word "$number" || { echo "error: no $word $number"; exit 1; }\n'
    '  line="$UCL_ENTRY_LINE"; state="$UCL_ENTRY_STATE"\n'
    f'  ucl_detail_file "$index" state {_BRANCH} "$number" "$plan" || exit 1\n'
    '  detail="$UCL_OUT"\n'
    # With no template, macOS's `mktemp` ignores `TMPDIR`.
    '  work="$(mktemp -d "${TMPDIR:-/tmp}/task-commit.XXXXXX")" || exit 1\n'
    # Expanded now: the variable is gone once the function returned.
    "  trap \"rm -rf '$work'\" EXIT\n"
    "  { g diff --name-status -z --no-renames HEAD && printf -- '--others\\0' \\\n"
    '    && g ls-files -z --others --exclude-standard; } >"$work/listing" || exit 1\n'
    '  UCL_STAGE_FILE="$work/stage"\n'
    '  ucl_stage_set "$work/listing" "$plan" "" "$detail" "$folder" \\\n'
    f'    {OBSERVATIONS} {REPORTS} "$leave_out" || exit 1\n'
    '  if [ "$state" = done ] && [ "$UCL_CHANGED_COUNT" -eq 0 ]; then return; fi\n'
    '  if [ "$UCL_WORK_COUNT" -eq 0 ]; then index_only="$UCL_INDEX_ONLY_SET"; fi\n'
    '  if [ "$require_work" = yes ] && [ -n "$index_only" ]; then\n'
    '    echo "error: --require-work: no work file in the stage set"; exit 5\n'
    "  fi\n"
    '  while IFS= read -r -d \'\' path; do paths+=("$path"); done <"$UCL_STAGE_FILE"\n'
    '  ucl_short_title "$line" && title="$UCL_OUT" && ucl_unit_label "$index" "$number" \\\n'
    f'    && ucl_unit_prefix "$index" {_BRANCH} "" "" \\\n'
    '    && ucl_subject "$UCL_OUT" "$UCL_LABEL" "$title" || exit 1\n'
    '  messages=(-m "$UCL_SUBJECT")\n'
    '  cause=""\n'
    '  if printf \'%s\\n\' "${paths[@]}" | grep -qxF -- "$detail" && [ -f "$detail" ]; then\n'
    '    if ucl_record_cause "$detail" Disposition; then cause="$UCL_OUT"\n'
    '    elif ucl_record_cause "$detail" "Already passing"; then already="$UCL_OUT"; fi\n'
    "  fi\n"
    '  if ucl_body_record "$UCL_TOKEN" "$cause" "$already" "$UCL_WORK_COUNT" \\\n'
    '    "$UCL_INDEX_ONLY_SET"; then messages+=(-m "$UCL_OUT"); fi\n'
    "  tick_entry $word\n"
    "}\n"
    'case "$form $kind" in\n'
    '  "--unit review_plan_file") review ;;\n'
    f'  "--unit {_TEST_PASS_UNIT}") test_pass ;;\n'
    '  "--unit "*) item ;;\n'
    "  *) artifact ;;\n"
    "esac\n"
    f'if [ "$killed" = {_KILL_TICKED} ]; then kill -9 "$PPID"; exit 1; fi\n'
    "staged=()\n"
    'if [ "${#paths[@]}" -gt 0 ]; then\n'
    '  g add -- "${paths[@]}" || exit 1\n'
    '  while IFS= read -r path; do staged+=("$path"); done \\\n'
    '    < <(g diff --cached --name-only --no-renames -- "${paths[@]}")\n'
    "fi\n"
    'if [ "${#staged[@]}" -eq 0 ]; then\n'
    '  echo "error: nothing to commit"\n'
    '  if [ "$pushed" = held ]; then echo "pushed: held"; fi\n'
    "  exit 3\n"
    "fi\n"
    'g commit -q "${messages[@]}" --only -- "${staged[@]}" >&2 || exit 1\n'
    f'if [ "$killed" = {_KILL_AFTER} ]; then kill -9 "$PPID"; exit 1; fi\n'
    'if [ "$pushed" = yes ] && [ -e "$fails_push.$kind" ]; then\n'
    '  rm "$fails_push.$kind"; pushed=failed\n'
    "fi\n"
    f'if [ -e "$stops" ] && grep -q "^- \\[[x-]\\] $(cat "$stops")\\." {LEDGER}; then\n'
    "  : >state/STOP\n"
    "fi\n"
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$(g rev-parse HEAD)" "${messages[1]}"\n'
    'printf \'files_committed: %s\\nplan_flipped: %s\\n\' "${#staged[@]}" "$ticked"\n'
    'printf \'ledger_flipped: %s\\npushed: %s\\n\' "$flipped" "$pushed"\n'
    'if [ -n "$index_only" ]; then\n'
    '  echo "staged: index-only — $index_only was the whole diff; no work file was staged"\n'
    "fi\n"
)
# Called as `write feat_x`, from the run copy.
_SUMMARY_SCRIPT: Final = (
    f'if [ "$*" != "write {_BRANCH}" ]; then\n'
    '  echo "run-summary: unexpected call $*" >&2; exit 1\n'
    "fi\n"
    'if [ -e "$fails" ]; then echo "run-summary: planted failure" >&2; exit 2; fi\n'
    f"file={SUMMARY}; answer=unchanged\n"
    "if ! grep -qx '## Task run' \"$file\" 2>/dev/null; then\n"
    '  answer=written; mkdir -p "$(dirname "$file")" || exit 2\n'
    f'  if [ ! -e "$file" ]; then echo "# Run summary — {_BRANCH}" >"$file"; fi\n'
    f"  tests=\"$(sed -n 's/^- \\[\\(.\\)\\] E\\. .*/\\1/p' {LEDGER})\"\n"
    "  printf '\\n## Task run\\n\\n**Commits:** %s\\n**Interactive tests:** [%s]\\n' \\\n"
    '    "$(git rev-list --count HEAD)" "$tests" >>"$file"\n'
    "fi\n"
    'echo "$answer: $file"\n'
    "sed -n '/^## Task run$/,$p' \"$file\"\n"
)
# Called as `[--job] <copy>`. The untracked files are listed after the tracked ones are back.
RESTORER: Final = (
    "if [ ! -e \"$restores\" ]; then echo 'restored: none'; exit 0; fi\n"
    'cd "${*: -1}" || exit 1\n'
    "outside=(-- . ':(top,exclude,literal)state')\n"
    'tracked="$(git diff --name-only --no-renames HEAD "${outside[@]}" | grep -c .)"\n'
    'git restore --source=HEAD --staged --worktree "${outside[@]}" || exit 3\n'
    'untracked="$(git ls-files --others --exclude-standard "${outside[@]}" | grep -c .)"\n'
    'git ls-files -z --others --exclude-standard "${outside[@]}" | xargs -0 rm -f -- || exit 3\n'
    "if [ \"$tracked$untracked\" = 00 ]; then echo 'restored: none'; exit 0; fi\n"
    'echo "restored: $tracked tracked, $untracked untracked"\n'
)
# Appends the session's argv as one JSON line, then becomes the fake session. A round's sessions
# start at the same time, so each line is written under a lock.
SESSION_RECORDER: Final = (
    "import fcntl, json, os, sys\n"
    "with open(sys.argv[1], 'a', encoding='utf-8') as handle:\n"
    "    fcntl.flock(handle, fcntl.LOCK_EX)\n"
    "    handle.write(json.dumps(sys.argv[5:]) + '\\n')\n"
    "os.execv(sys.argv[2], sys.argv[2:])\n"
)
# What the line of a drive's session table opens with.
_SESSIONS_TABLE: Final = "- **evidence:** seq node agent attempt result duration cost: "
# Waits until each other session has started, each scripted one has answered and the driver has
# written the row of each that answered, writes the cut's files into the run copy, then ends its
# parent, the driver. An answer comes before its row: a kill between the two can land inside the
# write of the observations.
_CUT: Final = (
    "import json, os, shutil, signal, sys, time\n"
    "from pathlib import Path\n"
    "def lines(name):\n"
    "    path = Path(name)\n"
    "    return path.read_text(encoding='utf-8').splitlines() if path.exists() else []\n"
    "def ended():\n"
    "    tables = [line for line in lines({observations!r}) if line.startswith({table!r})]\n"
    "    rows = tables[-1].removeprefix({table!r}).split('; ') if tables else []\n"
    "    done = [row for row in rows if not row.endswith(' running')]\n"
    "    return [row for row in done if row.split()[2] != {screen_row!r}]\n"
    "def ready():\n"
    "    argvs = [json.loads(line) for line in lines({sessions!r})[{before}:]]\n"
    "    started = [argv for argv in argvs if {screen!r} not in argv]\n"
    "    answered = len(lines({calls!r})) >= {answered} and len(ended()) >= {answered}\n"
    "    return len(started) >= {started} and answered\n"
    "deadline = time.monotonic() + {seconds}\n"
    "while not ready():\n"
    "    if time.monotonic() > deadline:\n"
    "        sys.exit('the sessions the cut waits for never came')\n"
    "    time.sleep(0.02)\n"
    "shutil.copytree({leaving!r}, {copy!r}, dirs_exist_ok=True)\n"
    "os.kill(os.getppid(), signal.SIGKILL)\n"
)
# Never answers, and ends once its driver is dead.
_HELD: Final = (
    "import os, time\n"
    "parent, deadline = os.getppid(), time.monotonic() + {seconds}\n"
    "while os.getppid() == parent and time.monotonic() < deadline:\n"
    "    time.sleep(0.02)\n"
)


@dataclass(frozen=True)
class HeadlessCut:
    """The driver ends while `agent`'s first session past its script is out, which has by then
    written `leaving`. Each agent of `held` was started with it and never answers."""

    agent: str
    leaving: Mapping[str, str] = field(default_factory=dict)
    held: Sequence[str] = ()


@dataclass(frozen=True)
class AgentAnswer:
    """What one agent returns, each text it writes first, at its path in the checkout, the files it
    then deletes, and those it makes executable."""

    document: Mapping[str, object]
    writes: Mapping[str, str] = field(default_factory=dict)
    deletes: Sequence[str] = ()
    executables: Sequence[str] = ()

    def for_a_session(self) -> dict[str, object]:
        """An entry of `fake_planning_agent.py`, which saves a reviewer's file itself, or none when
        `writes` lacks the `findings_file` returned."""
        entry: dict[str, object] = {
            "return": dict(self.document),
            "writes": dict(self.writes),
            "deletes": list(self.deletes),
            "executables": list(self.executables),
        }
        findings = self.document.get("findings_file")
        if isinstance(findings, str):
            entry["review_text"] = self.writes.get(findings)
        return entry


# Each agent's answers, in the order it is started.
Script: TypeAlias = Mapping[str, Sequence[AgentAnswer]]


@dataclass(frozen=True)
class PlannedTask:
    """An open entry of the story index's list, `k` its number."""

    k: int
    title: str
    layers: Sequence[str] = ("general",)


class Finding(PlannedTask):
    """An open entry of a review index's or a test fix plan's list, `k` its number."""


def _open_list(word: str, entries: Sequence[PlannedTask]) -> str:
    return _LIST_HEADING + "".join(
        f"{at}. [ ] **{word} {each.k}** — {each.title} _(layer: {', '.join(each.layers)})_\n"
        for at, each in enumerate(entries, start=1)
    )


def index_and_findings(
    index: str, title: str, findings: Sequence[Finding], draft: int, consumed: Sequence[str]
) -> dict[str, str]:
    """`consumed` is what the index names as the answers it used."""
    headings = {each.k: f"### {each.k}. {each.title}\n" for each in findings}
    pointers = "".join(f"\n{heading}" for heading in headings.values())
    listed = _open_list("Finding", findings) if findings else f"{_LIST_HEADING}No findings.\n"
    named = "".join(f"Park answer consumed: {each}\n" for each in consumed)
    writes = {index: f"# {title}\n\nDraft {draft}.\n{named}{pointers}{listed}"}
    for k, heading in headings.items():
        writes[f"{index.removesuffix('.md')}/finding_{k}.md"] = f"{heading}\nDraft {draft}.\n"
    return writes


def writes_plan(
    n: int = 0, *, stale: Sequence[str] = (), tasks: Sequence[PlannedTask] = ()
) -> AgentAnswer:
    """The plan writer's draft `n`, `0` the first one."""
    listed, headings = CLOSED_LIST, {TASK: "Task 1"}
    if tasks:
        listed = _open_list("Task", tasks)
        headings = {TASK_FILE.format(k=each.k): f"Task {each.k} — {each.title}" for each in tasks}
    writes = {STORY: f"# Story\n\nDraft {n}.\n{listed}"}
    writes |= {path: f"### {heading}\n\nDraft {n}.\n" for path, heading in headings.items()}
    if n:
        writes[REVISION_NOTE.format(n=n)] = f"- Revision {n}\n"
    document: dict[str, object] = {
        "outcome": "returned",
        "story_file": STORY,
        "task_files_dir": "state/task_plans/feat_x/",
        "tasks_count": len(headings),
        "story_points_total": len(headings),
    }
    if stale:
        document["corpus_staleness"] = list(stale)
    return AgentAnswer(document, writes)


def implements(
    writes: Mapping[str, str] | None = None,
    *,
    deletes: Sequence[str] = (),
    executables: Sequence[str] = (),
    outcome: str = "implemented",
    **fields: object,
) -> AgentAnswer:
    """`fields` are the return's others, such as a blocker's `blocker`."""
    return AgentAnswer({"outcome": outcome, **fields}, dict(writes or {}), deletes, executables)


def writes_ui_tests(n: int = 0) -> AgentAnswer:
    return AgentAnswer(
        {
            "outcome": "returned",
            "ui_test_index": UI_INDEX,
            "ui_test_files_dir": "state/ui_test_plans/feat_x/",
            "tests_count": 1,
        },
        {UI_INDEX: f"# UI tests\n\nDraft {n}.\n", UI_TEST: f"### Test 1\n\nDraft {n}.\n"},
    )


def finds_no_ui() -> AgentAnswer:
    return AgentAnswer({"outcome": "no_ui", "reason": "no UI change"})


def review_file(agent: str, n: int = 0) -> str:
    return f"{_REVIEW_FOLDERS[agent]}/review_{n}.md"


def passes(agent: str, n: int = 0, *, text: str = PASS_BODY) -> AgentAnswer:
    """`text` is the whole review file."""
    findings = review_file(agent, n)
    return AgentAnswer({"outcome": "PASS", "findings_file": findings}, {findings: text})


def fails(agent: str, n: int = 0) -> AgentAnswer:
    findings = review_file(agent, n)
    document = {"outcome": "FAIL", "findings_file": findings, "must_fix_count": 1}
    return AgentAnswer(document, {findings: FAIL_BODY})


def review_index(reviewer: str) -> str:
    return f"{_BRANCH_REVIEWS[reviewer]}.md"


def finding_file(reviewer: str, k: int) -> str:
    return f"{_BRANCH_REVIEWS[reviewer]}/finding_{k}.md"


def reviews(
    reviewer: str,
    findings: Sequence[Finding] = (),
    *,
    draft: int = 0,
    questions: Sequence[str] = (),
    stale: Sequence[str] = (),
    used: Sequence[int] = (),
) -> AgentAnswer:
    """A review of the implemented branch, clean with no `findings`; `draft` is `0` for the first
    one. The branch reviewer and the skeptic reviewer alone may return `questions` and `stale`, and
    name in the index the answers they `used`, without which one is handed out again."""
    index = review_index(reviewer)
    consumed = [f"{PAIRS}/answer_{n}.md" for n in used]
    writes = index_and_findings(index, "Review", findings, draft, consumed)
    document: dict[str, object]
    if reviewer == BRANCH_REVIEWER:
        document = {
            "outcome": "returned",
            "index_path": index,
            "findings_dir": f"{_BRANCH_REVIEWS[reviewer]}/",
            "finding_count": len(findings),
        }
    else:
        place = "index_path" if reviewer == SKEPTIC_REVIEWER else "findings_file"
        document = {"outcome": "FAIL" if findings else "PASS", place: index}
        if findings:
            document["must_fix_count"] = len(findings)
    for name, items in (("questions", questions), ("corpus_staleness", stale)):
        if items:
            document[name] = list(items)
    return AgentAnswer(document, writes)


def check_file(reviewer: str, n: int = 0) -> str:
    return f"{_CHECK_FOLDERS[reviewer]}/review_{n}.md"


def checks(reviewer: str, n: int = 0, *, passed: bool = True) -> AgentAnswer:
    """`REVIEW_CHECKER`'s answer about `reviewer`'s review, `n` its iteration."""
    findings = check_file(reviewer, n)
    document: dict[str, object] = {"outcome": "PASS", "findings_file": findings}
    if not passed:
        document |= {"outcome": "FAIL", "must_fix_count": 1}
    return AgentAnswer(document, {findings: PASS_BODY if passed else FAIL_BODY})


def fix_plan(j: int = 1, *, gate_key: str = _TASK_GATES) -> str:
    """The index of gate round `j`'s test fix plan."""
    return f"{_FIX_PLAN.format(gate_key=gate_key, j=j)}.md"


def fix_plan_finding(k: int, *, j: int = 1, gate_key: str = _TASK_GATES) -> str:
    return f"{_FIX_PLAN.format(gate_key=gate_key, j=j)}/finding_{k}.md"


def fix_plan_review(n: int = 0, *, j: int = 1, gate_key: str = _TASK_GATES) -> str:
    return f"{_FIX_PLAN_REVIEWS.format(gate_key=gate_key, j=j)}/review_{n}.md"


def writes_fix_plan(
    findings: Sequence[Finding] = (),
    *,
    j: int = 1,
    draft: int = 0,
    used: Sequence[int] = (),
    gate_key: str = _TASK_GATES,
) -> AgentAnswer:
    """`FIX_PLAN_WRITER`'s plan for gate round `j`. With no `findings` nothing is the branch's to
    fix. A plan written again with an answer names those it `used`."""
    index = fix_plan(j, gate_key=gate_key)
    consumed = [f"{PAIRS}/question_{n}.md + {PAIRS}/answer_{n}.md" for n in used]
    writes = index_and_findings(index, "Test fixes", findings, draft, consumed)
    document = {
        "outcome": "returned",
        "fix_plan_file": index,
        "fix_plan_dir": f"{index.removesuffix('.md')}/",
        "fixable": len(findings),
        "not_fixable": 0 if findings else 1,
    }
    return AgentAnswer(document, writes)


def checks_fix_plan(
    n: int = 0, *, j: int = 1, passed: bool = True, gate_key: str = _TASK_GATES
) -> AgentAnswer:
    """`ARCHITECTURE_REVIEWER`'s answer about gate round `j`'s plan, `n` its iteration."""
    findings = fix_plan_review(n, j=j, gate_key=gate_key)
    document: dict[str, object] = {"outcome": "PASS", "findings_file": findings}
    if not passed:
        document |= {"outcome": "FAIL", "must_fix_count": 1}
    return AgentAnswer(document, {findings: PASS_BODY if passed else FAIL_BODY})


def asks(*questions: str) -> AgentAnswer:
    """The answer of a writer that wrote nothing."""
    return AgentAnswer({"outcome": "questions", "questions": list(questions)})


def blocks(cause: str) -> AgentAnswer:
    return AgentAnswer({"outcome": "blocker", "blocker": cause})


def surveys_documents(*targets: Mapping[str, object]) -> AgentAnswer:
    """Each target is `docs_drive_run.py`'s, `GUIDE_TARGET` or one like it."""
    return _docs_answer(surveys(*targets))


def surveys_nothing(reason: str) -> AgentAnswer:
    return AgentAnswer({"outcome": "targets_none", "reason": reason})


def writes_document(path: str, text: str, *, notes: Sequence[str] = ()) -> AgentAnswer:
    return _docs_answer(writes(path, text, notes=notes))


def reviews_document(
    slug: str, n: int = 0, *, passed: bool = True, missed: Sequence[str] = ()
) -> AgentAnswer:
    """`n` is the review file's number, and `missed` the slugs of other documents."""
    answer = _docs_answer(_document_review(slug, n, outcome="PASS" if passed else "FAIL"))
    if missed:
        return replace(answer, document={**answer.document, "missed_docs": list(missed)})
    return answer


def writes_statistics(text: str | None = "# Statistics\n", *, issues: int = 0) -> AgentAnswer:
    """With `None` the writer says that it wrote the file, and wrote none."""
    document: dict[str, object] = {
        "outcome": "written",
        "statistics_file": STATISTICS,
        "story_points_total": 1,
        "issue_cost_total": issues,
        "story_plan_tasks": 1,
        "user_review_issues": issues,
        "success_rate": "0%" if issues else "n/a",
        "status": "post-user-review" if issues else "pre-user-review",
    }
    return AgentAnswer(document, {} if text is None else {STATISTICS: text})


def writes_no_statistics(cause: str) -> AgentAnswer:
    return AgentAnswer({"outcome": "not_written", "cause": cause})


def finds_docs_off() -> AgentAnswer:
    return AgentAnswer({"outcome": "phase_disabled", "reason": "phases.docs is false"})


def _docs_answer(entry: Mapping[str, object]) -> AgentAnswer:
    document, written = entry["return"], entry["writes"]
    assert isinstance(document, dict) and isinstance(written, dict)
    return AgentAnswer(document, written)


def answers_in_a_terminal(
    script: Script, *, tests: Sequence[ScriptedAnswer] = ()
) -> dict[str, list[ScriptedAnswer]]:
    """`script` as `terminal_docs_run.py` → `drive_session` takes it, the screen's answer added.
    `tests` is what `UI_TESTER` answers, which no headless run starts."""
    planned = {
        agent: [
            ScriptedAnswer(each.writes, return_block(each.document), each.deletes, each.executables)
            for each in answers
        ]
        for agent, answers in script.items()
    }
    if tests:
        planned[UI_TESTER] = list(tests)
    return {SCREEN_REVIEWER: scripted_answers(SAFE)[SCREEN_REVIEWER], **planned}


@dataclass(frozen=True)
class LandedCommit:
    """`body` is the message after its subject, `tree` every other file of the commit's tree with
    its mode and blob, and `ledger`, `target_list` and `summary` the texts of those files in it."""

    subject: str
    body: str
    files: tuple[str, ...]
    tree: tuple[str, ...]
    ledger: str | None
    target_list: str | None
    summary: str | None


@dataclass(frozen=True)
class Outcome:
    """`commits` is the branch's, oldest first and the planted one included. `files` is the text of
    every other file on disk under the state directory and `docs` that git does not ignore, by path.
    `summary` is the run summary's text, `None` when there is none. `observations` is the files of
    each commit that holds the improvement observations."""

    prompts: tuple[tuple[Session, ...], ...]
    commits: tuple[LandedCommit, ...]
    ledger: str
    files: Mapping[str, str]
    clarifications: Mapping[str, str]
    summary: str | None
    uncommitted: tuple[str, ...]
    observations: tuple[tuple[str, ...], ...]


class RecordedRun(Protocol):
    copy: Path
    main_repo: Path
    started: list[Session]

    def read(self, relative: str) -> str: ...

    def exists(self, relative: str) -> bool: ...

    def assert_no_refused_commit(self) -> None: ...


class TaskPlanningRun:
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        parity: bool = False,
        qa: bool = False,
        docs: bool = False,
        index: bool = False,
        changed: Sequence[str] = PRODUCT,
        main_checkout: bool = False,
        closes: bool = False,
        checks: Sequence[PlantedCheck] = (),
    ) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.setenv("PD_BACKOFF_SECS", "0")
        monkeypatch.setenv("PD_GATE_POLL_SECS", "0")
        monkeypatch.setenv("PD_TERMINAL_CALL_SECS", "0")
        monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH", raising=False)
        monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)
        self._monkeypatch = monkeypatch
        root = tmp_path.resolve()
        self.copy = root / "copy"
        self.main_repo = self.copy if main_checkout else root / "main"
        self.started: list[Session] = []
        self._parity = parity
        self._qa = qa
        self._docs = docs
        self._closes = closes
        self._log = self.main_repo / _RUN_LOG
        self._agents = root / "agents"
        self._cli = self._agents / "agent-cli"
        self._sessions = root / "argv.jsonl"
        self._scratch = root / "scratch"
        self._refused = root / "refused-commits.log"
        self._stops = root / "stop-after"
        self._kill_at = root / "kill-at"
        self._restores = root / "restore-at-start"
        self._refuses = root / "refuse-commits"
        self._refuses_next = root / "refuse-next"
        self._fails_push = root / "fail-push"
        self._summary_fails = root / "summary-fails"
        self._records = root / "records"
        self._gates = root / "gates"
        self._scripts = 0
        self._scripted: Mapping[str, int] = {}
        self._launched: Counter[str] = Counter()
        self._sessions_read = 0
        for directory in {self.copy, self.main_repo, self._agents, self._scratch}:
            directory.mkdir()
        self._log.parent.mkdir(parents=True)
        document: dict[str, object] = {
            "defaultBranch": "main",
            "stateDir": "state",
            "scriptsDir": _SCRIPTS_DIR,
            "phases": {"parity": parity, "qa": qa, "docs": docs},
            **({"docs": {"root": "docs"}} if docs else {}),
            "layers": [
                {"name": "app", "path": "app", "conventions": "app.md"},
                {"name": "general", "path": ".", "conventions": "general.md"},
            ],
        }
        config = json.dumps(document)
        if checks:
            document["endOfRunChecks"] = [check.entry() for check in checks]
        main_config = json.dumps(document)
        (self.main_repo / _CONFIG).write_text(main_config, encoding="utf-8")
        bin_dir = self.main_repo / _SCRIPTS_DIR
        plant_drive_scripts(bin_dir, self._records, branch=_BRANCH)
        scripts = FLOWS.parent
        screen = shlex.quote(str(scripts / "prompt-injection-screen.sh"))
        _script(bin_dir / "prompt-injection-screen.sh", f'exec bash {screen} "$@"\n')
        places = {
            "lib": scripts / "lib" / "unit-commit-lib.sh",
            "refused": self._refused,
            "stops": self._stops,
            "kill_at": self._kill_at,
            "refuses": self._refuses,
            "refuses_next": self._refuses_next,
            "fails_push": self._fails_push,
            "push_answer": push_stdout_path(self._records),
        }
        settings = "".join(f"{name}={shlex.quote(str(path))}\n" for name, path in places.items())
        _script(bin_dir / "commit-on-branch.sh", settings + _WRAPPER)
        restores = f"restores={shlex.quote(str(self._restores))}\n"
        _script(bin_dir / RESTORE_SCRIPT, restores + RESTORER)
        fails = f"fails={shlex.quote(str(self._summary_fails))}\n"
        _script(bin_dir / "run-summary.sh", fails + _SUMMARY_SCRIPT)
        for check in checks:
            entry = check.entry()
            for script, body in ((entry["check"], check.check), (entry["fix"], check.fix)):
                if body is not None:
                    _script(self.main_repo / script, body)
        git(self.copy, "init", "-q", "-b", _BRANCH)
        # Not in `.gitignore`, which is in every commit's tree.
        exclude = self.copy / ".git" / "info" / "exclude"
        exclude.parent.mkdir(exist_ok=True)
        exclude.write_text(_IGNORED_GATE_SCRIPT, encoding="utf-8")
        self.gates()
        committed = main_config if main_checkout else config
        texts = {_CONFIG: committed, ".gitignore": IGNORED, PROMPT: "# Task\n"}
        if docs:
            texts |= {**BASE_DOCUMENTS, **({INDEX: BASE_INDEX} if index else {})}
        for relative, text in texts.items():
            self.write(relative, text)
        planted = [self.copy / relative for relative in texts]
        commit(self.copy, [*planted, *([bin_dir] if main_checkout else [])], "fixture")
        if docs or closes:
            git(self.copy, "branch", "main")
        if docs:
            for relative in changed:
                self.write(relative, "changed\n")
            if changed:
                commit(self.copy, [self.copy / relative for relative in changed], "source")

    # --- the run copy ---------------------------------------------------------------------------

    def write(self, relative: str, text: str) -> None:
        path = self.copy / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def read(self, relative: str) -> str:
        return (self.copy / relative).read_bytes().decode("utf-8")

    def exists(self, relative: str) -> bool:
        return (self.copy / relative).exists()

    def answer(self, n: int, text: str) -> None:
        self.write(f"{PAIRS}/answer_{n}.md", text)

    def commit_plan(
        self, tasks: Sequence[PlannedTask], work: Mapping[str, str] | None = None
    ) -> None:
        """`work` is the files the tasks find, by path, in the same commit."""
        self._commit_at(("P0", "P1", "P3"), writes_plan(tasks=tasks).writes, work, "plan")

    def commit_implementation(
        self, work: Mapping[str, str] | None = None, *, tests_open: bool = False
    ) -> None:
        """`work` is the files the reviews find, by path, in the same commit."""
        ticked = ("P0", "P1", "P3", "A")
        self._commit_at(ticked, writes_plan().writes, work, "implementation", tests_open=tests_open)

    def commit_reviews(
        self, work: Mapping[str, str] | None = None, *, tests_open: bool = False
    ) -> None:
        """`work` is the files the gates find, by path, in the same commit."""
        ticked, planted = self._reviewed()
        self._commit_at(ticked, planted, work, "reviews", tests_open=tests_open)

    def commit_gates(self, work: Mapping[str, str] | None = None) -> None:
        """`work` is the files the documentation phase finds, by path, in the same commit."""
        ticked, planted = self._reviewed()
        self._commit_at([*ticked, "G"], planted, work, "gates")

    def commit_docs(self, work: Mapping[str, str] | None = None) -> None:
        """`work` is the files the closing steps find, by path, in the same commit."""
        ticked, planted = self._reviewed()
        # Without the phase the ledger has `Dd` skipped from the start.
        resolved = [*ticked, "G", *(["Dd"] if self._docs else [])]
        self._commit_at(resolved, planted, work, "docs")

    def _reviewed(self) -> tuple[list[str], dict[str, str]]:
        """The entries ticked once every review is clean, and the plan's and the reviews' files."""
        ticked = ["P0", "P1", "P3", "A", "A2g", "A2f", "Bg", "Bm", "C", "C2g", "C2m", "C2f"]
        planted = dict(writes_plan().writes)
        for reviewer in (ARCHITECTURE_REVIEWER, BRANCH_REVIEWER, SKEPTIC_REVIEWER):
            planted |= reviews(reviewer).writes
        if self._parity:
            ticked += ["A1.5g", "A1.5f"]
            planted |= reviews(PARITY_REVIEWER).writes
        return ticked, planted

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
            document = json.loads(self.read(_CONFIG))
            document["commands"] = {"devServer": servers.command}
            document["qa"] = {"portSeed": fake_interactive_tests.free_port()}
            self.write(_CONFIG, json.dumps(document))
            planted = fake_interactive_tests.plant_ui_test_plan(self.copy, titles)
            commit(self.copy, [self.copy / _CONFIG, *planted], "ui tests")
            yield servers

    def _commit_at(
        self,
        ticked: Sequence[str],
        plan: Mapping[str, str],
        work: Mapping[str, str] | None,
        subject: str,
        *,
        tests_open: bool = False,
    ) -> None:
        assert not self._qa, "with the QA phase on, the two routes' ledgers differ"
        digest = hashlib.sha256(self.read(PROMPT).encode("utf-8")).hexdigest()
        ledger = render_ledger(
            "task",
            _BRANCH,
            phases={"parity": self._parity, "qa": False, "docs": self._docs},
            remote_skipped=(),
            digest=run_digest(FLOWS, _RUN_FLOWS),
            screened=(f"  - screened: {PROMPT} sha256={digest}",),
        )
        for entry in (*ticked, *(() if self._closes else _CLOSING_ENTRIES)):
            assert ledger.count(f"- [ ] {entry}. ") == 1, ledger
            ledger = ledger.replace(f"- [ ] {entry}. ", f"- [x] {entry}. ")
        if tests_open:
            assert ledger.count("- [-] E. ") == 1, ledger
            ledger = ledger.replace("- [-] E. ", "- [ ] E. ")
        planted = {**(work or {}), **plan, LEDGER: ledger}
        for relative, text in planted.items():
            self.write(relative, text)
        commit(self.copy, [self.copy / relative for relative in planted], subject)

    def log(self) -> str:
        """What the headless drives narrated."""
        return self._log.read_text(encoding="utf-8")

    def assert_no_refused_commit(self) -> None:
        refused = self._refused.read_text(encoding="utf-8") if self._refused.exists() else ""
        assert refused == "", f"the run asked for another commit: {refused}"

    # --- the gates ------------------------------------------------------------------------------

    def gates(self, *rounds: LauncherStep, launcher: Sequence[LauncherStep] = ()) -> None:
        run = (self.copy, "state", _BRANCH)
        fake_launcher.plant_standing_launcher(
            self.main_repo / _SCRIPTS_DIR, self._gates / "launcher", *run, launcher
        )
        self._rounds = fake_launcher.plant_rounds(
            self.copy / _SCRIPTS_DIR, self._gates / "suite", *run, rounds
        )

    def finish_round(self, verdict: Verdict, *, j: int = 1) -> None:
        label = ROUND.format(gate_key=_TASK_GATES, j=j)
        fake_launcher.finish_round(self._rounds, label, verdict)

    def starts(self) -> list[str]:
        """In order, over every script `gates` was given."""
        return self._rounds.read_text(encoding="utf-8").splitlines()

    # --- driving --------------------------------------------------------------------------------

    def script(self, script: Script) -> None:
        self._scripted = {agent: len(answers) for agent, answers in script.items()}
        self._launched = Counter()
        self._scripts += 1
        # The fake agent keeps its place in a script beside it, so each script has a folder.
        folder = self._folder()
        folder.mkdir()
        screen = fake_claude.plant(folder, {"steps": [dict(step) for step in SAFE.steps]})
        planning = fake_planning_agent.plant(
            folder,
            {
                "calls_log": str(folder / "calls.jsonl"),
                "returns": {
                    agent.partition(":")[2]: [each.for_a_session() for each in answers]
                    for agent, answers in script.items()
                },
            },
        )
        cut = shlex.quote(str(folder / "cut"))
        _script(
            self._cli,
            f"if [ -e {cut} ]; then . {cut}; fi\n"
            'case " $* " in\n'
            f'  *" --agent {SCREEN_REVIEWER} "*) exec {self._recorded(screen)} "$@" ;;\n'
            "esac\n"
            f'exec {self._recorded(planning)} "$@"\n',
        )

    def restore_at_start(self) -> None:
        self._restores.touch()

    def refuse_commits(self, refused: bool = True) -> None:
        if refused:
            self._refuses.touch()
        else:
            self._refuses.unlink()

    def refuse_next_commits(self, kind: str, n: int) -> None:
        """`kind` is as `kill_at_commit` takes it."""
        assert n > 0
        Path(f"{self._refuses_next}.{kind}").write_text(f"{n}\n", encoding="utf-8")

    def fail_next_push(self, kind: str) -> None:
        """`kind` is an artifact's."""
        Path(f"{self._fails_push}.{kind}").touch()

    def fail_summary_script(self, fails: bool = True) -> None:
        if fails:
            self._summary_fails.touch()
        else:
            self._summary_fails.unlink()

    def hold_pushes(self, held: bool = True) -> None:
        set_push_stdout(self._records, HOLD if held else pushed(_BRANCH))

    def kill_at_commit(
        self,
        kind: str,
        number: int | str | None = None,
        *,
        landed: bool,
        ticked: bool = False,
        j: int | None = None,
    ) -> None:
        """`kind` is an artifact's, `task`, a review: `parity_review`, `arch_review`, `code_review`
        or `skeptic_review`, `test_fix`, a test fix plan's, `j` its gate round, `ui_test_pass`, a
        passed interactive test's, `number` the test, or `qa_review`, the list of a failed round of
        those tests, `j` the round. A fix of such a list takes no kill: the session commits it, in
        the process of the case. `number` is a plan round's, a task's or a finding's, with the kind
        `ledger-flip` the entry's id, with `docs-document` the document's path, or with
        `docs-targets` the place of the commit among the branch's of that kind, from 1. A review or
        a test fix plan with no number is its own commit, whose tick is the ledger's for a review; a
        test fix plan's and a `qa_review` have none. `ticked` is for a commit that ticks, a closing
        step's own among them, but not a ledger's own, whose tick the host makes before it asks for
        the commit."""
        fix_plans = kind == _FIX_PLAN_KIND
        test_rounds = kind == _TEST_ROUND_KIND
        assert (fix_plans or test_rounds) == (j is not None), f"which round of {kind}?"
        assert not test_rounds or number is None, "the session's own commit ends the case"
        numbered = (*_DOCS_KINDS, _TEST_PASS_UNIT)
        assert kind not in numbered or number is not None, f"which commit of {kind}?"
        ticking = ("task", _TEST_PASS_UNIT, *_REVIEW_KINDS, *_CLOSING_KINDS)
        ticks = number is not None if fix_plans else kind in ticking
        assert not ticked or (ticks and not landed)
        named = " ".join(str(each) for each in (kind, j, number) if each is not None)
        when = _KILL_AFTER if landed else _KILL_TICKED if ticked else _KILL_BEFORE
        self._kill_at.write_text(f"{when} {named}", encoding="utf-8")

    @contextlib.contextmanager
    def stops_after(self, entry: str) -> Iterator[None]:
        assert self._docs or entry != "Dd", "the ledger has `Dd` skipped from the start"
        self._stops.write_text(entry, encoding="utf-8")
        try:
            yield
        finally:
            self._stops.unlink()

    def drive(self, *, until: str = "A") -> tuple[int, str, str]:
        """The exit status, stdout and stderr."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.nullcontext() if until == "D" else self.stops_after(until):
            status = main(self._argv(), stdout=out, stderr=err)
        if status == 0:
            # Written at the run's last commit, with nothing after it to meet the file.
            (self.copy / "state" / "STOP").unlink(missing_ok=True)
        self._take_sessions()
        for agent, count in self._launched.items():
            scripted = self._scripted.get(agent, 0)
            assert count <= scripted, f"{count} sessions of {agent}, {scripted} scripted"
        return status, out.getvalue(), err.getvalue()

    def drive_until_killed(self, cut: HeadlessCut | None = None) -> None:
        if cut is not None:
            self._plant_cut(cut)
        ended = subprocess.run(
            [*_DRIVER, *self._argv()],
            # A killed driver leaves its scratch directory behind; here it is under `tmp_path`.
            env={**os.environ, "TMPDIR": str(self._scratch)},
            capture_output=True,
            text=True,
            timeout=_DEADLINE_SECONDS,
            check=False,
        )
        assert (ended.returncode, ended.stdout, ended.stderr) == (-signal.SIGKILL, "", "")
        self._take_sessions()

    def _folder(self) -> Path:
        return self._agents / str(self._scripts)

    def _recorded(self, command: Sequence[str]) -> str:
        """`command` behind the recorder, which logs what follows its three words."""
        assert len(command) == 3
        return shlex.join((sys.executable, "-c", SESSION_RECORDER, str(self._sessions), *command))

    def _plant_cut(self, cut: HeadlessCut) -> None:
        folder = self._folder()
        leaving = folder / "leaving"
        leaving.mkdir()
        for relative, text in cut.leaving.items():
            path = leaving / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        scripted = sum(self._scripted.values())
        ends = _CUT.format(
            sessions=str(self._sessions),
            before=self._sessions_read,
            screen=SCREEN_REVIEWER,
            started=scripted + len(cut.held) + (cut.agent != SCREEN_REVIEWER),
            calls=str(folder / "calls.jsonl"),
            answered=scripted,
            observations=str(self.copy / OBSERVATIONS),
            table=_SESSIONS_TABLE,
            screen_row=SCREEN_REVIEWER.partition(":")[2],
            seconds=_DEADLINE_SECONDS,
            leaving=str(leaving),
            copy=str(self.copy),
        )
        held = _HELD.format(seconds=_DEADLINE_SECONDS)
        body = ""
        for agent, program in ((cut.agent, ends), *((agent, held) for agent in cut.held)):
            count = shlex.quote(str(folder / f"{agent.partition(':')[2]}.count"))
            body += (
                f'case " $* " in *" --agent {agent} "*)\n'
                f"  echo call >>{count}\n"
                f'  if [ "$(grep -c . {count})" -gt {self._scripted.get(agent, 0)} ]; then\n'
                f'    exec {self._recorded((sys.executable, "-c", program))} "$@"\n'
                "  fi ;;\n"
                "esac\n"
            )
        (folder / "cut").write_text(body, encoding="utf-8")

    def _take_sessions(self) -> None:
        self.assert_no_refused_commit()
        launched = recorded_sessions(self._sessions)[self._sessions_read :]
        self._sessions_read += len(launched)
        self.started.extend(launched)
        self._launched.update(each.agent for each in launched if each.agent != SCREEN_REVIEWER)

    def _argv(self) -> list[str]:
        return [
            *("--engine", "task"),
            *("--branch", _BRANCH),
            *("--worktree", str(self.copy)),
            *("--main-repo", str(self.main_repo)),
            *("--plugin-dir", str(_CHECKOUT / "plugin")),
            *("--flows", str(FLOWS)),
            *("--log", str(self._log)),
            *("--formatter", "true"),
            *(("--remote-skipped", "qa") if self._qa else ()),
            "--",
            str(self._cli),
        ]


def outcome_of(run: RecordedRun) -> Outcome:
    run.assert_no_refused_commit()
    observations: list[tuple[str, ...]] = []
    landed: list[tuple[str, tuple[str, ...]]] = []
    places: dict[str, str] = {}
    for sha in git(run.copy, "log", "--reverse", "--format=%H").splitlines():
        files = tuple(git(run.copy, "show", "--format=", "--name-only", sha).splitlines())
        if OBSERVATIONS in files:
            observations.append(files)
        else:
            landed.append((sha, files))
        places[sha] = f"<commit {len(landed)}>"

    def clean(text: str) -> str:
        named = _COMMIT_ID.sub(lambda found: places.get(found[0], found[0]), text)
        return _placeless(run, named)

    listed = git(
        run.copy, "ls-files", "--cached", "--others", "--exclude-standard", "--", "state", "docs"
    )
    kept = sorted({*listed.splitlines()} - {LEDGER, OBSERVATIONS, SUMMARY})
    pairs = sorted(path for path in (run.copy / PAIRS).rglob("*.md"))
    status = git(run.copy, "status", "--porcelain", "--untracked-files=all")
    return Outcome(
        prompts=tuple(
            tuple(sorted(group, key=lambda each: (each.agent, each.prompt)))
            for group in _sets([Session(each.agent, clean(each.prompt)) for each in run.started])
        ),
        commits=tuple(_landed(run, sha, files, clean) for sha, files in landed),
        ledger=run.read(LEDGER),
        files={path: clean(run.read(path)) for path in kept if run.exists(path)},
        clarifications={path.name: clean(path.read_text(encoding="utf-8")) for path in pairs},
        summary=run.read(SUMMARY) if run.exists(SUMMARY) else None,
        uncommitted=tuple(status.splitlines()),
        observations=tuple(observations),
    )


def _landed(
    run: RecordedRun, sha: str, files: tuple[str, ...], clean: Callable[[str], str]
) -> LandedCommit:
    entries = [line.split("\t", 1) for line in git(run.copy, "ls-tree", "-r", sha).splitlines()]
    held = {path for _, path in entries}
    apart = (LEDGER, OBSERVATIONS, DOCS_LIST, SUMMARY)
    return LandedCommit(
        git(run.copy, "show", "-s", "--format=%s", sha).strip(),
        git(run.copy, "show", "-s", "--format=%b", sha).strip(),
        files,
        tuple(f"{blob} {path}" for blob, path in entries if path not in apart),
        git(run.copy, "show", f"{sha}:{LEDGER}") if LEDGER in held else None,
        clean(git(run.copy, "show", f"{sha}:{DOCS_LIST}")) if DOCS_LIST in held else None,
        git(run.copy, "show", f"{sha}:{SUMMARY}") if SUMMARY in held else None,
    )


def assert_same_outcome(headless: Outcome, terminal: Outcome) -> None:
    for each in fields(Outcome):
        expected, found = getattr(headless, each.name), getattr(terminal, each.name)
        assert found == expected, f"the two runs differ in their {each.name}"


def marked(ledger: str, mark: str) -> tuple[str, ...]:
    """The entries that have `mark`, in the ledger's order."""
    return tuple(re.findall(rf"^- \[{mark}\] (\S+)\.\s", ledger, re.MULTILINE))


def with_qa_skipped(outcome: Outcome, entry: str = "E") -> Outcome:
    commits = tuple(
        each if each.ledger is None else replace(each, ledger=_as_headless(each.ledger, entry))
        for each in outcome.commits
    )
    return replace(outcome, commits=commits, ledger=_as_headless(outcome.ledger, entry))


def _as_headless(ledger: str, entry: str) -> str:
    for terminal, headless in (
        (rf"^- \[[ x]\] {entry}\. ", f"- [-] {entry}. "),
        ("^- remote-skipped: none ", "- remote-skipped: qa "),
    ):
        ledger, replaced = re.subn(terminal, headless, ledger, flags=re.MULTILINE)
        assert replaced == 1, ledger
    return ledger


def set_aside_copies(run: RecordedRun) -> dict[str, str]:
    """Every file set aside, by its path in the run copy."""
    folder = run.copy / _SET_ASIDE
    return {
        "/".join(path.relative_to(folder).parts[1:]): path.read_text(encoding="utf-8")
        for path in folder.rglob("*")
        if path.is_file()
    }


def forbid_agent_cli(root: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    called = root / "called"
    cli = root / "path" / "claude"
    cli.parent.mkdir()
    _script(cli, f'echo "$*" >>{shlex.quote(str(called))}\nexit 1\n')
    monkeypatch.setenv("PATH", str(cli.parent), prepend=":")
    assert shutil.which("claude") == str(cli)
    return called


def _sets(started: Sequence[Session]) -> list[list[Session]]:
    """A round's gates as one group, a gate started again in the next one, any other alone."""
    groups: list[list[Session]] = []
    for each in started:
        last = groups[-1] if groups else []
        out = [session.agent for session in last]
        # A review of the implemented branch, whose prompt names its index, goes out alone.
        gate = each.agent in _GATES and "\nindex_path: " not in each.prompt
        joins = gate and each.agent not in out and set(out) <= set(_GATES)
        if last and joins:
            last.append(each)
        else:
            groups.append([each])
    return groups


def _placeless(run: RecordedRun, text: str) -> str:
    return text.replace(str(run.copy), "<copy>").replace(str(run.main_repo), "<main>")


def _script(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(0o755)


def recorded_sessions(log: Path) -> list[Session]:
    if not log.exists():
        return []
    started = []
    for line in log.read_text(encoding="utf-8").splitlines():
        argv = json.loads(line)
        started.append(Session(argv[argv.index("--agent") + 1], argv[argv.index("-p") + 1]))
    return started
