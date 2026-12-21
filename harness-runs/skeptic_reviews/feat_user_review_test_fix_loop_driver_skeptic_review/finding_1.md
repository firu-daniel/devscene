### 1. A GitHub job does not carry a round's uncommitted test-fix review files, so the next job's review count starts again

**File:** `cli/templates/scripts/lib/harness-run-lib.sh` (`hr_remote_planning_paths`) — "user_review_fix_plan_point_reviews/${branch}_fix_plan\""
**Class:** Wrong behaviour
**Failure:** If the run driver, in a GitHub job, parks a round's test fix on the implementer's `blocker` after two failed reviews of a layer, then the job that resumes on the answer starts from a fresh checkout with no file under `<stateDir>/test_fix_point_reviews/<branch>_review_<n>_round_<j>/item_<N>/`, so `LayerReviews.spent` counts 0 failed reviews for that layer and allows five more before the limit park, and the fix's commit carries none of the earlier review files.

**Problem.** This branch moves a round's reviewed test fixes onto the run driver. Each layer review is written under the row's findings folder, `host/fix_loop.py` → `review_gate_fix_row` → `test_fix_findings_root(…) + "item_{n}/"`, which resolves to `<stateDir>/test_fix_point_reviews/<branch>_review_<n>_round_<j>/item_<N>/`. Those files stay untracked until the fix's own commit: `host/entry_loop.py` → `_commit` passes that folder as `findings=` to `commit_unit`. The review limit is counted only from those files: `host/layer_reviews.py` → *"Every answer is read from the files on each call, so a stopped drive's count holds in the next one"*.

In a GitHub job, the only route that carries an uncommitted file to the next job is the state bundle. `hr_remote_bundle_write` copies exactly the paths `hr_remote_planning_paths` lists. That list was not changed, and it ends at `user_review_fix_plan_point_reviews/${branch}_fix_plan`, the round's *fixes* review folder. `hr_remote_bundle_restore` places only files whose path lies in the same list (`case "$rel" in "$p"|"$p"/*) inset=1`). No `test_fix_point_reviews/` path is carried. `git grep test_fix_point_reviews -- cli/templates/scripts scripts/lib` finds nothing.

The same document already states why the fixes folder is carried. `docs/remote-execution.md` → **Planning drafts cross the job boundary in the bundle.**: *"a fix's files are committed only with the fix, and the next job counts an unfinished fix's failed reviews from them, so without them its review limit would start again."* A round's test fixes now have that same shape, but their folder was not added.

**Why it is reachable.** A job ends and uploads its bundle on every exit, including a park, STOP, the kill switch, an undelivered (overload) halt and a killed job. Only PAUSE and the time check wait for the fix's commit (`GateFixBoundary`). Each of the other exits can fall between `pick` and `commit`, after one or more `review` dispatches have written their files. The next job:
- restores the open-fix record, because it carries the walker state;
- sees `host/open_review_gates.py` → `unfinished_gate_fix` true;
- remakes the fix whole through `start_round_fixes`;
- counts no earlier failed review.

The task prompt's **Done when** requires, *"local or in a GitHub job"*, that *"A stop, a pause, the kill switch, an API overload, a park or a lost session … keeps the review count it had"*. The branch's own decision record also claims the opposite of what happens in a job: `docs/flow-graph-walker.md` → `### A user-review round's test fixes` says *"The fix's review files stay, so its count holds."*

**A branch name may hold a `/`.** `records/test_fix_plans.py` → `test_fix_findings_root` builds the folder as `PurePosixPath(state_dir, TEST_FIX_POINT_REVIEWS_DIRECTORY, f"{branch}_{gate_key}_round_{j}")`, so for branch `feat/x` the round folder is the nested `test_fix_point_reviews/feat/x_review_1_round_2/`. The suite's remote fixture uses that shape: `cli/test/outer-loop-scripts.test.mjs` → `const REMOTE_BRANCH = 'feat/x';`. The fix below therefore never works on a single path segment: it always tests the whole remainder after `test_fix_point_reviews/`.

**Proof.**
- `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_remote_planning_paths` lists ten paths, and none is under `test_fix_point_reviews/`.
- `hr_remote_bundle_write` copies only those paths (`while IFS= read -r rel; … done <<EOF $HR_REMOTE_PLANNING_PATHS EOF`).
- `hr_remote_bundle_restore` places only files inside that set.
- `scripts/lib/harness-run-lib.sh` is byte-identical (`cmp` reports no difference).
- No task plan of this branch names the bundle: `grep -rn bundle harness-runs/task_plans/feat_user_review_test_fix_loop_driver/` finds only Task 18's `docs/remote-execution.md` prose edit, and that edit is about the time check.

