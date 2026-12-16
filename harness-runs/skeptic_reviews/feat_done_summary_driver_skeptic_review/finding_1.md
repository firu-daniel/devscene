### 1. The observations put-back's stated reason says later drive commits are built from the copy's index; the wrapper builds every commit from a temporary index seeded from the tip

**File:** `devscene-flow-host/src/devscene_flow_host/host/observations_step.py` (module docstring, the `commit_observations` bullet): "before a later commit of the drive is built from the index"
**File:** `docs/flow-graph-walker.md`, the paragraph opening "**Changed 2026-12-16 (`feat_done_summary_driver`).** A refused observations commit": "**Reason:** the ref lock leaves the refused bytes staged, and the clarification-digest and run-summary commits that follow in the same drive are built from that index."

**Problem.** Both texts justify `Observations.put_back` (the re-stage after a ref lock) with the same claim: a later artifact commit in the drive is built from the run copy's index, so refused observations bytes left staged would be carried into the clarification-digest or run-summary commit. That claim is false. The commit wrapper never builds a commit from the copy's index:

- `cli/templates/scripts/commit-on-branch.sh`, **WHAT IT NEVER DOES.**: "It never commits anything it was not given or, in a front-end form, did not derive (THE STAGE SET) — nothing the working copy had staged before is swept in."
- The same file, **STAGING POLICY.**: "the commit is exactly the branch's tip plus those paths as the working tree holds them."
- `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_commit_paths_var`: "the records are applied to a `mktemp -d` index seeded from <tip>, `write-tree` builds the tree". The copy's own index only receives the same records afterwards (`<sync>` `always` also on 3 and 4). That sync on exit 4 is what leaves the refused bytes staged.

The real reason a staged leftover matters is the one the sibling modules already give: `refresh-branch.sh` refuses a dirty tree. `host/observations.py`'s own docstring says "because `refresh-branch.sh` refuses a dirty tracked file", and `host/run_reports.py` and `host/run_complete_step.py` say the same. The branch's `refresh-branch.sh` check is `diff-index --cached --quiet "$old_tip"`, which reports a staged entry that differs from the tip.

So the behaviour is right and the stated reason is wrong. Because the decision record gives that reason, a maintainer who knows the wrapper uses a temporary index would conclude the re-stage is unneeded and could remove it. The staged leftover would then come back and `refresh-branch.sh` would refuse the next resume. Grade: Should Fix. The texts are a docstring and a decision-record sentence, which `finding_grades.md` → `## Never a Must Fix on its own` keeps below Must Fix. The code review's finding 1 corrected a different sentence (the run-summary leftover riding the tick commit), not this one.

Not executed: confirmed only by reading the wrapper header paragraphs and `hr_commit_paths_var`'s contract quoted above, not by a probe. A ref lock against the real wrapper could not be reproduced.

**Fix.** Change no code. Replace the false reason in both texts with the `refresh-branch.sh` reason.

1. In `devscene-flow-host/src/devscene_flow_host/host/observations_step.py`, module docstring, `commit_observations` bullet, replace the sentence

   > The file then goes back to its bytes at `HEAD` through `Observations.put_back`, re-staged after a ref lock, before a later commit of the drive is built from the index.

   with

   > The file then goes back to its bytes at `HEAD` through `Observations.put_back`, re-staged after a ref lock, because `refresh-branch.sh` refuses a dirty tracked file.

   Keep the two-space continuation indent and re-wrap the bullet so no line exceeds 100 characters (`ruff` `line-length = 100`).

2. In `docs/flow-graph-walker.md`, in the paragraph opening "**Changed 2026-12-16 (`feat_done_summary_driver`).** A refused observations commit", replace

   > **Reason:** the ref lock leaves the refused bytes staged, and the clarification-digest and run-summary commits that follow in the same drive are built from that index.

   with

   > **Reason:** the ref lock leaves the refused bytes staged in the run copy's index, and `refresh-branch.sh` refuses a staged change (`diff-index --cached`); the wrapper builds each commit from a temporary index seeded from the tip, so no later commit carries them (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_commit_paths_var`).

No test file changes, so the fix runs no test. Run the package's lint for the re-wrapped docstring: `bash scripts/python-service.sh --package devscene-flow-host lint`.
