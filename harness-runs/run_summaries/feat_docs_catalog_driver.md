# Run summary — feat_docs_catalog_driver

## Task run

**Outcome:** ready for review — 49 commit(s) on feat_docs_catalog_driver ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 20 of 20 done (296 of 296 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 1 of 1 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_docs_catalog_driver/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_docs_catalog_driver.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 4: `existing_documents` takes the `CatalogEntry`, and its refusal names the entry's slug and the refused path, not the checklist file, since the planned signature passes no checklist path; the caller can add it, and nothing calls the function yet.
- Task 4: the `;` and `+` separators of the `existing:` token also match when a line break stands in for one of their blanks, because an entry blob may wrap over several lines; one regular expression each, so easily narrowed.
- Task 4: `title:` is read only before the `entry:` line, because the entry is everything after `entry:` to the end of the block; a later `title:` line belongs to the entry text.
- Task 5: the returned box lines read as they do after opening (`- [ ] …`), without blanks around them; reversible, since Task 12 only narrates them.
- Task 5: a checklist on disk that is not UTF-8 text is a `RecordError` worded as `committed_text` words it; reversible, since no caller exists yet.
- Task 9: an error before an entry is chosen (the configuration or the checklist cannot be read) has no entry to name, so it narrates `docs: the checklist's open entries stay open: <cause>`. Reversible: it is one log line that nothing parses.
- Task 9: the new `open` record keeps the earlier `reports` when the slug and path are the entry's, also after the entry's text was edited, and drops those of another entry, which would be registered under the wrong slug. Reversible: it is one condition in `_step`.
- Task 10: `leave` also keeps the record's `cause` when it sets the record back to `open`, so a second call narrates the same line. Reversible: Task 9's `next` drops it when the entry starts over.
- Task 10: `leave` takes the entry from the progress record, and from `state.target` when no record can be read. With neither, it narrates Task 9's `docs: the checklist's open entries stay open: <cause>`. Reversible: it is one branch in `leave`.
- Task 10: `CatalogCommits` takes an `Observations`, because the shared `report_push` needs one; it writes no observations file. Reversible: it is one constructor argument.
- Task 12: a box opened again is narrated as `[run-drive] checklist: opened again, since no commit holds its tick: <box line>`. Reversible: the plan gives no wording, and nothing parses the line.
- Task 13: "each box ticked in it" is read as each box the commit ticks against its parent, because `OPEN_CHECKLIST` holds ticked entries whose documents the start's suites never plant. Reversible: it is one set difference in `docs_catalog_drive_run.py` → `assert_ticks_have_documents`.
- Task 15: a session STOP, PAUSE or the kill switch is raised in finishes first, since the drive reads them only between two steps, so the next launch in the same copy takes the step after it: a review after a finished writing or revision, the commit alone after a finished review. Only an overload and `SIGKILL` cut a session short, and those cases assert that its step is made again. Reversible: it changes test expectations alone.
- Task 17: in a job, only the log line carries the new text. The `paused` notification sent once the automatic resumes are used up is `run_job`'s, not `classify_run_exit`'s, and still reads "the session ended before its ledger finished"; the plan names `classify_run_exit` alone and keeps the job route as it is. Reversible: a wording change in `run_job`'s `unfinished)` arm.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/conventions.md → ## Commit-message policy. Its commit-class table and its built-subject rule know only `--artifact docs-document` with `docs: <new|update> <title>`, and name that kind as the only exception to the fixed-form table. This branch adds `--artifact docs-catalog-document`, whose built subject is `docs: <title>`. The restatement would name both kinds in the table, the built-subject paragraph and the exception. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md → ## What accompanies a new unit here, the row `A new engine row`. It requires every new row to have a runner in `_ROW_RUNNERS` and a resolved check in `run_engine`'s step 6. The `docs` engine's new row `docs_catalog_documents` owns no ledger entry, is run directly after the setup row on every launch, and has neither. The restatement would exempt a `docs` engine row and say that it owns no ledger id and enters its graph from the start. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/conventions.md → `## Commit-message policy` — its commit-class table and its built-subject rule name `docs-document` as the only document commit whose subject is built, and this branch adds the kind `docs-catalog-document`, whose subject is `docs: <title>`. The restatement adds that kind to the table, to the built-subject rule and to the exception in the fixed-form rule. Follow-up: a supervised `/devscene:analyze` re-run for that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md → `## What accompanies a new unit here`, row `A new engine row` — it asks every engine row for a resolved check, and the `docs` engine's documents row has none because it owns no ledger entry. The restatement keeps the table row and the `_ROW_RUNNERS` runner for every row and limits the resolved check to rows that own a ledger entry. Follow-up: a supervised `/devscene:analyze` re-run for that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/conventions.md → ## Commit-message policy. Its table and its built-subject rule omit the new commit kind docs-catalog-document, whose subject is docs: <title>. The restatement adds that kind. Follow-up: a supervised /devscene:analyze re-run on that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md → ## What accompanies a new unit here. Its engine-row rule asks every row for a resolved check, but the docs engine's documents row has none because it owns no ledger entry. The same document's rule that a failed function call parks and resumes at its own node, except in two setup rows, also becomes false, because Task 12 discards the documents row's saved walk and every launch enters at next. The restatement exempts a row that owns no ledger entry from the first rule and adds the documents row to the exceptions of the second. Follow-up: a supervised /devscene:analyze re-run on that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/conventions.md → ## Commit-message policy — its table and its built-subject rule omit the new commit kind for a docs catalog document (Task 1); the restatement adds that kind and its subject. Follow-up: a supervised /devscene:analyze conventions re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md → ## What accompanies a new unit here — its engine-row rule asks every row for a resolved check, which the docs engine's documents row has none of because it owns no ledger entry; the restatement exempts a row that owns no ledger entry. Follow-up: a supervised /devscene:analyze devscene-flow-host re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/conventions.md → ## Commit-message policy. Its commit-class table, its built-subject rule and the exception in its fixed-form rule name only `--artifact docs-document`; this branch adds `docs-catalog-document`, whose built subject is `docs: <title>`. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md → ## What accompanies a new unit here, row `A new engine row`, asks every row for a resolved check, and the `docs` engine's documents row has none because it owns no ledger entry. In the same document, ## Errors says a failed function call resumes at its own node except in two setup rows, and the documents row now also starts its graph again. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/conventions.md → ## Commit-message policy. Its commit-class table, its built-subject rule and the exception in its fixed-form rule name only `--artifact docs-document`, with `docs: <new|update> <title>`. This branch adds `--artifact docs-catalog-document`, whose built subject is `docs: <title>`. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit that names both kinds in all three places.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md → ## What accompanies a new unit here, the row `A new engine row`, asks every engine row for a resolved check, which the `docs` engine's `docs_catalog_documents` row does not have because it owns no ledger entry. The same document's rule that a failed function call parks and resumes at its own node `except in two setup rows` is also false now: the documents row's saved walk is discarded at every launch, so it starts again from `next`. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit that exempts a row owning no ledger entry from the first rule and adds the documents row to the exceptions of the second.
