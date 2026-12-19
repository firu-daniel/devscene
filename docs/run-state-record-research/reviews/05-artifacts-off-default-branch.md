# Review — 05-artifacts-off-default-branch.md
verdict: FAIL
Checks run 2026-12-04: 46 repository citations checked against `d9a6d914`; 5 measurements re-run (`git ls-remote` PR refs and heads, `gh pr view 524`, `gh api` merge settings, `git ls-files harness-runs` counts); 9 fetches (GitHub: checking out PRs, deleting/restoring head branches, rulesets, `linguist-generated`, removing sensitive data, `GITHUB_TOKEN` x2; `changesets/action`; GitLab issue 577259); 1 web search (GitLab MR ref cleanup); 14 repository searches (readers of merged artifacts, `refresh-branch.sh` callers, `create-worktree.sh` remote-branch path, `branch-status` analytics source, cleanup trigger, fork 02/03/04 cross-references); 11 hard cases walked (fresh launch, kill between commit and push, round-2 re-seed, remote continuation, graph-change park, two machines, user-review round after "ready for review", follow-up run on a merged branch name, remote `deliver`, `cleanup-merged-worktrees.sh`, merge-commit adopter).

## Must Fix

**MF1. (e1) does need a merge-method rule: under merge commits, a branch that keeps running after its merge loses or conflicts on its own artifacts.** The fork says `prune` "needs no merge-method rule" (line 163) and that a branch "conflicts only where the branch modified another branch's artifact" (line 134). It does not walk a branch that continues after it is merged. That path is supported. After a merge, a stopped run is resumed "only on the issue" (`docs/github-run-control.md:387`), and the run continues on the same branch. A local round also continues on a branch whose remote was not deleted, and this repository has `delete_branch_on_merge: false` (measured with `gh api`). Walk it under merge commits:
- After the first merge, the merge base of the default branch and the run branch is the branch's merged tip, which carries all its artifacts. The prune deletes them on the default branch.
- `refresh-branch.sh` merges the default branch **into** the run branch (`scripts/refresh-branch.sh:1-4`; it is called from `plan_orchestration_instructions_core.md`, `commit-on-branch.sh` and `remote-run.sh`). Files the run has not touched since the merge (task prompt, story index, earlier reviews) are deleted from the **live** run branch with no conflict. The round-entry rule needs the story index and the task prompt or ledger at the tip (`docs/github-run-control.md:251`, `:261`), so the run then breaks.
- Files the run did touch since the merge (the ledger re-seeded by `### 1.4`, `branch_statistics/<branch>/statistics.md`) become modify/delete conflicts, in the refresh and again when the second PR merges.
- Under squash the same walk is clean: the merge base is the original fork point, which lacks the artifacts, so the second PR re-adds them and the next prune removes them again.
- Fork 03's §1.1 stale-record test (`origin/<default>..HEAD`) also misreads this case under merge commits: the branch's own ledger was added in a commit now reachable from the default branch, so it reads as "inherited".

Change:
- Narrow the removal set to the artifacts of **finished** branches. One way: a branch's files are pruned only when `origin` no longer has `refs/heads/<branch>` and the branch has no open PR. That is the same "upstream gone" signal `cleanup-merged-worktrees.sh:5-10` acts on. It needs a branch-from-path rule per directory, taken from each README's naming and not from §1.4's prefix glob.
- Otherwise, require squash for `prune` and say so in the schema description and in `doctor`.
- In either case, delete "needs no merge-method rule" and rewrite line 134 and the §3.7 row.

**MF2. Broken counts and citations.**
- "43 rows (`:88-139`)" (line 28) is wrong. `grep -c "Object.freeze({ dir" cli/src/generators/stateDir.ts` gives **41**, and lines 88-139 also take in the `export const` line and the closing `] as const);`.
- `02-record-shape.md:145` (lines 46 and 155) is the heading "C. The maintainer's lead". The `run_state/<branch>.json` path is at `02-record-shape.md:165` (also `:216`, `:253`).
- `scripts/cleanup-merged-worktrees.sh:35` (line 97) should be `:37` for the header line ("3. force-deletes the local branch (`git branch -D`)"), or `:707` for the call.

