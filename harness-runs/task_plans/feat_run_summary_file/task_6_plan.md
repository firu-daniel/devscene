### Task 6 — Read a task run's outcome and phase facts from the ledger and artifacts

**Goal:** Read, into plain frozen values, everything the run summary's **Outcome** line and its twelve **Phases** lines state. Each fact is either a value in one outcome form or `Unreadable(cause)`, never a guess and never "none" in place of a source that could not be read. This task also adds the one shared reader of the branch's commits, which Task 7 reuses.

**What the summary is, in brief.** `<state_dir>/run_summaries/<branch>.md` gets one task-run section, written by a script (Tasks 8 and 9). Every line comes from an artifact, a command or an agent's return. Where a source cannot be reached, the line says so. This task reads the sources; it renders nothing. The wording of each line is Task 8's.

**The forms — this task defines them in `records/task_run_phases.py`, and Task 8 renders exactly these** (all frozen dataclasses):

- `Unreadable(cause: str)` — the source could not be read. `cause` is one line naming the file or command and the failure.
- `LedgerOutcome(ready: bool, unresolved: tuple[tuple[str, str], ...])`.
  - `ready` is `True` when every ledger entry is `[x]` or `[-]`.
  - `unresolved` lists each `[ ]` entry as `(id, the ledger line's text after the id and its dot, whitespace-trimmed)`.
- `TasksDone(done, total, done_points, total_points)` — the story index's `## Phase 2 Readiness — Ordered Fix List` entries, counting `[x]` and summing each entry's `_(points: N)_`. An entry with no points tag counts 0 points.
- `FindingsFixed(fixed, total)` — `[x]` entries and all entries of a review index's readiness list. `total` ≥ 1.
- `PassedClean()` — the review's index is committed and its readiness list has no entry.
- `NotEnabled(phase: str)` — the phase's entries are `[-]` and the ledger's recorded `## Run mode` → `- phases:` line has that phase `false`.
- `SeededSkipped()` — the entries are `[-]` and the recorded `phases:` line does not explain it. For QA, the `remote-skipped:` line does not explain it either.
- `HeadlessSkipped()` — QA only: the recorded `remote-skipped:` line names `qa` and the recorded `phases:` line has `qa=true`.
- `NoUiTestPlan()` — QA only: `E` is `[x]` and `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md` is absent.
- `QaPassed(round, fixed)` — QA only: `E` is `[x]` with a UI-test index.
  - `round` is the number of QA round folders, `<state_dir>/qa_reviews/<branch>_qa_review/` then `<branch>_qa_review_<n>/`. A `round` of `0` means every UI test was already `[x]`.
  - `fixed` is the `[x]` count across each round folder's `qa_review_0.md`.
- `Converged(attempt)` / `NotConverged(attempts)` — the branch review's meta-review folder, `<state_dir>/review_plan_reviews/<branch>/`.
  - Its `review_<n>.md` files are taken in ascending `<n>`. A file passes when it carries no `## Must Fix` heading outside fenced blocks; `plugin/agents/review-plan-reviewer.md` → `## Output contract` writes a `PASS` with no such section.
  - `attempt` is the 1-based position of the first passing file. `NotConverged` carries the file count when none passes.
- `GatesPassed(round, fixes, typecheck_run)` — the same derivation `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` makes, for gate key `task`.
  - `round` is 1 + the complete test fix plan indices.
  - `fixes` is the `[x]` count across them.
  - `typecheck_run` is `False` exactly when `devscene.config.json` → `commands.typecheck` is `<none>`.
  - Reuse `records/test_fix_plans.py` (`list_fix_plan_indices`, `read_index_text`, `has_open_entry`); never re-derive what it reads.
