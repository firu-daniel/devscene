# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_10_plan.md` — a fourth private copy of the put-back-to-`HEAD`-and-restage rule** (`.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"*, *"Before adding a copy of anything, grep for it"*)
   This rule already has three private copies: `host/run_reports.py` → `_put_back_committed`, `host/clarification_digest_step.py` → `_put_back_committed` and `host/observations.py` → `Observations._put_back_committed`. Task 5 makes the observations copy public as `Observations.put_back`. Task 10 still asks for another copy for the run summary, "mirroring `host/clarification_digest_step.py` → `_commit`, `_not_committed` and `_put_back_committed` with this artifact". This follows existing precedent and no wrong result follows today, so it is not a Must Fix. A shared `host` helper would give the rule one owner: write `HEAD`'s bytes when the file is tracked, then after a ref lock make one `commit_artifact` call with no flip and no push. The run-complete step could adopt it now and the older copies could move to it later. The finding from round 0 still stands.

2. **`task_1_plan.md` — the `"D"` grep in Verification contradicts the current tree** (outside this review's lens, so it does not gate the round)
   The Verification bullet says: "`grep -rn '"D"' devscene-flow-host/src/devscene_flow_host/` prints the new constant's line, and no line outside `records/ledger.py` spells the id as a literal". But the tree already has three matches: `host/statistics_run.py` → `STATISTICS_PAUSE_PHASE: Final = "D"`, `host/observations_run.py` → `OBSERVATIONS_PAUSE_PHASE` and `host/clarification_digest_run.py` → `CLARIFICATION_DIGEST_PAUSE_PHASE`. Task 11 adds a fourth, `RUN_COMPLETE_PAUSE_PHASE: Final = "D"`. Those are pause-phase names, not uses of the ledger id. As worded, the check cannot pass. An implementer might "fix" it by editing modules outside Task 1's targets. Narrow the grep to `ENTRY` constants, or exclude the `*_PAUSE_PHASE` lines.

## Nice to Have
1. **`task_2_plan.md` — the model's doc comment is reworded before the schema's description** (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1)
   This changes the description of an existing key and adds no new shape. Task 19 aligns the schema and `docs/config.md`, so the four places disagree only between Task 2's and Task 19's commits. Moving the `cli/src/config/model.ts` wording change into Task 19 would close that gap. The finding from round 0 still stands.
