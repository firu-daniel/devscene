# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **The maintainer document's list of what a command change reaches stays one pair short** — `task_13_plan.md`. Task 1 makes `records/survey_range.py` build the since-last-survey pair and `tests/test_docs_survey_agreement.py` hold it equal to the instructions. `docs/instruction-files.md` → `### The docs target list` still says only *"A change to `### Paths that need no survey` or to the whole-branch commands"* reaches those two files, and no task changes it. Task 3 adds the same kind of coupling: `MOVED_CAUSE` and `MISSED_REASON` in `host/docs_target_edits.py` are held to the instructions by `tests/test_docs_target_edits.py`. The sentence describes the tool and no step fails, so this does not block.
   **Fix:** add `docs/instruction-files.md` to Task 13's `### Targets`, with a Work bullet that names both command pairs in that sentence and adds the two literals with their module and suite.
