### Task 1 — Add `--flip`, `ledger_flipped:`, `--require-work`, a ref-lock exit and split `pushed:` in the commit wrapper

**Goal:** Let one `commit-on-branch.sh` front-end call commit a phase's closing work **and** its flow-progress ledger tick together, so "work committed, ledger not ticked" cannot happen. Report the outcome precisely enough for a function node to route on it: the ledger line flipped, a ref-lock that is safe to retry, a unit with no work, and a push result split by cause.

**Where this task stops.** This task edits the **template** copies under `cli/templates/scripts/` only. The self-adopted `scripts/commit-on-branch.sh` and `scripts/lib/unit-commit-lib.sh` are **Task 14's** byte-for-byte copies. The push script and its library helper are **Task 2's**: this task reads push-branch.sh's existing output lines and does not change them. The flow host's reader of the return block is **Task 9's**, and the plugin prose describing the new form is **Tasks 5–7's**.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh`: two new helpers, the ledger entry lookup and tick and the readiness "another `[ ]` left" check.
- `cli/templates/scripts/commit-on-branch.sh`: the flags, their refusals, the ledger tick and restore, the exits, the return-block line and the `pushed:` split, with the header's THE UNIT AND ARTIFACT FORMS, THE TICK, THE RETURN and THE PUSH paragraphs, the Usage block, `FE_USAGE` and the REPRO block updated to match.
- `cli/test/commit-on-branch-flip.test.mjs` (new): the `--flip` contract against a throwaway fixture.
- `cli/test/commit-on-branch-exits.test.mjs` (new): `--require-work`, exit 4 and the `pushed:` values.
- `cli/test/commit-on-branch-unit.test.mjs` (edited): its exact front-end return-block literal and its `PUSH_FAILURE_LINES` table, both of which assert the contract this task changes.

**Work:**

- [ ] `unit-commit-lib.sh`: add the ledger helpers beside `ucl_entry_find` / `ucl_tick`, in the library's `UCL_*` return-variable style.
  - `ucl_ledger_entry <ledger> <id>` decides by the **first** line opening `- [ ] <id>.`, `- [x] <id>.` or `- [-] <id>.`, as `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` → `flip_ledger_entry` does. It sets the line, its number and its state (`open` / `done` / `skipped`) and returns 1 when no line names `<id>`.
  - The tick turns that one line's `[ ]` into `[x]`, every other byte unchanged, through a temporary file beside the ledger and `mv`.
  - Add `ucl_open_besides <index> <word> <K>`: 0 when the readiness section holds a `[ ]` entry other than `**<word> <K>**`.
  - `<id>` is checked with the existing `ucl_id_ok`.
- [ ] `commit-on-branch.sh`, `--flip <id>`:
  - Accepted by `--unit task|review_item|review_plan_file|ui_test_pass` and by `--artifact <kind>` for every kind but `ledger` and `ledger-flip`, which refuse it as a usage error. It may not be given twice.
  - The ledger is `<state_dir>/flow_progress/<branch>_progress.md` under the target, `state_dir` and `branch` being the values the script already read from the main checkout. A ledger that is absent, not a regular file or reached through a symbolic link (`fe_no_link`) is a `refusing to commit:` exit 1.
  - So are `[-]` (`--flip <id>: <id> is [-] in <ledger> — a skipped entry is never flipped`), a missing entry, and on `task` / `review_item` an index for which `ucl_open_besides` holds (`--flip <id>: the readiness index keeps another [ ] entry`).
  - Every one of those checks runs **before** the unit tick, so a refusal edits nothing.
  - An `open` entry is ticked **after** the unit tick, its pre-tick copy kept the way `plan.orig` is, and `fe_untick` restores both files on any later refusal.
  - The ledger joins the path list as an index-only path: it never counts toward `UCL_WORK_COUNT`. It joins `index_only_set` when no work file was staged.
  - A `done` entry is not edited. When nothing else changed, the call is exit 3, `error: nothing to commit`, as an already-`[x]` unit is today.
- [ ] `commit-on-branch.sh`, the return block and the exits:
  - Print `ledger_flipped:` after `plan_flipped:`, as the ticked ledger line, `already-[x]: <line> — not flipped by this call`, or `none` when `--flip` was not given. No `flow progress` body line is added.
  - Add `--require-work`, taken by `--unit task` and `review_item` only. It refuses with **exit 5** and `error: --require-work: no work file in the stage set — <index-only set> was the whole diff` when `UCL_WORK_COUNT` is 0, before either tick.
  - In a front-end form only, the existing status-4 case ("moved under this wrapper, or its ref could not be locked — no commit made") exits **4** instead of 1, with the same `error:` line. The plain form's exit map is unchanged.
- [ ] `commit-on-branch.sh` → `fe_push`: `pushed:` becomes one of five values.
  - `no` without `--push`.
  - `refused` when push-branch.sh printed `push-branch.sh: refusing to push: ` followed by a reason naming `commits to send`. Those are the credential and workflow send-set refusals, the only ones that write a push-refusal record.
  - `gone` on `no longer has`.
  - `failed` on every other existing failure line (`refusing to push` for any other cause, `— nothing to push`, `push failed for …`) or a non-zero child exit.
  - `yes` otherwise.
  - Update THE PUSH header paragraph to state the split and that `refused` is the record-writing refusal.
- [ ] Tests: the two new suites, each opening with the rule it enforces, against the throwaway fixture `cli/test/helpers/fixture.mjs` builds. Each asserts the bytes on disk as well as the printed lines.
  - `commit-on-branch-flip.test.mjs` covers:
    - an artifact commit with `--flip P1` lands the artifact and the ledger tick in one commit, whose `git show --name-only` lists both;
    - `ledger_flipped:` carries the ticked line;
    - a re-run is exit 3;
    - `[-]`, a missing entry, a symlinked ledger, `--flip` on `ledger-flip`, and `--unit task` with another `[ ]` left are each exit 1 with the index and ledger byte-identical;
    - a commit refused after the tick (a protected branch reached after the flip cannot happen, so use a planted filter-driver path) restores the ledger.
  - `commit-on-branch-exits.test.mjs` covers:
    - `--require-work` exit 5 on an index-only diff, with nothing ticked;
    - `pushed: refused` from a planted push-branch.sh line naming `commits to send`;
    - `pushed: failed` from `refusing to push: <main>/.git/config names no URL …`;
    - `pushed: gone`.
  - Drive exit 4 if a ref lock can be held in the fixture. Otherwise state in the header why it is guarded by the source rather than by behaviour, per `.claude/context/conventions.md` → `## The testing bar`.
  - `commit-on-branch-unit.test.mjs`, brought to the new contract in this same task. It asserts the front-end return block and the `fe_push` classification that this task changes, and no other task owns it.
    - In the case `'task with a work file: ticked, staged, worded and returned'`, insert `'ledger_flipped: none'` into the exact-stdout `assert.equal(result.stdout, [...].join('\n'))` literal, between the `plan_flipped:` line and `'pushed: no'`. Leave it a literal: never build it from the wrapper's output.
    - Remove the `'push-branch.sh: $remote no longer has $branch'` pair from `PUSH_FAILURE_LINES`, which now lists only the lines `fe_push` reports as `pushed: failed`. Keep the table's doc comment stating that the table pairs each line with the pattern that reports `pushed: failed`. Add a sentence saying that `no longer has` is reported as `pushed: gone` and is asserted in `commit-on-branch-exits.test.mjs`.
    - Change no other case, apart from any other assertion that the new line or the `gone` split falsifies. Find those by running the suite.

