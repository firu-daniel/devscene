### Task 15 — Prove a round's fixes through whole drives

**Goal:** Drive `devscene-run-driver --engine user_review` over the real graphs and plugin, with fake agents and real git commits, and check what a round's fixes leave on the branch.

**Depends on:** Task 14, after which a drive runs the row `user_review_fixes`, narrating `[fixes-drive] `, and hands off at the ledger's next open entry.

`tests/fix_plan_drive_run.py` → `FixPlanRun` already plants a run copy, a main checkout and a commit wrapper built on the real `unit-commit-lib.sh`, and can kill a drive at an agent or at a commit. Its wrapper handles `--artifact` calls only. The fixes commit through `--unit review_item`.

**Where this task stops.** Uninterrupted drives and parks only. Stops, kills and fresh clones are Task 16's, over the fixture this task writes.

### Targets

- `devscene-flow-host/tests/fix_item_drive_run.py` (new)
- `devscene-flow-host/tests/test_user_review_fixes_drive.py` (new)

**Work:**

- [ ] `fix_item_drive_run.py`: `FixItemRun`, built on `FixPlanRun`, plants a committed fix plan with `R1` and `R2` ticked. Its wrapper also takes `--unit review_item` with `--plan`, `--id`, `--findings`, `--prefix` and `--require-work`, and uses the real library for the tick, the severity, the subject and the stage set, with the real wrapper's exits 3 and 5. The implementer and layer reviewer are scripted per drive, and a drive can be killed at either or at a fix's commit.
- [ ] The order and the commits: three fixes, one per severity and one over two layers, land in plan order. Each is one commit holding its source change, its tick and its review files. The subjects open `fix: User review finding`, `refactor: User review finding` and `chore: User review finding`. Then `R3` has its own `chore: Flow progress R3 for feat_x` commit, and the drive hands off at the next open entry.
- [ ] The reviews: each layer is reviewed before the commit; a failed review sends that layer's implementer `Fix … per <that file> …`; a passing review with a Should Fix does not hold the fix.
- [ ] The other closes: an implementer returning `prohibited` or `park_point_landed` closes its fix with no review; an empty plan ticks `R3` with no agent started; round 2 implements its own plan and leaves round 1's plan and review files byte for byte.
- [ ] The parks: five failed reviews of one layer ask one question naming the fix, the layer and the latest file; a blocker of either agent parks with its reason; an answer reaches its own fix's prompt and no other, and the limit starts again after it; a pair of another phase stays at the top level and is not printed as consumed.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_fixes_drive.py` passes.
- Every expected subject, prompt and question is a literal written from this plan and the loop's document.
