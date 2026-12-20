# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`feat_user_review_setup_driver_story_plan.md` / `task_1_plan.md` — the reader of `RU` lands before the contract that defines it.** Task 1 makes `hr_ledger_phases` require `RU`; Task 2 adds `RU` to the ledger template in `plugin/instructions/autonomous_pause_and_ledger.md`. `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` says *"Contract before consumer, always."* **Ship order.** explains only that the contract precedes the driver code. The finished branch is correct either way. Ship Task 2 before Task 1, or state this exception in **Ship order.**

2. **`task_7_plan.md`, `task_9_plan.md` and `task_10_plan.md` — engine names are written as literals beside the constants Task 6 adds.** Task 6 puts `TASK_ENGINE` and `USER_REVIEW_ENGINE` in `records/ledger.py`. Tasks 7 and 9 spell the new table keys `"user_review"`. Task 9's revised `SetupRequest` bullet now also branches on the `user_review` engine inside `host/setup_run.py`, and Task 10 branches on the engine too, neither naming a constant. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has other modules import an in-record literal from the module that owns it. Say in each task that the new keys and comparisons use the imported constants.

3. **`task_10_plan.md` — which engine runs the end-of-run step, and which closing label it has, is decided in `commands/run_driver.py`.** `.claude/context/devscene-flow-host.md` → `## The internal layers` gives `commands` parsing, loading, rendering and exit statuses, and gives `host` the harness's rules. The command already sequences the end-of-run step, so the call can stay there. Keep the per-engine facts in `host`, for example as a mapping by engine beside `PHASE_TABLES` or `CLOSING_LABEL`, and let the command look them up.

4. **`task_3_plan.md`, the Override L bullet — the fork spells two commit subjects.** `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says a flow file whose family binds `<commit_call>` spells no commit subject, while `## The commit-message policy` there allows a quoted subject if it is byte-for-byte. The use here is a `git log` match and not a commit, as in `plugin/instructions/plan_review_rounds.md` → `## Converging mode`, so it is not graded as a breach. Say in the bullet that the two subjects are only matched, never passed to a commit call, and keep them exactly as `.claude/context/conventions.md` → `## Commit-message policy` lists them.

5. **`task_15_plan.md` and `task_5_plan.md` — the schema validation commands are also gate legs.** `npm run validate:config` and `npm run validate:graphscene-schema` are validators the Run gates round covers, and Task 5's `node schemas/validate.mjs validate …` is the same validator over one file. Whether they count as *"a gate script"* under `plugin/instructions/unit_loop_core.md` → `## The test-run rule` is not settled. The two `npm run` lines can be dropped from Task 15.

6. **`task_11_plan.md` — the package README's list of record readers is not in its work.** `devscene-flow-host/README.md` → `## The layers` names the `records` readers. Task 6 adds `active_review_round`, `review_path`, `LedgerHeader`, `read_ledger_header`, `read_screened_lines` and `modified_tracked_files`; Task 11's README bullet covers engines, setup rows, the function table and the gate only. Add the new readers to that bullet.

## Nice to Have

1. **`task_6_plan.md` — `modified_tracked_files` sits close to `modified_tracked_paths` (`records/worktree_status.py`).** The second reader is justified, because the new one must use only inert git calls over the whole tree. Have its docstring name the other reader and say when each is used.

2. **`task_13_plan.md` and `task_15_plan.md` — the doc comment in `cli/src/config/model.ts` changes before the schema description it condenses.** The schema is the authority (`.claude/context/conventions.md` → `## The layers`). Both end up saying the same thing, so only the order is off.