Fix all three.

## Should Fix

**SF1. The prune PR's cost misses `GITHUB_TOKEN`'s trigger rule.** The GitHub docs say "events triggered by the `GITHUB_TOKEN` will not create a new workflow run". Its only exceptions are the dispatch events, and `pull_request` `opened`/`synchronize`/`reopened`, which still wait for approval (https://docs.github.com/en/actions/concepts/security/github_token). A staging branch force-updated, or a PR opened, by the workflow's token therefore does not start the adopter's CI. Under a default-branch rule that requires status checks, the prune PR cannot merge until a human approves the runs, an admin bypasses, or a GitHub App or PAT token is configured. Changesets' action has the same trade-off, since its PR is opened the same way. Change: add this to §3.6's costs, the §3.7 "Adopter setup" cell and Open questions. Say which token the proposed workflow uses.

**SF2. "No GitHub documentation states that `refs/pull/<n>/head` survives" (line 20) misses partial primary evidence.** GitHub's sensitive-data guide says pushes to `refs/pull/` fail "since GitHub marks those as read-only". It also says removing the data "will require removing the internal references used for displaying the diff view in pull requests", which is done through GitHub Support (https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). That page documents that the user cannot delete these refs. It still makes no retention promise. Change: cite it in §3.2 and in Searches, and keep retention labelled Unverified.

**SF3. (e2) can be settled from the docs, not left Unverified.** The rulesets page says push rulesets "block pushes to a private or internal repository and that repository's entire fork network". It describes branch targeting only for branch and tag rulesets (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets). So the rule does not exist for public repositories, and it cannot target one branch. Change: replace the Unverified sentence at line 138 with this Documented one.

**SF4. Fork 03 is misdescribed, and the interaction misses a case.** Line 157 refers to "Fork 03's lineage marker". Fork 03 §1.1 is titled "A stale-record test derived from history, not a stored marker", and it "needs no stored marker" (`03-storage-and-concurrency.md:37`, `:180`). Change:
- Call it the stale-record test.
- Add to §4 and *Dependencies* the merge-commit misread from MF1.
- State whether `prune` removes the case the test exists for (a reused name after a prune finds nothing on the default branch) and whether it leaves any other.

**SF5. Statement kinds.** The brief fixes three kinds (`_brief.md` → Rules). The fork adds a fourth, **Measured** (line 15). Change: fold Measured into Documented, cited by command and output, or say once that Measured is Documented with a command as its source. Also, line 15's rule that "an unlabelled sentence with a citation is Documented" lets inferences pass unlabelled. One example is line 39, where the "Why" cell is labelled Inference but the row itself is not.

**SF6. Coverage of readers is asserted, not shown.**
- The fork does not show that the merged-artifact readers are unaffected. `branch-status` reads run analytics from the run copy or `origin/<branch>` (`plugin/commands/branch-status.md:42`), so the prune does not affect it. The GitHub progress comment and `deliver` read the run branch. State both.
- The proposal does not name its tests. A new script, a workflow template, a `doctor` row and a schema key each need suites under `cli/test/` and the schema's negative fixtures (`schemas/negative/`).
- The prune PR's head is a branch in the same repository, so closing or merging it fires `devscene-control.yml`'s `pull_request` trigger (`cli/templates/github/workflows/devscene-control.yml:39-40`, the job `if` at `:266-268`). Say what `remote-run.sh control` does with `devscene/prune`, or exclude that branch in the job's `if`.

## Nice to Have

**NtH1.** GitLab: the cited issue is a user report. GitLab's own issues conflict on the 14-day cleanup (issue 429894, "Documentation incorrectly claims merge request refs are deleted"), and refs are reportedly moved to keep-around refs, so the commits may survive anyway. Keep the claim Unverified and add the conflict.

**NtH2.** Under squash, a branch that continues after its merge re-adds its whole artifact set in its next PR diff (MF1 walk). Say this in §3.6 so a reviewer is not surprised.

**NtH3.** The prune workflow should have a no-op rule like `publish-main.sh:25-26` ("nothing is published"). It should also stop the prune PR's own merge, which is a push to the default branch, from staging an empty prune.

**NtH4.** The brief lists `cleanup-merged-worktrees.sh` under "what it breaks". §3.7 should state in one cell per option that it is unaffected. It acts only on local branches with a `[gone]` upstream (`:5-10`), and neither the strip nor the prune changes that.

**NtH5.** The settled-framing check passes. No database is proposed. Prose stays Markdown. The proposal is independent of #525 and #526 (line 158). GraphScene is untouched (line 171).

Verified as stated:
- `STATE_DIR_ENTRIES` as the single declaration (`stateDir.ts:4-8`). `STATE_DIR_LEDGERS` at `:145`. The ledgers are `create-if-absent` with `forceOverride: 'never'` (`:17-21`, `:292-303`).
- The root README's "**The tree is committed**" and the five machine-local directories (`README-root.md:3`, `:5`).
- 5 752 of 7 191 tracked files. 35 cross-branch files: the root README, 32 directory READMEs and 2 ledgers (re-measured).
- The `lessons` artifact kind stages `$s/lessons.md` (`unit-commit-lib.sh:641-643`). The fix-plan writer appends to it (`user-review-fix-plan-writer.md:113`). Planners and reviewers read it (`task-plan-writer.md:63`, `branch-reviewer.md:70`).
- `branch-reviewer.md:85-86` pathspecs quoted exactly.
- The improvement triage fold is human-only on the default branch (`improvement_observations_instructions.md:18`, `:122`; `AUTONOMOUS_FLOW.md:229`).
- The README quotes are accurate: improvement-observation "only reader" (`improvement_observations/README.md:5`) and "merged into the default branch" (`:21`); clarification digests' "the copy that survives" (`clarification_digests/README.md:5`); no cross-branch roll-up (`branch_statistics/README.md:9`); the next-free index across "an earlier branch" (`docs_phase_instructions.md:41`).
- `publish-main.sh`: branch model (`:8-11`), publication shape (`:21-26`), ruleset and rebase pin (`:28-43`), guard (`:50-57`), `removed_paths` (`:73-81`), the temporary-index build and `.gitignore` cut (`:160-185`), `Published-from` (`:211-222`), force-push to `publish` (`:236-237`), the Actions-PR setting off (`:257-261`). The workflow runs on push to `dev` with `contents: write` and `pull-requests: write` (`publish-main.yml:8-10`, `:16-18`).
- Schema `version` rule on optional keys without a default (`:22`). `defaultBranch` description (`:29-34`). Unknown top-level keys rejected (`:6`).
- `docs/github-run-control.md:251`, `:261`, `:387` as quoted.
- `deliver` has `contents: read` (`devscene-run.yml:1111`). The control job has `contents: write` (`devscene-control.yml:271`). The `pull_request` `closed` trigger stops the run (`:39-40`).
- `.gitattributes:3-6` has no opinion on linguist hints. `flow_progress/README.md:7` "reads the existing ledger rather than resetting it". `remote-execution.md:268` lineage bound.
- Measured: 354 `refs/pull/*/head` refs and 10 heads. `refs/pull/1/head` exists. `refs/pull/524/head` = `5a64ff29` = `headRefOid`, and `feat_setup_screen` is gone. The last five `dev` commits each have one parent.
- Web: "Commits in a pull request are available … before the pull request is merged" and "The remote `refs/pull/` namespace is read-only". The deleted head branch of a closed PR can be restored, with no retention stated. The ruleset merge-type rule is quoted exactly. `linguist-generated` is "hidden by default in diffs" and kept out of language statistics. `changesets/action`: "read and delete changesets", a "Version Packages" PR, `contents: write` and `pull-requests: write`. GitLab issue 577259's "after two weeks for merged merge requests" is quoted exactly and is correctly called secondary.
- The hard cases while a run is alive are unaffected by every option except (a), and the fork scopes that correctly: fresh launch, kill between commit and push, round-2 re-seed keeping `screened:`, remote continuation, graph-change park, two machines on one branch. Rounds after "ready for review" and `deliver`'s read-only token are handled correctly in §3.1.
- Length is about 3 970 words. The fixed opening and the four closing sections are present.
