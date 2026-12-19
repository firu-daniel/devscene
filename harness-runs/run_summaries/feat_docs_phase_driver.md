# Run summary — feat_docs_phase_driver

## Task run

**Outcome:** ready for review — 54 commit(s) on feat_docs_phase_driver ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 18 of 18 done (279 of 279 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 3 of 3 findings fixed
- **Branch review:** converged on attempt 2
- **Review fixes:** 7 of 7 findings fixed
- **Skeptic review:** 2 of 2 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_docs_phase_driver/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_docs_phase_driver.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 6: a slug and path the section lists twice are changed in both places, so a later step does not find the second one open again; reversible, in `_matching`'s callers alone.
- Task 6: `with_index` adds nothing when any entry already has the index's path, which makes applying it twice safe; reversible, one condition.
- Task 8: `append_needs_review` raises the same `RecordError` when the register or a folder above it is a symbolic link, from the constraint against writing through one. Reversible: one call in one function.
- Task 8: an entry's values are flattened with `one_line`, so a report with line breaks is verbatim but for those. Reversible: one line in `_entry`.
- Task 9: the plan gives the executor `observations` without saying what it adds. It adds one `agent-contract` observation the first time a report is kept, as the survey's executor does; `phase_disabled` and `blocker` add none, since Task 11's `close` adds the `silent-failure` one. Reversible: one call.
- Task 9: reports and notes are kept from a refused answer too, once each, so a retry that does not repeat a report does not lose it. Reversible: the order of two statements.
- Task 9: a symbolic link at the target's path is not a regular file, as Task 8's `put_back` refuses one. Reversible: one condition.
- Task 9: an `index` answer also gets the new digest and clears `cause`, since Task 10 trusts a `passed` record only with its document's digest. Reversible: two fields.
- Task 9: each line of `<written_documents>` is `- <slug> · <action> · <path>`, the plan and the plugin giving the fields but no format. Reversible: one constant.
- Task 10: a record written over an earlier one of the same target keeps that one's `missed` and `reports`, which are still to be recorded; reversible, one line in `_record`.
- Task 10: a `P` at the step `open` under an uncommitted `[x]` counts as no `P`, since the tick is newer than the record and `save` has no case for `open`; reversible, one condition in `_cut_short`.
- Task 11: `save` answers `recheck` for a record at the step `open` or `refused` too, which the plan gives no entry for; reversible, one condition in `_still_there`.
- Task 11: a recorded cause that is blank, not `None`, closes the entry as `the recorded cause is empty`, since the list cannot hold a skipped entry without a cause and the close would otherwise stop the phase; reversible, one expression in `close`.
- Task 11: a list or register that `save` cannot write has the cause `its records could not be written: <error>`, so it does not read as a refused commit; reversible, one constant.
- Task 11: a register that `close` cannot write, and a list that `finish` cannot read, are one log line each, and the phase goes on; reversible, in `close` and `finish`.
- Task 12: a committed `result: targets` with no entry is `listed`, as a section that does not parse. The reader raises `ValueError` for it, so it was `not_surveyed` before, and ticked `Dd`. Reversible: one `except` clause in `_decide`.
- Task 12: the table's step-mode outcome of `next_docs_target` is `write`, the forward route, as `survey` is `check_docs_survey`'s. No session walks this graph. Reversible: one value.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/conventions.md → `## Commit-message policy`. Its commit-class table and its list of subjects the flow builds have no entry for a document commit, and it says a flow commit point's subject is declared in `ucl_artifact`'s table. Task 1 adds the artifact kind `docs-document`, whose subject `docs: <new|update> <title>` the commit wrapper builds from the document's first heading, at most 72 bytes. The restatement would add that commit class with the prefix `docs`, and name `ucl_document_subject` in `cli/templates/scripts/lib/unit-commit-lib.sh` as the second source of an artifact subject. Follow-up: a supervised `/devscene:analyze conventions` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md, `## Shared code and constants`: it says a ref-lock retry for a caller with no GraphScene attempt rules behind it is resolved only by `commit_artifact_retrying`. Task 11 adds `commit_artifact_twice` beside it in `host/commit_points.py`. Restated, the rule names that module as the one home of the retry: `commit_artifact_retrying` for a ref lock alone, `commit_artifact_twice` for one more call after any refusal. Follow-up: a supervised `/devscene:analyze` of that document, or a hand edit.
  - plan writer: stale-rule — .claude/context/conventions.md, `## Commit-message policy`: its account of the subjects the flow builds lacks the new document subject. Task 1 makes a `docs-document` commit's subject `docs: <new|update> <title>`, the title read from the document's first heading. Restated, the policy lists that form beside the fixed artifact subjects. Follow-up: a supervised `/devscene:analyze` of that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/conventions.md → `## Commit-message policy` does not describe the subject Task 1 adds. The wrapper will build a `docs-document` commit's subject as `docs: <new|update> <title>`, with the title read from the document's first `# ` heading, or from its file name when there is none, so the `docs` prefix and a subject that is not a fixed form are both missing from the policy. The restatement would add this commit class and its subject source. Follow-up: a supervised `/devscene:analyze conventions` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/conventions.md → `## Commit-message policy` has no commit class for a document commit and says a flow commit point's subject is declared in `ucl_artifact`'s table. This branch adds the `docs-document` artifact, whose subject `docs: <new|update> <title>` is built by `ucl_document_subject` from the document's first heading. Follow-up: a supervised `/devscene:analyze conventions` re-run or a hand edit that adds the class and names that function as the second source of an artifact subject.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md → `## Shared code and constants` says a ref-lock retry for a caller with no GraphScene attempt rules behind it is resolved only by `commit_artifact_retrying`. This branch adds `commit_artifact_twice` beside it in `host/commit_points.py`. Follow-up: a supervised `/devscene:analyze` of that document or a hand edit that names the module as the one home of the retry, through both functions.
  - skeptic-reviewer: stale-rule: .claude/context/conventions.md → `## Commit-message policy` says a flow commit point's subject is declared in `ucl_artifact`'s table, and lists no class for a document commit. This branch adds the artifact kind `docs-document`, whose subject `docs: <new|update> <title>` is built by `ucl_document_subject` in `cli/templates/scripts/lib/unit-commit-lib.sh` from the document's first heading, at most 72 bytes. Follow-up: a supervised `/devscene:analyze conventions` re-run or a hand edit that adds this commit class and names its subject source.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md → `## Shared code and constants` says a ref-lock retry for a caller with no GraphScene attempt rules behind it is resolved only by `commit_artifact_retrying`. This branch adds `commit_artifact_twice` beside it in `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`. Follow-up: a supervised `/devscene:analyze` of that document or a hand edit that names the module as the one home of the retry, `commit_artifact_retrying` for a ref lock alone and `commit_artifact_twice` for one more call after any refusal.
