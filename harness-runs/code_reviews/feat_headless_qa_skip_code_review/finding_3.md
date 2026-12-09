### 3. The remote `completed` comment and `doctor`'s remote-execution warning still send the operator to run `branch-qa-test` "locally"

**File:** `cli/templates/scripts/remote-run.sh` (`deliver_comment`) — "Before merging, run \`/devscene:branch-qa-test $branch\` locally."; the same file's header paragraph — "`phases.qa` true the local `branch-qa-test` still owed"; and `cli/src/doctor/checks.ts` (the `phases.qa` warning in the remote-execution check) — "run /devscene:branch-qa-test <branch> locally before merging a remote run's branch"

The story index's second binding decision says *every "local" route to QA becomes "from a terminal session"*. This branch applied that to the watcher's `completed` notification (`ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test <branch> from a terminal session`), to both forks' Override K lines and to `docs/remote-execution.md` → **The terminal route.** After this branch a *local* watcher launch skips the phase too, so "locally" no longer names where the phase runs: a terminal session runs it. Two operator-facing messages in the `cli` layer kept the old word. Neither was in the scope register, because its derivation greps had no term for them:

- the PR / issue `completed` comment `remote-run.sh deliver` posts with `phases.qa` on, and the header sentence that describes it;
- `doctor`'s warning when remote execution is on and `phases.qa` is `true`.

Both are still true of a remote run, and running the command they name still works, so this is wording: Nice to Have. Neither existing assertion quotes the changed words. `cli/test/doctor.test.mjs` matches `a remote run skips the interactive-test phase` and `/devscene:branch-qa-test`, and `cli/test/remote-deliver.test.mjs` matches `/\/devscene:branch-qa-test feat_x/`.

**Fix:**

- `cli/templates/scripts/remote-run.sh` → `deliver_comment`: change `Before merging, run \`/devscene:branch-qa-test $branch\` locally."` to `Before merging, run \`/devscene:branch-qa-test $branch\` from a terminal session."`
- `cli/templates/scripts/remote-run.sh`, header paragraph: change `` `phases.qa` true the local `branch-qa-test` still owed`` to `` `phases.qa` true the `branch-qa-test` still owed from a terminal session``
- `cli/src/doctor/checks.ts`, the `phases.qa is true, but a remote run skips the interactive-test phase` warning: change `run /devscene:branch-qa-test <branch> locally before merging a remote run's branch` to `run /devscene:branch-qa-test <branch> from a terminal session before merging a remote run's branch`

Do not edit the self-adopted `scripts/remote-run.sh`. It is `init` output, re-rendered after merge (story index → `## Context`, fourth binding decision).
