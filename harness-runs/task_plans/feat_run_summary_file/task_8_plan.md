### Task 8 — Render the task-run section from a packaged template and append it once

**Goal:** Turn the facts Tasks 4, 6 and 7 read into the run summary's task-run section, using a template shipped as package data. Then append that section to `<state_dir>/run_summaries/<branch>.md` once. Bytes already in the file are never touched, a second append for the same run adds nothing, and no machine path reaches the file.

**Depends on** three earlier tasks, whose names you import from their defining modules.

From **Task 4**, `devscene_flow_host.records.run_reports`:

- `run_summary_path(repo_root, state_dir, branch)`, which returns `<repo_root>/<state_dir>/run_summaries/<branch>.md`.
- `RunReports(plan_writer, reviewers)`.
  - `plan_writer` is `NotReported()`, `NoneReported()` or `Reported(entries: tuple[str, ...])`.
  - `reviewers` maps `branch-reviewer` and `skeptic-reviewer` to entry tuples.
- `read_run_reports(repo_root, state_dir, branch)`, which raises `RecordError` on an unreadable record.

From **Task 6**, `devscene_flow_host.records.task_run_phases.TaskRunPhases`, holding `outcome`, `tasks`, `parity`, `architecture`, `branch_review`, `review_fixes`, `skeptic`, `qa`, `run_gates`, `docs`, `statistics`, `observations` and `digest`. Each field is one of these forms, or `Unreadable(cause)`:

- `LedgerOutcome(ready, unresolved: tuple[(id, text), ...])`
- `TasksDone(done, total, done_points, total_points)`
- `FindingsFixed(fixed, total)`
- `PassedClean()`
- `NotEnabled(phase)`
- `SeededSkipped()`
- `HeadlessSkipped()`
- `NoUiTestPlan()`
- `QaPassed(round, fixed, blocked: tuple[int, ...])` — a `round` of `0` means already complete; `blocked` is the UI-test numbers still `[ ]` in the UI-test index after the passing round, `()` when none.
- `Converged(attempt)`
- `NotConverged(attempts)`
- `GatesPassed(round, fixes, typecheck_run)`
- `Written(count, path | None)`
- `NothingToWrite()` — observations and digest, file absent
- `NotCommitted(path)` — observations and digest, file present but untracked
- `NoDocsCommit()` — docs, `Dd` `[x]` with no `docs: ` commit
- `StatisticsWritten(success_rate, path)`
- `NotWritten(cause | None)`
- `Unresolved(ids)`

From **Task 7**, `devscene_flow_host.records.task_run_review.TaskRunReview`, holding:

- `assumptions: tuple[TaskAssumptions(task, lines), ...]`
- `dispositions: tuple[Disposition(unit_label, cause), ...]`
- `dispatch_additions: DispatchAdditions(count, path | None)`
- `manual_setup: tuple[str, ...]`
- `delivery: Delivery(ahead, base, unpushed: int | None)`

Each of these is the value or an `Unreadable(cause)`.

**The section — exact text this task fixes.** Task 12's prose prints it verbatim and tests rely on the heading. The template, `host/summary_templates/task_run.md`, holds this text with one placeholder per `{…}`:

```
## Task run

**Outcome:** {outcome}

### Phases

- **Tasks:** {tasks}
- **Business-parity review:** {parity}
- **Architecture review:** {architecture}
- **Branch review:** {branch_review}
- **Review fixes:** {review_fixes}
- **Skeptic review:** {skeptic}
- **QA:** {qa}
- **Run gates:** {run_gates}
- **Docs:** {docs}
- **Branch statistics:** {statistics}
- **Improvement observations:** {observations}
- **Clarification digest:** {digest}

### To check in your review

**Assumptions:**
{assumptions}

**Dispositioned units:**
{dispositions}

{dispatch_additions}

### Owed before branch merge

{owed_before}

### Owed after branch merge

{owed_after}
```

How each value renders:

- **Outcome**
  - `ready for review — <ahead> commit(s) on <branch> ahead of <base>, <unpushed> not on the remote (measured before this file's own commit)`.
  - With `unpushed` `None`: `… ahead of <base>, none known to be on the remote (no origin/<branch>) (measured …)`.
  - Not ready: `not complete — unresolved ledger entries: <id> (<text>), <id> (<text>); <the same counts clause>`.
  - An `Unreadable` ledger or delivery renders its part as `could not be read — <cause>`.
- **Tasks** — `<done> of <total> done (<done_points> of <total_points> story points)`.
- **Findings forms**
  - `FindingsFixed`: `<fixed> of <total> findings fixed`. For skeptic: `<fixed> of <total> net-new findings fixed`.
  - `PassedClean`: `passed clean (no findings)`.