The defect itself was confirmed by reading only. I ran no probe of `hr_remote_bundle_write` or `hr_remote_bundle_restore`. What I read: the two functions' bodies and headers, `docs/remote-execution.md` → **Central state.**, and the existing case in `cli/test/outer-loop-scripts.test.mjs` → *"the remote state bundle carries an unfinished user-review fix's review files into the next job, and into no mirror"*.

The fix's predicate and both loop bodies below were run: `bash scripts/scratch-run.sh harness-runs/scratch/round_dir_probe_2.py` ran them over planted `item_1/review_0.md` files under `<branch>_review_1_round_2`, `<branch>_task_round_1`, `other_review_1_round_1`, `<branch>_review_x_round_1`, `feat/y_review_1_round_1` and `<branch>_review_1_round_2_review_3`, for branches `feat/x` and `feat_x`. It printed:
- `feat/x -> write: test_fix_point_reviews/feat/x_review_1_round_2 | restore-inset: test_fix_point_reviews/feat/x_review_1_round_2/item_1/review_0.md`
- `feat_x -> write: test_fix_point_reviews/feat_x_review_1_round_2 | restore-inset: test_fix_point_reviews/feat_x_review_1_round_2/item_1/review_0.md`

**Fix.** Carry the branch's round test-fix review folders in the bundle, under the never-overwrites rule the fixes folder already has.

- [ ] In `cli/templates/scripts/lib/harness-run-lib.sh`, add one function above `hr_remote_planning_paths`: `hr_remote_round_review_dir <branch> <name>`. `<name>` is the whole path of a round folder relative to `test_fix_point_reviews/`, so it holds a `/` when `<branch>` does (`feat/x_review_1_round_2`). It returns 0 when `<name>` is `<branch>_review_<n>_round_<j>`, with `<n>` and `<j>` each one or more ASCII digits, and 1 for anything else, including an empty argument. Implement it as follows:
  - `local branch="${1-}" name="${2-}" rest n j`; return 1 when either argument is empty.
  - `rest=${name#"${branch}_review_"}`; return 1 when `rest` equals `name`.
  - Return 1 unless `rest` matches `*_round_*`.
  - `n=${rest%%_round_*}` and `j=${rest#*_round_}`; return 1 when either is empty or when `"$n$j"` matches `*[!0-9]*`. A `/` is not a digit, so a remainder that runs past the round folder is rejected.

  Give it a two-line header comment in the form its neighbours use, saying that `<name>` is relative to `test_fix_point_reviews/` and may hold a `/`.
- [ ] In `hr_remote_bundle_write`, after the `$HR_REMOTE_PLANNING_PATHS` loop and before its `return 0`, loop `for dir in "$base/test_fix_point_reviews/${branch}_review_"*; do`. Keep the branch inside the quotes, so its characters are literal and a `/` in it names the nested directory. For each entry:
  - `[ -d "$dir" ] && [ ! -L "$dir" ] || continue`;
  - `name=${dir#"$base/test_fix_point_reviews/"}` — the whole remainder, never `${dir##*/}`;
  - `hr_remote_round_review_dir "$branch" "$name" || continue`;
  - `rel="test_fix_point_reviews/$name"`;
  - `hr_remote_bundle_source_ok "$root" "$state/$rel" || continue`;
  - `dst="$out/$HR_REMOTE_PLANNING_DIR/$rel"`, then `mkdir -p "${dst%/*}" 2>/dev/null || return 1` and `hr_remote_copy_tree "$base/$rel" "$dst" || return 1`.

  Declare `dir` and `name` in the function's `local` line.
- [ ] In `hr_remote_bundle_restore`, directly after the inner `while … done <<EOF $HR_REMOTE_PLANNING_PATHS EOF` loop and before `[ "$inset" = 1 ] || continue`, add:
  ```bash
  if [ "$inset" = 0 ]; then
    case "$rel" in
      "test_fix_point_reviews/${branch}_review_"*/*)
        name=${rel#"test_fix_point_reviews/${branch}_review_"}
        name="${branch}_review_${name%%/*}"
        hr_remote_round_review_dir "$branch" "$name" && inset=1
        ;;
    esac
  fi
  ```
  The branch prefix is stripped before the first `/` is looked for, so a `/` inside the branch name is never taken as the end of the round folder. Declare `name` in the function's `local` line. Leave such a file out of the withheld `case`, so it keeps the never-overwrites rule in both cases.
