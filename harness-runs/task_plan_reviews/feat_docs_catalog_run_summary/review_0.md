# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` — the usage change breaks a test the task does not edit**
   Task 5 adds `write-docs` to `USAGE` in `devscene-run-report/src/devscene_run_report/commands/run_summary.py`. The full usage line is asserted literally in two suites, not one. `devscene-run-report/tests/test_run_summary_command.py` → `test_report_is_refused_with_the_usage_line` is a target. `devscene-run-report/tests/test_review_round_command.py` → `_USAGE_LINE` is not: it spells `usage: devscene-run-summary write <branch> | write-round <branch> | put-back <branch>`, and its refusal case asserts `_Result(1, "", _USAGE_LINE)`. Task 5 names that file only as the model for `_repo`, and no other task edits it. The per-unit test-run rule also keeps the implementer from running it, so the break shows only at Run gates.
   **Raised against:** "`devscene-run-report/tests/test_run_summary_command.py` — the usage text only."
   **Must hold:** Every test file that asserts the command's usage line literally is a target of the task that changes `USAGE`, and passes after that task.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 5 and adds `write-docs` to `USAGE`, then the usage-refusal case of `devscene-run-report/tests/test_review_round_command.py` fails, because its `_USAGE_LINE` still spells the three-verb line.
   **Fix:** In `task_5_plan.md`, add `devscene-run-report/tests/test_review_round_command.py` — the usage text only — to `### Targets`. Add its `_USAGE_LINE` edit to the Work list without exceeding five bullets, and name the file in the Verification bullet that covers `tests/test_run_summary_command.py`.

## Should Fix
1. **Story index, `## Scope register` — two sites no derivation entry reaches.**
   - `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says the autonomous docs flow "commits through the wrapper's subject form `<path>... -- <subject>`". Task 15 adds an `--artifact run-summary --push` commit to that flow, so the sentence becomes incomplete. The site has no row. It takes `no-change` as a conventions document, with the staleness recorded for a supervised follow-up, as rows 3 and 4 do.
   - `plugin/commands/branch-start-docs-autonomous.md` is row 38, but only as "read by hand"; neither stated entry reaches it.
   - Corrected command entry, strictly wider: `git grep -l -i -E "run_summaries|run-summary|run summary|docs_catalog_documents|docs[- ]catalog (run|orchestrator|autonomous)|docs run|docs flow|docs-autonomous" -- "*.md" "*.txt" "schemas/*.json" "cli/templates/scripts/flows/*.json" ":!harness-runs" ":!docs/*research*" ":!examples" ":!CHANGELOG.md"`. Every further file it reaches needs a row; those I read (`docs/outer-loop-verification.md`, `docs/retrieval.md`, `docs/sandbox-record.md`, `plugin/agents/docs-reviewer.md`, `plugin/instructions/dispatch_discipline_instructions.md`) hold nothing this branch falsifies.
2. **`task_15_plan.md` — the new commit form and `## Commit mechanics (single source of truth)` disagree in one file.** That section tells the session to issue the push "as its **own** Bash call, never in the same call as the commit", and its exit list has no exit 4. The new section pushes with `--push` and acts on exit 4. Have the task scope the existing section to the document commits, or say in the new section that its call carries its own push and exits.
3. **`task_6_plan.md` — an uncommitted section can be committed later with old figures.** After a refused commit on a branch with no committed summary, the section stays on disk. The next launch's `write-docs` answers `unchanged:` with that text (`render/run_summary.py` → `append_section`), and the driver commits it. If a person added a checklist entry in between, the committed section leaves out the documents written since. State whether that is accepted, or have the write step drop a docs section `HEAD` does not hold before it writes.

## Nice to Have
1. **`task_8_plan.md`** — a blank line is missing before `**Work:**` and before `**Verification:**`.
