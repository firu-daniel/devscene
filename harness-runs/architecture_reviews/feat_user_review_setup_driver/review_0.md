# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`feat_user_review_setup_driver_story_plan.md` / `task_1_plan.md` — the reader of `RU` lands before the contract that defines it.** Task 1 makes `hr_ledger_phases` require `RU`; Task 2 adds `RU` to the ledger template in `plugin/instructions/autonomous_pause_and_ledger.md`. `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` says *"Contract before consumer, always."* The index's **Ship order.** paragraph explains only that the contract precedes the driver code, not that the shell reader precedes the contract. The finished branch is correct either way, because a missing `RU` only reads as unfinished between the two commits. Ship Task 2 before Task 1, or state this exception in **Ship order.**

2. **`task_7_plan.md`, `task_9_plan.md` and `task_10_plan.md` — engine names are written as literals beside the constants Task 6 adds.** Task 6 puts `TASK_ENGINE` and `USER_REVIEW_ENGINE` in `records/ledger.py`. Tasks 7 and 9 then spell the new table keys `"user_review"` (`SEEDED_BY_PHASE`, `SEEDED_BY_REMOTE`, `PHASE_TABLES`, `SETUP_TABLES`), and Task 10 branches on the engine with no constant named. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has other modules import an in-record literal from the module that owns it. Say in each task that the new keys and comparisons use the imported constants.

3. **`task_10_plan.md` — which engine runs the end-of-run step, and which closing label it has, is decided in `commands/run_driver.py`.** `.claude/context/devscene-flow-host.md` → `## The internal layers` gives `commands` parsing, loading, rendering and exit statuses, and gives `host` the harness's rules. The command already sequences the end-of-run step, so the call can stay there. Keep the per-engine facts in `host`, for example as a mapping by engine beside `PHASE_TABLES` or `CLOSING_LABEL`, and let the command look them up.

4. **`task_3_plan.md`, the Override L bullet — the fork would spell two commit subjects.** It quotes `chore: Add flow-progress ledger for <branch>` and `chore: Add UI-test plan for <branch>` as strings to find in `git log`. `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says a flow file whose family binds `<commit_call>` spells no commit subject, while `## The commit-message policy` there allows a quoted subject if it is byte-for-byte. The use here is a read, not a commit, so this is not graded as a breach. Quote both exactly as `.claude/context/conventions.md` → `## Commit-message policy` lists them, and say in the bullet that they are only matched, never passed to a commit call.

5. **`task_15_plan.md` and `task_5_plan.md` — the schema validation commands are gate legs.** `npm run validate:config` and `npm run validate:graphscene-schema` are what `scripts/run-gates.sh` runs as legs 3a and 3g, and Task 5's `node schemas/validate.mjs validate …` is the same validator over one file. Whether this counts as *"a gate script"* under `plugin/instructions/unit_loop_core.md` → `## The test-run rule` is not settled; `harness-runs/architecture_reviews/feat_improvement_observations_driver/review_0.md` graded the same bullet below Must Fix. Run gates covers both legs, so the two `npm run` lines can be dropped from Task 15.

6. **`task_11_plan.md` — the package README's list of record readers is not in its work.** `devscene-flow-host/README.md` → `## The layers` names the `records` readers one by one. Task 6 adds `active_review_round`, `review_path`, `LedgerHeader`, `read_ledger_header`, `read_screened_lines` and `modified_tracked_files`, and Task 11's README bullet covers engines, setup rows, the function table and the gate only. Add the new readers to that bullet.

## Nice to Have

1. **`task_6_plan.md` — `modified_tracked_files` sits close to `modified_tracked_paths` (`records/worktree_status.py`).** The second reader is justified: the existing one runs `git status` over given paths, and the new one must use only inert git calls over the whole tree. Have the new docstring name the other reader and say when each is used.

2. **`task_13_plan.md` and `task_15_plan.md` — the doc comment in `cli/src/config/model.ts` changes before the schema description it condenses.** The schema is the authority (`.claude/context/conventions.md` → `## The layers`). Both end up saying the same thing, so only the order is off.