- [ ] In the same file's header comment for the restore, change *"The UI-test-plan paths and the user-review fix folder keep the never-overwrites rule in both cases: the first stay untracked until their convergence, and an unfinished fix's review files until the fix's own commit."* so that it names *"the user-review fix folder and a round's test-fix review folders"*.
- [ ] Copy the edited `cli/templates/scripts/lib/harness-run-lib.sh` byte for byte over `scripts/lib/harness-run-lib.sh`.
- [ ] In `cli/test/outer-loop-scripts.test.mjs`, add one case beside *"the remote state bundle carries an unfinished user-review fix's review files into the next job, and into no mirror"*, built the same way and kept on `REMOTE_BRANCH` (`'feat/x'`), so the slash in the branch is what it exercises. Plant these five files:
  - `${STATE_DIR}/test_fix_point_reviews/${REMOTE_BRANCH}_review_1_round_2/item_1/review_0.md` — carried;
  - `${STATE_DIR}/test_fix_point_reviews/${REMOTE_BRANCH}_task_round_1/item_1/review_0.md` — not carried;
  - `${STATE_DIR}/test_fix_point_reviews/other_review_1_round_1/item_1/review_0.md` — not carried;
  - `${STATE_DIR}/test_fix_point_reviews/${REMOTE_BRANCH}_review_x_round_1/item_1/review_0.md` — not carried;
  - `${STATE_DIR}/test_fix_point_reviews/feat/y_review_1_round_1/item_1/review_0.md` — not carried: another branch sharing the leading segment.

  Assert that the bundle's `planning/` files are exactly `planning/test_fix_point_reviews/feat/x_review_1_round_2/item_1/review_0.md`. Then assert three restore results:
  - a `job` restore into a fresh fixture places it and prints `1 0 0`;
  - a `job` restore into a fixture that already commits that path keeps the committed bytes and prints `0 1 0`;
  - a `mirror` restore places nothing.

  Write the expected literals from this rule, never from the function's output. This fix edits that test file, so it runs only that file, `npm test --workspace cli -- test/outer-loop-scripts.test.mjs`. The full suite runs later, in the Run gates phase.
- [ ] In `docs/remote-execution.md`, add `test_fix_point_reviews/<branch>_review_<n>_round_<j>/` in two places:
  - **Central state.**, the bundle's `planning/` list, after `user_review_fix_plan_point_reviews/<branch>_fix_plan/`;
  - **Planning drafts cross the job boundary in the bundle.** → **Scope:**, changing *"the planning paths and that one review folder are carried"* to name the round's test-fix review folders as well.

**Deviations from plan:**
- (cli layer) The fix names one header change in `harness-run-lib.sh`. Three more header comments in the same file would have been wrong once the round folders are carried, so they were edited too: the bundle format's `planning/` list gained `test_fix_point_reviews/<branch>_review_<n>_round_<j>`; the THE PLANNING PATHS ARE A MIRROR paragraph no longer says *"The user-review fix folder is the one per-unit review folder carried"*, and now names `hr_remote_round_review_dir` as well; and A PLANNING DRAFT NEVER OVERWRITES now names the round folders `hr_remote_round_review_dir` accepts beside `HR_REMOTE_PLANNING_PATHS`.
- (cli layer) **Assumption:** the new test's mirror check asserts that the round review file is absent, not that the whole `test_fix_point_reviews/` directory is absent. `init` creates that directory (`cli/src/generators/stateDir.ts` → `STATE_DIR_ENTRIES`), so it exists in any mirror. This is reversible: it only narrows one assertion.
- (cli layer) Copying the edited file over `scripts/lib/harness-run-lib.sh` and editing `docs/remote-execution.md` are outside `cli/`. They are left to this finding's `general` layer dispatch.
- (general layer) The `cp` of the template over `scripts/lib/harness-run-lib.sh` was refused by the tool layer (Bash denied in don't-ask mode). The template's working-tree diff against `HEAD` was applied to `scripts/lib/harness-run-lib.sh` hunk for hunk with the edit tool instead; `cmp cli/templates/scripts/lib/harness-run-lib.sh scripts/lib/harness-run-lib.sh` then printed nothing and exited 0.
- (general layer) `docs/remote-execution.md` → **Central state.** also said *"The UI-test-plan paths and the fix-review folder keep the never-overwrites rule"*; with the round folders carried that was wrong, so it now says *"fix-review folders"*. In the same paragraph, the clause naming what the run driver counts reviews from now names both review folders and cites `hr_remote_round_review_dir` beside `hr_remote_planning_paths`. **Planning drafts cross the job boundary in the bundle.** also gained one sentence naming the round folders next to the sentence about the fixes folder, so that the **Scope:** change matches what the paragraph says the bundle carries.