- **Skip forms**
  - `NotEnabled`: `not enabled (authority: phases.<phase> is false on the phases: line the run's ledger recorded)`.
  - `SeededSkipped`: `skipped — seeded [-] at ledger creation (authority: <state_dir>/flow_progress/<branch>_progress.md)`.
  - `HeadlessSkipped`: `` skipped — this run was launched headless by the watcher, locally or on GitHub Actions, and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line the run's ledger recorded) ``. This is the wording `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override K` carries today, minus its closing sentence, which moves to owed-before-merge.
  - `NoUiTestPlan`: `skipped (no UI-test plan for this branch)`.
- **QA passed**
  - `QaPassed` with `round` `0`: `already complete (every UI test was already [x])`.
  - Otherwise: `passed on round <round>, with <fixed> finding(s) fixed across the rounds`.
  - When `blocked` is non-empty, either arm above is followed by `; <N> test(s) blocked — Test <T> — cause not recorded in any artifact; it is in the run log`, with `, Test <T> — cause not recorded in any artifact; it is in the run log` for each further number, `<N>` being the count. When `blocked` is `()`, nothing is added. This is the clause today's QA "passed" arm carries (`plugin/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary`); the cause is worded as unrecorded because no artifact this script reads holds it — never omitted and never `none`.
- **Branch review**
  - `Converged`: `converged on attempt <attempt>`.
  - `NotConverged`: `did not converge — no passing meta-review among <attempts>`.
- **Run gates** — `GatesPassed`: `passed on round <round>, covering <gates>, with <fixes> test fix(es) landed across the rounds`.
  - `<gates>` is `type check and tests`.
  - When `typecheck_run` is `False`, it is `` tests; type check not run (`commands.typecheck` is `<none>`) ``.
- **Best-effort steps**
  - `Written`: observations `<count> observation(s) logged → <path>`; digest `<count> clarification(s) digested → <path>`; docs `<count> doc commit(s) on the branch`.
  - `NothingToWrite`: `nothing to write`. Only observations and digest ever carry this form.
  - `NotCommitted`: observations `` written to <path> but not committed — no artifact records the cause; it is in the run log ``; digest the same line.
  - `NoDocsCommit`: `` no `docs: ` commit on the branch — whether the phase had nothing to write or failed is in the run log only ``.
  - `StatisticsWritten`: `` `<success_rate>` (pre-user-review), written to <path> ``.
  - `NotWritten(None)`: `no branch statistics were written — no artifact records the cause; it is in the run log`. `NotWritten(cause)`: `no branch statistics were written — <cause>`.
- **Unresolved and unreadable**
  - `Unresolved`: `not resolved — ledger entries <id>, <id> still [ ]`.
  - `Unreadable` anywhere: `could not be read — <cause>`.
- **Assumptions** — one `- Task <task>: <line>` per line, or `- none`.
- **Dispositioned units** — one `- <unit_label> — <cause>` per item, or `- none`.
- **Dispatch additions**
  - `📌 Dispatch additions: <count> recorded → <path>` when `count` > 0, else `📌 Dispatch additions: none`. These are the two forms of `plugin/instructions/dispatch_discipline_instructions.md` → `## The disclosure line`.
- **Owed before merge** — bullets in this order:
  - `- **Manual setup:**` followed by one indented `  - <item>` per item, or ` none`.
  - Only when `qa` is `HeadlessSkipped`: `- **QA:** run /devscene:branch-qa-test <branch> from a terminal session before merging.`
  - `- **Dispositioned units to settle:**` followed by the unit labels comma-separated, or ` none`.
  - `- **Unpushed commits:** <unpushed> not on the remote`. Write ` none` for `0`, and `` no push recorded for `<branch>` — all <ahead> are local `` for `None`.
- **Owed after merge** — `- **Corpus staleness:**`, then indented lines:
  - `NotReported`: `  - plan writer: not reported (no plan writer return reached the record)`.
  - `NoneReported`: `  - plan writer: none reported (the plan writer returned none)`.
  - `Reported`: one `  - plan writer: <entry>` per entry.
  - Then one `  - branch-reviewer: <entry>` and one `  - skeptic-reviewer: <entry>` per reviewer entry.
  - An unreadable record: `  - could not be read — <cause>`.

  Each entry is the reported text verbatim. It opens with its type, `stale-rule` or `undescribed-layer`, and carries the document and the restatement it owes, or the directory and the supervised step it owes, as the agents' `corpus_staleness` wording requires.

**The file write** (`host/run_summary.py` → `append_task_run_section(repo_root, state_dir, branch, section, needles) -> AppendResult(status: Literal["written", "unchanged"], section: str)`):

