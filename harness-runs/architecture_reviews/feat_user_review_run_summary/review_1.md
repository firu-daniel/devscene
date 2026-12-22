# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`task_1_plan.md`: `REVIEW_FIX_PLAN` retypes a directory name that has an owner.** The planned literal `"{state_dir}/user_reviews/{branch}_fix_plan{suffix}"` restates `REVIEWS_DIRECTORY`, which `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py` owns and today's `host/fix_item_row.py` → `_FIX_PLAN` imports. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has other modules import such a name from its owner. Build the template from `REVIEWS_DIRECTORY`; its value stays the same text.
- **`task_8_plan.md`: the heading's shell and command readers are not named at its owner.** Task 8 calls `## User-review round <n>` a contract, and Task 11 declares the copy in `harness-run-lib.sh`'s header, but nothing asks `render/review_round.py`'s docstring to name its readers (`hr_round_summary_heading` and `plugin/commands/branch-status.md`). A later rename in Python would not point to them. Add that to the module docstring, as `cli/src/flowHost/layout.ts` and `cli/src/retrieval/pythonBackend.ts` do for their mirrors.
