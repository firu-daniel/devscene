# Skeptic Review: feat_commit_push_tick

## Context

**Branch:** `feat_commit_push_tick`
**Date:** 2026-12-02
**Reviewed:** the whole branch diff against `origin/dev`, 66 files, read adversarially. 35 run-artifact files were excluded from the reviewed diff. The review covered:

- the commit wrapper's `--flip` / exit 4 / `pushed:` split;
- `hr_send_surface_var` and `--hold-workflows`;
- `restore-run-copy.sh`;
- the reshaped planning graph and GraphScene check 13;
- the flow host's `commit_points`, `push_points`, `drive_start`, `planning_functions`, `planning_entry`, `planning_run`, `call_failures` and `run_exits`;
- the plugin prose for Tasks 5–7.

The task prompt and the story index were read as claims to verify. The research they cite was also read: `docs/run-phases-graph-research/03-commit-push-tick.md` §5 and `README.md` §4.

**De-duplicated against:** the committed code review `harness-runs/code_reviews/feat_commit_push_tick_code_review.md` and its six findings. No parity review exists, because `phases.parity` is `false`. No branch architecture review exists for this branch. The planning rounds' one incidental finding is the `CALL_FAILURE_PROBLEM` label, which code-review Finding 3 already raised and the branch already fixed.

**Checks run first-hand:**

- **Check 1.** Every new callable has its caller: `prepare_drive`, `answered_function_park`, `push_script_path`, `restore_script_path`, `CommitRefLockError`, `landed_wrong_reason` and `hr_send_surface_var`. `--hold-workflows` reaches `push-branch.sh` from `push_points`. `--require-work` has no flow consumer, which the story index records.
- **Check 2.** Its parity leg is off, and no runtime address is assembled.
- **Check 3.** Every header the code cites resolves: `commit-on-branch.sh` → THE TICK, THE RETURN and THE PUSH; `restore-run-copy.sh` → WHY `<stateDir>/` IS LEFT ALONE. No deferred-work marker was added.
- **Check 5.** The push classifier was checked line for line against `push-branch.sh`'s output and against `fe_push`. The drive start's restore was checked against the run-copy library's stdout. The park, resume and entry decisions were traced for `push_held`, `landed_wrong`, `branch_gone` and a discarded walk.

**Headline.** One net-new defect is filed. The push node's classifier grades a push that succeeded on a retry as `failed`, which `fe_push`, the code it claims to mirror, does not do (Finding 1).

One divergence from a **Decided** item needs a ruling rather than a fix, so it is returned as a question and not filed. The task prompt's `## Decided (2026-12-01)` says "an uncommitted tree is restored to the last commit". `restore-run-copy.sh` leaves tracked paths under `<stateDir>/` unrestored as well as untracked ones. The story index justifies this "as the task prompt leaves to planning", but the prompt leaves planning only *where* the restore runs. The research restores every tracked path (`03-commit-push-tick.md` §5 step 2; `README.md` §4, "Tracked paths are restored to `HEAD`").

**Already filed, not re-filed.** Code-review Finding 5 is ticked `[x]` in its index. But its fix commit `b05549b6` changed only that index, and `scripts/restore-run-copy.sh` is still committed `100644` at `HEAD`. It stays the code review's finding: this is not new severity. It is noted here so the tick is not taken as the fix.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Grade only the terminal `push failed for` lines as `failed`, so a push that succeeds on a retry is `pushed` _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A push that succeeds on a retry is classified `failed`, so a published commit is recorded as a silent failure
→ [finding_1.md](feat_commit_push_tick_skeptic_review/finding_1.md)

---

## Should Fix

None.

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

- **Survived the two-leg test: a non-send-set `refusing to push` line and `— nothing to push` grade `failed`, not `Failed("agent")`.** The task prompt's lead routed every `refusing to push` line to `Failed("agent")`. The story index narrowed `refused` to the commits-to-send refusal, so that a run with no reachable remote keeps its commits local, as `docs/cli.md` describes.
  - **Leg 1:** the lead is not decided text, and the decided "A refused push still fails the run" still holds, because only the send-set refusal writes the record the watcher fails a run on.
  - **Leg 2:** `commit-on-branch.sh` → `fe_push` classifies the same way.

  Flagged so the user can confirm.
- **Verified-OK: the hold and the guard stay apart.** `push-branch.sh` holds only after the credential scan has passed and the path listing has succeeded, and it writes no refusal record on a hold. The push node always passes `--hold-workflows`, and no session call does.