- When the file holds a line exactly `## Task run`, write nothing. Return `unchanged` with the file's section text, from that line up to the next line opening `## ` or the end of file, trailing newline kept.
- Otherwise pass `section` through `host/machine_paths.py` → `rewrite_machine_paths` with `needles`, then `scrub_absolute_paths`, in the order `host/clarification_digest_step.py` applies them. Append it:
  - when the file is absent, write `# Run summary — <branch>\n\n` and then the section;
  - when it is present, keep its bytes as an exact prefix, add `\n` only if it does not end in one, then one blank line, then the section.
- Write through `host/atomic_file.py` → `replace_file`, creating the directory. Return `written` with the section as written.

**Where this layer stops.** This module renders and writes the file. It commits nothing: the engine session commits through `--artifact run-summary`. It reads no record itself: Task 9's command calls the three readers and passes their values in. `render_task_run_section(phases, review, reports, *, branch, state_dir)` is pure.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_summary.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/summary_templates/task_run.md` (new, package data)
- `devscene-flow-host/tests/test_run_summary.py` (new)

**Work:**

- [ ] `host/summary_templates/task_run.md`: the template above. Read it the way `host/clarification_digest.py` → `digest_template` reads its package data, through `importlib.resources.files("devscene_flow_host.host")`, cached. `harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"*.
- [ ] `host/run_summary.py` → `render_task_run_section`. One function per form family. Every rendered value is flattened to one line before substitution, so an entry carrying a newline cannot break the section's shape. Substitute without a format engine that treats `{` or `$` in a value as syntax: a staleness entry may carry either.
- [ ] `host/run_summary.py` → `append_task_run_section` and `AppendResult`, as above. Write the docstring under *"The rule:"* and *"Deliberately not covered"*. That section says that committing, and the session's own witnessed additions, are not this module's.
- [ ] `tests/test_run_summary.py`:
  - **Render.** One case per form, against a literal expected line — `NotCommitted` for observations and for digest, and `NoDocsCommit`, among them — plus the three staleness states and reviewer entries. Also: `QaPassed(1, 0, (2, 5))` rendering exactly `passed on round 1, with 0 finding(s) fixed across the rounds; 2 test(s) blocked — Test 2 — cause not recorded in any artifact; it is in the run log, Test 5 — cause not recorded in any artifact; it is in the run log`, and `QaPassed(1, 0, ())` rendering exactly `passed on round 1, with 0 finding(s) fixed across the rounds` with no blocked clause; `HeadlessSkipped` adding the QA owed line and every other QA form leaving it out; assumptions listed under their tasks; `- none` with no assumption; the dispatch-additions `none` form; an `Unreadable` field rendering `could not be read — <cause>` while the section is still complete.
  - **Append.** A new file, starting with the header line. A file already holding a `## User-review round 1` section, whose bytes stay an exact prefix after the append. A second append, which returns `unchanged`, leaves the file byte-identical and returns the same section text. A section carrying the planted repository root and a home-like path, written with neither present.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_summary.py` passes.
- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them.
- The built wheel carries the template. `devscene-flow-host/pyproject.toml` → `[tool.hatch.build.targets.wheel]` packages `src/devscene_flow_host` whole, as it does `host/digest_templates/`. Confirm with `git ls-files devscene-flow-host/src/devscene_flow_host/host/summary_templates` after staging.

**Deviations from plan:**

- The `git ls-files … summary_templates` check was not run. Staging belongs to the commit step (`commit-on-branch.sh --unit`), and the implementer stages nothing. The claim rests on reading `devscene-flow-host/pyproject.toml` → `[tool.hatch.build.targets.wheel]` → `packages = ["src/devscene_flow_host"]`. The template sits under that directory beside `host/digest_templates/`, with no `__init__.py`, as those templates have.
- **Assumption:** `render_task_run_section` takes `reports: RunReports | Unreadable`, because `read_run_reports` raises `RecordError` and the plan asks for an unreadable-record line. Task 9's command catches the error and passes `Unreadable(str(error))`. This is reversible: it is one parameter type.
- **Assumption:** the plan words no form for an unreadable field of `TaskRunReview`, so each one renders `could not be read — <cause>` in its own slot. Assumptions and dispositions render `- could not be read — <cause>`. Dispatch additions render `📌 Dispatch additions: could not be read — <cause>`. Manual setup, units to settle and unpushed commits each render after their bold label. An unreadable delivery replaces the outcome's counts clause. An unreadable ledger renders `could not be read — <cause>; <counts clause>`. This is reversible: it is wording in `host/run_summary.py`.
- **Assumption:** `scrub_absolute_paths` gets `roots` set to the names directly under `/`, as `host/clarification_digest_step.py` → `_cleaner` passes them. This keeps a project route quoted in a staleness entry intact. This is reversible: it is one argument.