**Verification:**

- `npm test --workspace cli -- test/commit-on-branch-flip.test.mjs` and `npm test --workspace cli -- test/commit-on-branch-exits.test.mjs` pass.
- `npm test --workspace cli -- test/commit-on-branch-unit.test.mjs` passes. This task edits that file, and the run shows it is aligned with the new `ledger_flipped:` line and the `gone` split.
- Grep the template for `flow progress` and find no body line written: the decided "no `flow progress` line" holds.
- Every refusal case leaves `refs/heads/<branch>`, the readiness index and the ledger byte-identical. That is the story index's first `Top risks:` entry, so check the bytes, not only the exit.

- **Deviations from plan:** The plan left these open, and they were decided as follows:
  - The tick is its own helper, `ucl_ledger_tick`, beside `ucl_ledger_entry`.
  - An already-`[x]` unit with an open `--flip` line is not treated as "nothing to commit". `task` / `review_item` skip the exit-3 short-cut, and `ui_test_pass` skips its `noop:`, so the ledger tick still lands.
  - A `--flip` id that fails `ucl_id_ok` is refused as a usage error (`--flip '<id>' is not an entry id`) before any check, not left to the library.
  - When push-branch.sh prints more than one class of line, `pushed:` takes the first that applies, in the order `failed`, `refused`, `gone`, `yes`.
  - A ledger that is already modified in the working tree is reclassified from work to index-only after `ucl_stage_set`, and `ucl_stage_set`'s signature is unchanged.
  - Exit 4 is driven for real by a held `refs/heads/feat_w.lock`. No source guard was needed.
