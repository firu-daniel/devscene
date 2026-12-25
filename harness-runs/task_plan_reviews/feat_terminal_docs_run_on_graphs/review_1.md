# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix

1. **`task_3_plan.md` — no task fills `TerminalRecord.users_paths`, the field that keeps a user's draft from being put back**
   Task 2 defines `users_paths` as "the paths that were uncommitted when the agents went out" and leaves what writes a value to Tasks 3, 4 and 9. Task 5 relies on it: its `may_put_back` refuses exactly those paths. Task 3 owns `hold`, the one function that writes the record, and lists what `hold` writes: the new `step`, the `checklist` digest and the two place digests. `users_paths` is not in that list, `hold` has no parameter for it, and Task 4's calls to `hold` pass none. `terminal_drive.py` is not a target of Task 5. A search of the plan finds the field in Tasks 2 and 5 only. No planned test would show the gap: Task 5's only put-back case is one refused path in `test_docs_documents_dispatch.py`, and none of Task 11's listed cases has an agent name another document than its own. The path matters because `docs_documents_dispatch.py` → `_put_back_named` returns any document of the docs tree that an answer names by mistake to `HEAD`, or deletes it when it is untracked.
   **Raised against:** "the last writing the record with a new `step`, the given `checklist` digest and the walk's and the progress file's digests as `place_digests` gives them"
   **Must hold:** one named task writes `users_paths` at every hand-out, from a stated source, and the task that reads it restates how it gets the value.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 3 writes `hold` as listed, then the record carries no user paths, and a `docs-writer` answer that names the user's uncommitted draft has that draft deleted or returned to `HEAD`.
   **Fix:** In Task 3's `hold` bullet, say that `hold` also sets `users_paths` to the paths `records/git_tracked.py` → `uncommitted_changes` gives when the agents go out, and add a case to `test_terminal_drive.py` that asserts it. In `task_5_plan.md`, name Tasks 2 and 3 in `**Depends on:**` for the field and say that the row reads it from the record on disk when it resumes. Add a case to `test_users_changes.py` where an answer names a user's untracked draft and the draft's bytes stay.

2. **`task_20_plan.md` — `docs/sandbox-record.md` keeps a pointer to a heading this plan removes**
   Residual 19 of `docs/sandbox-record.md` cites `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)`. Task 16 moves that section to `plugin/instructions/commit_calls.md` and Task 17 removes the old copy. Row 44 of the story index's `## Scope register` leaves the file unchanged as "a dated record". It is not one: its title is "the document of record", its first lines say that it "owns the model and the residuals", and its history shows it kept current by later branches. The same sentence calls the docs flows' per-document commit the "one remaining flow caller" of the plain form. After this branch only the docs phase makes that commit, since a docs catalog run commits through `--artifact docs-catalog-document` on both routes.
   **Raised against:** "cites the docs flow for unattended commit messages in a dated record" (story index, `## Scope register` row 44)
   **Must hold:** after the branch, every living document that cites the commit rules names the file that holds them.
   **Class:** Broken contract
   **Failure:** If a maintainer follows residual 19's citation after Task 17 lands, then the heading it names is not in the file it names.
   **Fix:** Add `docs/sandbox-record.md` to Task 20's `### Targets` with one `**Work:**` bullet: point residual 19 at `plugin/instructions/commit_calls.md` → `## Commit mechanics (single source of truth)`, and name the docs phase as the plain form's caller. Change row 44's disposition to `change`, owned by Task 20.

## Should Fix

1. **Story index, `## Scope register` — three sites that no derivation entry reaches.** Entries A, B and C were re-run and entry D was re-walked; every site they reach is a row. These are not reached and have no row:
   - `plugin/instructions/prompt_injection_screen.md`, which Task 18 already changes.
   - `plugin/instructions/untrusted_input.md` → `## Where a report goes`, the `docs-writer` row ("the docs orchestrator copies it into"). On a docs catalog run the flow host does this on both routes.
   - `plugin/instructions/plan_orchestration_instructions_autonomous.md` ("The exception is the docs flows' free-form commits"). After this branch only the docs phase makes such commits.

   Corrected entry A, strictly wider than the one on the page: add `|docs engine|docs orchestrator|docs flows` to its pattern and keep its pathspecs. It was run in that form. It reaches these three, plus `docs/cli.md` and `docs/remote-execution.md`, which are rows 38 and 40 already.

2. **`task_14_plan.md` — two flow-host docstrings go stale and no task names them.** `host/setup_functions.py` cites step 4 of `plugin/commands/branch-start-docs-autonomous.md` ("Confirm the checklist exists"), which Task 17 removes. `records/branch_artifacts.py` gives `docs_orchestration_instructions_autonomous.md` as the file that names `DOCS_CHECKLIST`, a path the cut may leave out of it. Task 14 already corrects the docstring of `docs_checklist.py` and could take both.

3. **`task_9_plan.md` — archiving is stated without the engine's own `consumed` and `held`.** "archive the pairs that were answered when it began" takes every answered pair, on a dispatch and on a park at a held push alike. `run_engine` returns in `held` the pairs that a park at a held push did not use. No loss was found for a docs catalog run, whose only answers lift a failed call's park or confirm a push. The task should say so, because later branches reuse this code for flows whose answers do matter, and the ledger holds that "An answered park is archived only once the unit it rules on has landed".

4. **`task_17_plan.md` and `task_20_plan.md` — a closed list is wrong between two commits.** Task 17 ends the docs flow's use of `dispatch_discipline_instructions.md`, and Task 20 corrects the list in `docs/instruction-files.md` three tasks later. That document asks for both in the same change. No tree guard holds this list, so nothing fails. Task 17 could name Task 20 as the task that corrects it.