- `Written(count, path)` — a best-effort step's committed file.
  - Improvement observations: `count` is the `^## ` entry headings in `<state_dir>/improvement_observations/<branch>.md`.
  - Clarification digest: `count` is the `^## question_` block headings in `<state_dir>/clarification_digests/<branch>.md`.
  - Docs: `count` is the branch commits whose subject opens `docs: `, and `path` is `None`.
- `NothingToWrite()` — observations and digest only: the step's ledger entry (`Do` / `Dc`) is `[x]` and its file is **absent** from the working tree. Never used for docs.
- `NotCommitted(path)` — observations and digest only: the ledger entry is `[x]` and the file is **present but untracked**. The ledger marks these steps `[x]` on failure too (`host/ledger_templates/task.md`: *"…, or failed with the cause logged"*), and a refused first commit leaves the written file untracked (`plugin/instructions/plan_orchestration_instructions_autonomous.md`'s commit-point list: *"an untracked first write is left alone on a refusal or failure"*). So the step wrote something that did not land; no artifact records why. `path` is the repo-relative file path.
- `NoDocsCommit()` — docs only: `Dd` is `[x]` and the branch carries no commit whose subject opens `docs: `. No artifact tells a docs phase that had nothing to write from one that failed, so this form claims neither.
- `StatisticsWritten(success_rate, path)` — `<state_dir>/branch_statistics/<branch>/statistics.md` is tracked. `success_rate` is the value in its `## Summary` line `` - `success_rate`: **`<value>`** ``, the shape `plugin/samples/sample_statistics.md` shows.
- `NotWritten(cause: str | None)` — statistics only, never generalised to the other steps: `Ds` is `[x]` and no file is tracked. `cause` is `None` here, because no artifact records one.
- `Unresolved(ids)` — a phase whose ledger entries include a `[ ]`.

`TaskRunPhases(outcome, tasks, parity, architecture, branch_review, review_fixes, skeptic, qa, run_gates, docs, statistics, observations, digest)` holds one of the above, or `Unreadable`, per field. `read_task_run_phases(repo_root, config, branch) -> TaskRunPhases` builds it. It never raises for an unreadable source: each field reads its own sources and becomes `Unreadable` on a `RecordError` or `OSError`, so one bad file never blanks the rest. A missing ledger makes every ledger-dependent field `Unreadable` with the ledger's own `_missing` message.

**Which entries and paths each phase reads.**

| Phase | Ledger entries | Index or file |
|---|---|---|
| Business-parity review | `A1.5g`, `A1.5f`; recorded `parity` | `<state_dir>/business_parity_branch_reviews/<branch>_parity_review.md` |
| Architecture review | `A2g`, `A2f` | `<state_dir>/architecture_branch_reviews/<branch>_arch_review.md` |
| Branch review | `Bg`, `Bm` | `<state_dir>/review_plan_reviews/<branch>/` |
| Review fixes | `C` | `<state_dir>/code_reviews/<branch>_code_review.md` |
| Skeptic review | `C2g`, `C2m`, `C2f` | `<state_dir>/skeptic_reviews/<branch>_skeptic_review.md` |
| Run gates | `G` | test fix plan indices, gate key `task` |
| QA | `E`; recorded `qa` | UI-test index, QA round folders |
| Docs | `Dd`; recorded `docs` | branch commits |
| Statistics | `Ds` | the statistics file |
| Observations | `Do` | the observations file |
| Clarification digest | `Dc` | the digest file |
| Tasks | `A` | `<state_dir>/story_plans/<branch>_story_plan.md` |

Reuse the existing readers:

- `records/ledger.py` → `read_ledger_entries` and `ledger_path`;
- `records/readiness.py` → `read_readiness`, for readiness entries;
- `records/git_tracked.py` → `is_tracked` and `committed_text`, for "tracked" and committed content.

**The branch commits** (`records/branch_commits.py`, new, imported by Task 7): `read_branch_commits(repo_root, default_branch) -> BranchCommits(base: str, commits: tuple[BranchCommit(subject: str, body: str), ...])`.

- It lists `origin/<default_branch>..HEAD` with `git log` in a fixed argument vector, using a format that separates subject from body unambiguously.
- When that errors because `origin/<default_branch>` does not exist, it retries once with `<default_branch>..HEAD` and reports that base. This is the fallback `### D.2 Done summary` → **Branch delivery** already uses.
- Any other failure raises `RecordError` naming the command.

**Where this layer stops.** These modules read and return values only. They write nothing, decide no wording and run no commit. Task 7 reads the review and hand-off facts, Task 8 renders both, and Task 9 calls both from the command.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/task_run_phases.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/branch_commits.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/config.py` → `HarnessConfig`. Add `typecheck_command: str | None = None` read from `commands.typecheck`, condensed to one line in the docstring, with its `RecordError` case for a non-string value.
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. Add a reader of the recorded `- phases:` and `- remote-skipped:` lines in `## Run mode`: `read_recorded_run_mode(repo_root, state_dir, branch) -> RecordedRunMode(phases: Mapping[str, bool], remote_skipped: tuple[str, ...])`. A malformed line is a `RecordError`. Update the module docstring, which today says those lines are read "for nobody".
- `devscene-flow-host/tests/test_task_run_phases.py` (new), `devscene-flow-host/tests/test_branch_commits.py` (new), `devscene-flow-host/tests/test_config.py`, `devscene-flow-host/tests/test_ledger.py`

**Work:**

- [ ] `records/branch_commits.py` and its tests. Plant a fixture repository under `tmp_path` with an `origin` remote-tracking ref and a branch with three commits: one `docs: ` subject, and one carrying a `record disposition of Task 2 — <cause>` body line. Assert the subjects and bodies come back exactly. Assert the fallback base is reported when `origin/<default_branch>` is absent.
- [ ] `records/config.py` (`typecheck_command`) and `records/ledger.py` (`read_recorded_run_mode`), each with its exact-message `RecordError` cases added to `tests/test_config.py` and `tests/test_ledger.py`.
- [ ] `records/task_run_phases.py`: the forms and `read_task_run_phases`, per the table and form definitions above. Write the docstring under *"The rule:"* and *"Deliberately not covered"*. That section states that a best-effort step's failure cause lives only in the run log, which is why `NotWritten.cause` is `None`, `NotCommitted` carries no cause, and `NoDocsCommit` does not say whether the docs phase wrote nothing or failed.
- [ ] `tests/test_task_run_phases.py`: plant ledgers copied from `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md` with marks filled in, and add one case per form. At least:
  - parity `NotEnabled` (`parity=false`, `[-]`);
  - parity `SeededSkipped` (`parity=true`, `[-]`);
  - QA `HeadlessSkipped` (`qa=true`, `remote-skipped: qa`, `E [-]`);
  - QA `NotEnabled`;
  - QA `NoUiTestPlan`;
  - architecture `PassedClean` and `FindingsFixed`;
  - `Converged` on attempt 2;
  - `GatesPassed` on round 2 with `typecheck_run` `False` under `<none>`;
  - `Written` for observations, digest and docs;
  - `NothingToWrite` for observations and for digest, each with its file absent;
  - `NotCommitted` for observations and for digest, each with its `[x]` entry and its file present but untracked — the case the step's line must never read as nothing to write;
  - `NoDocsCommit` with `Dd` `[x]` and no `docs: ` commit;
  - `StatisticsWritten` and `NotWritten(None)` for statistics;
  - a `LedgerOutcome` with one `[ ]` entry named;
  - an unreadable source, such as a story index that is a directory, giving `Unreadable` in that field alone while the others still read.

  Every expected value is a literal written from the rules.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_task_run_phases.py` passes, and likewise for `tests/test_branch_commits.py`, `tests/test_config.py` and `tests/test_ledger.py`.
- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them.
- Neither new module imports from `host` or `graphscene`.
