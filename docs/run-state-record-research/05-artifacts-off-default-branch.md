# Run state record research — Keeping run artifacts off an adopter's default branch

**Who reads this:** the maintainer deciding whether an adopter may stop `<stateDir>/` piling up on the default branch, and the synthesis that reconciles this fork with forks 02 and 03. **It owns:**
- which `<stateDir>/` files are cross-branch and which belong to one branch;
- whether this repository's `dev` → `main` publication generalises;
- the options for a branch's artifacts **after** its run, with what each costs and breaks;
- the config setting that would express the choice.

**It does not own:**
- what is committed while a run is alive (settled: everything, on the run branch);
- the run state record's shape (fork 02);
- concurrency, the stale-record test and the read model (fork 03);
- prior art in general (fork 04).

## How this was researched

Date: 2026-12-04, branch `chore_run_state_record_research` at `d9a6d914`. Web sources were retrieved the same day.

Route:
- `scripts/publish-main.sh` and `.github/workflows/publish-main.yml`;
- `cli/src/generators/stateDir.ts` and every `cli/templates/state-dir/*/README.md`;
- `cli/templates/github/workflows/devscene-control.yml` and `devscene-run.yml`;
- `scripts/remote-run.sh` (`deliver`), `scripts/refresh-branch.sh`, `scripts/cleanup-merged-worktrees.sh`;
- `scripts/lib/unit-commit-lib.sh` (artifact kinds);
- `plugin/agents/branch-reviewer.md`, `plugin/commands/branch-status.md`, `plugin/instructions/improvement_observations_instructions.md`;
- `schemas/devscene.config.schema.json`, `docs/github-run-control.md`, `docs/remote-execution.md`;
- forks 01–04, re-read after their revision.

`diff -q` printed nothing for `cleanup-merged-worktrees.sh` and `remote-run.sh` between `scripts/` and `cli/templates/scripts/`. Both directories hold byte-identical copies, so citations name `scripts/`.

Read-only commands:
- `git ls-remote origin 'refs/pull/*/head'` and `git ls-remote --heads origin`;
- `gh pr list --state all`, `gh pr view`;
- `gh api repos/<this repo>`, for its merge settings;
- `git ls-files harness-runs`.

Web sources:
- GitHub docs on checking out pull requests, deleting and restoring head branches, rulesets, `linguist-generated`, removing sensitive data, and `GITHUB_TOKEN`;
- the `changesets/action` README;
- two GitLab issues on merge-request refs.

Statements are **Documented**, **Inference** or **Unverified**, as the brief sets out. A measurement is Documented: its source is the command named beside it and that command's output. Every Inference is labelled, including in tables.

Framing applied (`_brief.md:21`): no backward compatibility for ledgers or artifacts already on a branch. A mode switched on later applies to whatever the default branch then holds. Nothing converts old layouts.

Searches that found nothing:
- **No GitHub page promises how long `refs/pull/<n>/head` is kept.** Two pages show that a user cannot delete or push it (§3.2). Its retention here is measured, not promised.
- **No plugin, script or CLI code reads a merged branch's per-branch artifact on the default branch** (§1.3).
- **No harness code constrains the merge method an adopter uses.**

## 1. What is cross-branch and what is per-branch

### 1.1 The tree's own declaration

`STATE_DIR_ENTRIES` is "the single declaration of which directories the tree has" (`cli/src/generators/stateDir.ts:4-8`). It has 41 rows, at `:90-138` (`grep -c "Object.freeze({ dir"` gives 41).

The root-level files are the two ledgers, `lessons.md` and `improvement_suggestions.md` (`:145`). Both are `create-if-absent` and outside `--force`, because "an overwrite here destroys a record nothing else holds" (`:17-21`, `:292-303`).

The root README says "**The tree is committed**" (`cli/templates/state-dir/README-root.md:3`). Its five machine-local directories are ignored by their contents, with a README negation (`:5`).

On this repository (`git ls-files harness-runs`), `harness-runs/` holds 5 752 of 7 191 tracked files:
- 35 are cross-branch: the root README, 32 directory READMEs and the two ledgers;
- the other 5 717 are per-branch artifacts of merged branches.

Fork 03 §1 measured the tree at 141 MB on disk.

### 1.2 Cross-branch files (must stay on the default branch)

| File | Writer | Reader | Why it is cross-branch |
|---|---|---|---|
| `<stateDir>/README.md` and every `<dir>/README.md` | `init` (`stateDir.ts:289-322`) | humans; the watcher exempts `autonomous_inbox/README.md` by name (`autonomous_inbox/README.md:9`) | they hold the directory contracts and the ignore negations (`README-root.md:11`) |
| `lessons.md` | `user-review-fix-plan-writer`, on the **run branch** (`plugin/agents/user-review-fix-plan-writer.md:113`); committed as artifact kind `lessons` (`scripts/lib/unit-commit-lib.sh:641-643`) | planners and reviewers (`plugin/agents/task-plan-writer.md:63`, `branch-reviewer.md:70`, others) | it accumulates across branches, and a branch's edit must reach the default branch |
| `improvement_suggestions.md` | a human, on the default branch (`plugin/instructions/improvement_observations_instructions.md:122`) | humans only (`plugin/docs/AUTONOMOUS_FLOW.md:229`) | it is the triage ledger |
| `docs_catalog/needs_review.md`, `docs_catalog/parity_gaps.md` | the docs phase, by appending (`cli/templates/state-dir/docs_catalog/README.md:3`) | humans | **Inference** from "appended": registers that accumulate across branches. The README does not say "cross-branch". |
| `docs_catalog/reviews/<slug>/review_<i>.md` | `docs-reviewer` | the next docs round on the same slug, to find the next free index (`plugin/instructions/docs_phase_instructions.md:41`) | keyed by document slug, not branch: "a slug may already hold reviews from … an earlier branch" (same line) |

**Inference.** `lessons.md` shapes every option. It is cross-branch but *written on the run branch*, so any removal must leave the branch's edit to it in place. Resetting `<stateDir>/` to the merge base would undo that edit. Deleting named per-branch files does not.

### 1.3 Per-branch files, and who reads them after the merge

Every other committed directory names its files by branch, with a fixed suffix or a subdirectory: `<branch>_…`, `<branch>/…` or `<branch>.md` (each README's first paragraph). Examples are `flow_progress/<branch>_progress.md`, `branch_statistics/<branch>/statistics.md` and `run_analytics/<branch>/run-analytics.json`. Fork 02's `run_state/<branch>.json` is one more of the same kind; it now holds only the screened pairs (`02-record-shape.md:165`, `:253`).

Readers after the merge:
- **The improvement-observation fold.** A human "folds each intake into the triage ledger … on the default branch; that fold is this directory's only reader" (`cli/templates/state-dir/improvement_observations/README.md:5`). The file "is committed and merged into the default branch" (`:21`).
- **The clarification-digest fold.** The digest is "the copy that survives". Its readers include "the human folding a ruling that outlives the branch into the rules the flow reads" (`clarification_digests/README.md:5`).
- **Statistics and analytics.** The operator reads them (`run_analytics/README.md:7`). The tree "deliberately holds no cross-branch roll-up" (`branch_statistics/README.md:9`).
- **`branch-status`.** It reads `run-analytics.json` from the run copy, or from the branch on GitHub for a remote record (`plugin/commands/branch-status.md:42`). It never reads the default branch, so removing files from the default branch does not affect it.
- **The GitHub progress comment and `deliver`.** Both read the run branch (`scripts/remote-run.sh:400-403`, `:426-430`), so they are not affected either.
- **A future read model.** Fork 03 §7 rebuilds Studio and analytics from committed records with `git ls-tree <ref> -- <dir>/` (§7, guarantee 1).

No agent or script reads these files on the default branch. A `grep` of `plugin/`, `scripts/` and `cli/src/` found no reader of another branch's per-branch path. The only readers there are humans and a read model that does not exist yet.

### 1.4 Telling a path's branch

`branch-reviewer` excludes run artifacts from the code diff with `':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'` (`plugin/agents/branch-reviewer.md:85-86`).

**Inference.** That glob over-matches: `*feat_x*` also matches `feat_x_y`'s files. A reviewer's exclusion can live with that; a deletion cannot. Each directory's naming is an anchored suffix or a subdirectory: `_story_plan.md`, `_progress.md`, `<branch>/`. So a pattern per `STATE_DIR_ENTRIES` row recovers the branch from a path exactly. The inbox already relies on anchored suffixes so that "a branch whose own name contains `review` or `task_prompt` is not misrouted" (`autonomous_inbox/README.md:3`). A path that no pattern resolves is kept, never guessed.

## 2. This repository's mechanism: a two-trunk publication

**What it does.**
- `dev` is the trunk and carries both the product and the adoption. `main` carries the product only (`scripts/publish-main.sh:8-11`).
- On every push to `dev` (`.github/workflows/publish-main.yml:8-10`), the script reads dev's tree into a temporary index (`publish-main.sh:160-162`).
- It force-removes seven root paths, `harness-runs` among them (`:73-81`, `:164-169`), and cuts init's managed block out of `.gitignore` (`:171-185`).
- It writes one commit whose only parent is main's tip, carrying a `Published-from: <dev sha>` trailer (`:21-26`, `:211-222`). When the pruned tree equals main's, "nothing is published" (`:25-26`, `:190-193`).
- It force-pushes that commit to a `publish` branch (`:236-237`). A human merges it with **Rebase and merge** (`:38-43`), because main's ruleset admits only the admin role, through a pull request (`:28-36`).
- A guard refuses to publish while main carries a commit that did not come from dev (`:50-57`, `:109-154`).

**Why it exists.** `main` "is the branch adopters install the plugin from, so nothing automated may write to it" (`:30-31`). The script removes the **whole adoption** (`devscene.config.json`, `.claude`, `scripts`, `githooks`, `harness-runs`), not just the run artifacts. It is hand-written for this repository, and `init` does not generate it (`:4-6`).

**Why it does not generalise** (Inference, from the costs it names):

| Cost | Source |
|---|---|
| `defaultBranch` must be the working trunk (`dev`), so GitHub's default branch and the config's differ | `publish-main.sh:8-11`; schema `defaultBranch`, "The branch new work branches off and merges back into" (`schemas/devscene.config.schema.json:29-34`) |
| A second protected branch, a staging branch, and a ruleset pinning `rebase` | `publish-main.sh:28-43` |
| A human merge for every publication | `publish-main.sh:257-261`; `publish-main.yml:12-15` |
| A workflow token with `contents: write` and `pull-requests: write` | `publish-main.yml:16-18` |
| A commit made on `main` by any other route must be cherry-picked back with `-x` | `publish-main.sh:50-57`, `:152` |
| The artifacts still accumulate on `dev`, where the team works | `publish-main.sh:8-10` |

**Inference.** The last row decides it. Adopters object to accumulation on the branch they work from, and a two-trunk model only moves the clean tree to a branch nobody develops on. It fits an adopter who already runs a develop/release split. It is not a general answer.

## 3. The options

### 3.1 When removal may run at all

Artifacts stay on the run branch while the run is alive (settled). "Alive" lasts longer than "ready for review", and it can outlast the merge:
- **Rounds continue after "ready for review".** "Marking it ready for review does not close it to rounds". A round counts only on a head whose tip "carries its task prompt or `<stateDir>/flow_progress/<branch>_progress.md`" (`docs/github-run-control.md:251`), and it also needs the story index at the tip (`:261`).
- **`deliver` cannot push.** It runs at completion with `contents: read` (`scripts/remote-run.sh:426-495`; `cli/templates/github/workflows/devscene-run.yml:1111`, `:256-257`), which is too early anyway.
- **A run can continue on its branch after the merge.** "a merged pull request cannot be reopened, so after a merge" a stopped run resumes "only on the issue" (`docs/github-run-control.md:387`). A local round can also continue on the branch. This repository keeps head branches on merge (`gh api`: `delete_branch_on_merge: false`).
- **The run branch takes default-branch changes in.** `refresh-branch.sh` merges the default branch **into** the run branch (`scripts/refresh-branch.sh:1-4`). `plan_orchestration_instructions_core.md`, `commit-on-branch.sh` and `remote-run.sh` all call it (`grep -l`).

**Inference.** The merge does not mark the end of a run; the deletion of its branch does.

**Inference, worked through under merge commits.** After the first merge, the merge base of the default branch and the run branch is the branch's merged tip, and that tip carries all of the branch's artifacts. Then:
- **A removal on the default branch reaches the live branch.** The next `refresh-branch.sh` carries the deletion into the live branch. Files the run has not touched since the merge vanish without a conflict: the task prompt, the story index, earlier reviews.
- **Rounds then break**, by the entry rule at `:251` and `:261` above.
- **Files the run did touch become modify/delete conflicts**: the re-seeded ledger and the statistics.

Under squash merges the base stays at the fork point, but a refresh between the merge and a removal moves the base onto the squash commit, and the same loss follows.

**Inference.** Removal is safe at two points only: as the branch's **last commit**, or for a branch that is **finished**, meaning its head is deleted.

### 3.2 (a) Strip at merge time and squash-merge, with `refs/pull/<n>/head` as the archive

**Mechanism.**
- A finalize step commits, on the run branch, the deletion of the branch's own `<stateDir>/` paths (§1.4).
- The PR is then squash-merged. The squash carries the net diff, so no artifact reaches the default branch's tree or history (**Inference** from how a squash is built).
- GitHub says only that "Commits in a pull request are available in a repository even before the pull request is merged" (https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/checking-out-pull-requests-locally).

**The archive claim, checked.**
- **The user cannot change PR refs.** "The remote `refs/pull/` namespace is *read-only*" (same page). The sensitive-data guide says a push "will fail to push any refs starting with `refs/pull/`, since GitHub marks those as read-only". It also says purging data means "removing the internal references used for displaying the diff view in pull requests, so you will no longer be able to see these diffs" (https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).
- **A deleted head branch can be restored.** GitHub lets a closed PR's deleted head branch be restored (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-branches-in-your-repository/deleting-and-restoring-branches-in-a-pull-request).
- **No page states how long the refs are kept.**
- **Measured here** (`git ls-remote`, `gh pr`): 354 pull requests and 354 `refs/pull/*/head` refs, against 10 remaining `refs/heads/*`.
  - `refs/pull/1/head` exists; PR #1 merged on 2026-09-16.
  - `refs/pull/524/head` is `5a64ff29`, PR #524's `headRefOid`, and its head branch `feat_setup_screen` is gone.
- **Unverified: retention on GitLab and without a forge.**
  - GitLab's docs have said merge-request head refs are deleted 14 days after merge. A GitLab issue says that behaviour "is behind a feature flag that is currently disabled", so "merge request refs are not cleaned up" (https://gitlab.com/gitlab-org/gitlab/-/issues/429894). A user report in https://gitlab.com/gitlab-org/gitlab/-/issues/577259 says they are cleaned "after two weeks". The sources conflict.
  - With `forge: none` there is no PR ref. `cleanup-merged-worktrees.sh` runs `git branch -D` once the upstream is gone (`scripts/cleanup-merged-worktrees.sh:37`, `:707`), which leaves the pre-strip commits unreachable.
- **A default clone does not fetch the ref.** Reading it takes `git fetch origin pull/<n>/head` (first GitHub page). That keeps clones small, and it also hides the archive.

**Costs to the adopter.**
- **Squash merges only.** A merge commit or a rebase merge keeps the artifact commits reachable from the default branch (**Inference**). GitHub can require a merge type: "the targeted branches may only be merged based on the allowed type" (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).
- **A finalize trigger,** with push rights on the run branch.
- **A required status check** that fails while the head adds per-branch files.

**What it breaks.**
- **Rounds after finalize** (§3.1). Reverting the strip commit re-opens them (**Inference**).
- **The two human folds.** They must happen before finalize, or read the PR ref.
- **Fork 03 §7's read model.** It must enumerate PR refs instead, which works only on GitHub.

**What it fixes.** A reused name no longer finds the merged branch's ledger on the default branch. The idempotent create path otherwise "reads the existing ledger rather than resetting it" (`cli/templates/state-dir/flow_progress/README.md:7`).

### 3.3 (b) A separate state ref per branch

**As the live store,** it breaks the settled one-commit rule (`_brief.md:19`). Fork 03 §6 weighs that.

**As a post-run archive** (`refs/devscene/archive/<branch>`, written before a strip), it fills the gap (a) leaves on GitLab and without a forge. Its costs:
- a second push path; `push-branch.sh` keeps a single refspec (fork 03's decision);
- custom refs that do not appear in GitHub's UI (**Inference**);
- a reused name that collides unless the ref carries a date or run id.

`cleanup-merged-worktrees.sh` acts only on local branches whose upstream is `[gone]` (`:5-10`), so nothing would sweep these refs.

**Inference.** Worth it only alongside (a).

### 3.4 (c) Two-trunk publication

See §2. For an adopter it is a change of branching model, not a setting. **Inference:** document it as a pattern to copy (`publish-main.sh:4-6`).

### 3.5 (d) Cosmetic: `linguist-generated`

The attribute keeps paths out of diffs by default and out of language statistics (https://docs.github.com/en/repositories/working-with-files/managing-files/customizing-how-changed-files-appear-on-github). A single line, `<stateDir>/** linguist-generated=true`, would collapse a run's artifact lines in the PR view.

The init-written `.gitattributes` calls linguist hints "a project decision the harness has no opinion about" (`.gitattributes:3-6`). The framing that reviewers read prose artifacts in the PR diff (`_brief.md:15`) argues against collapsing them by default. **This option does not reduce accumulation.** **Inference:** offer it as a documented one-line opt-in.

### 3.6 (e) Others found

**(e1) Prune finished branches' artifacts from the default branch, through a pull request.**

*What is removed* (**Inference**). A path's branch is read with §1.4's per-row pattern. A path is removed only when all of these hold:
- the path is under `<stateDir>/`, tracked on the default branch, and outside §1.2's set;
- its branch is **finished**: `origin` has no `refs/heads/<branch>`, and on GitHub no PR from it is open.

That is the same "upstream gone" signal `cleanup-merged-worktrees.sh:5-10` acts on. A live branch, merged or not, keeps everything, so §3.1's refresh walk cannot reach it. The rule holds under merge commits, squash and rebase alike, so the merge method is free. Paths that no pattern resolves are kept, and the PR body lists them.

*The archive.* The commit that brought a file to the default branch stays in history, so `git show <commit>:<path>` reads it on every forge. History still grows; the tree does not.

*Precedent.* The `changesets/action` `version` step will "read and delete changesets" through a "Version Packages" pull request it creates and updates, with `contents: write` and `pull-requests: write` (https://github.com/changesets/action). Fork 04 §3.1 records Changesets' warning about branch-scoped state riding into the default branch.

*Mechanism* (**Inference**, shaped like `publish-main.sh`):
- a script builds one commit on the default branch's tip and force-updates a staging branch, `devscene/prune`;
- a rolling PR from that branch is merged by a human, so a PR-only rule on the default branch still holds;
- when nothing qualifies, nothing is staged, as with `publish-main.sh:25-26`. This also makes the push from the prune PR's own merge a no-op.

*Costs.*
- **The token and the adopter's CI.** "events triggered by the `GITHUB_TOKEN` will not create a new workflow run". The exceptions are the dispatch events, and `pull_request` `opened`, `synchronize` and `reopened`, whose runs wait in an "approval-required" state (https://docs.github.com/en/actions/concepts/security/github_token).
  - A staging branch updated, or a PR opened, with the job's token therefore does not run the adopter's CI unapproved.
  - With required status checks, the prune PR merges only after a human approves the runs, an admin bypasses the checks, or a PAT or App token is configured.
  - The harness already offers such a token for its own PRs, `HARNESS_PR_TOKEN` ("so the adopter's CI runs without an approval click", `scripts/remote-run.sh:440-441`). The prune workflow would read the same secret when it is set, and otherwise fall back to the job's token and a printed link.
- **The repository setting.** Opening the PR automatically also needs "Allow GitHub Actions to create and approve pull requests", which is off in this repository (`publish-main.sh:257-261`).
- **The control workflow.** Closing or merging the prune PR fires `devscene-control.yml`, because its `pull_request` `closed` prefilter takes every same-repository PR (`:39-40`, `:267-268`). Its documented outcome is a job "which `control` ends in one line when the branch had no run" (`:56-60`). That is one short job per prune, or none if `devscene/prune` is excluded in the job's `if`.
- **Prunes only happen once heads are deleted.** An adopter who never deletes head branches gets no prune. `doctor` can say so.

*What it breaks.*
- **The two human folds** (§1.3) must happen before the prune PR merges, or read history. The PR body lists the intake and digest files it removes.
- **Fork 03 §7's read model** indexes `git log --diff-filter=A -- <stateDir>/` on the default branch instead of `ls-tree` of its tip.
- **A restored head branch** that continues after a prune, under merge commits, hits §3.1's walk again (**Inference**; an edge case).

*What it does not break.*
- **A branch continuing after its merge** is not finished, so nothing of it is pruned. Under squash, its next PR re-adds its whole artifact set to the diff, the same as today.
- **A run branch cut before a prune and merged after it** never changed the pruned files, so the three-way merge takes the deletion (**Inference**).
- **`cleanup-merged-worktrees.sh`, `branch-status`, `deliver` and the progress comment** (§1.3).

**(e2) Push rulesets that restrict file paths.** A push ruleset can "Prevent commits that include changes in specified file paths from being pushed". Push rulesets "block pushes to a private or internal repository and that repository's entire fork network" (rulesets page above). Only branch and tag rulesets are described as targeting branches. A push ruleset cannot exempt run branches, and it is not offered for public repositories, so it is not usable here.

**(e3) Ignore the tree.** The settled framing rules this out: artifacts are committed while the run is alive.

### 3.7 Summary

| Option | Default-branch tree | History | Forges | Merge method | Ends rounds early | Adopter setup | `cleanup-merged-worktrees.sh` |
|---|---|---|---|---|---|---|---|
| keep (today) | grows | grows | all | any | no | none | unaffected |
| (a) strip + squash | clean | clean | GitHub, by measured retention | squash only | yes, at finalize | squash rule, finalize step, required check | unaffected; local pre-strip commits lost |
| (a)+(b) | clean | clean | all | squash only | yes | as (a), plus archive refs | unaffected; does not sweep archive refs |
| (c) two-trunk | clean on the distribution branch only | same | GitHub as built | rebase onto main | no | second trunk, ruleset, human publications | unaffected |
| (d) linguist | grows (hidden in diffs) | grows | GitHub | any | no | one line | unaffected |
| (e1) prune finished branches | clean after each prune | grows | all | any | no | workflow or hand-run script; a human merges; PAT or approval for CI | unaffected; it acts on local `[gone]` branches (`:5-10`) |

## 4. Interaction with forks 01–03

- **Fork 02's second file.** `run_state/<branch>.json` (`02-record-shape.md:165`) costs (e1) one pattern row, `<branch>.json`, and a README in §1.2's set. Under (a) it is one more path removed at finalize.
- **Fork 03 §1, "never pruned".** Under (e1), "never pruned" holds for history, not for the tip. §7's guarantee 1 (`ls-tree`) becomes "index history"; guarantee 5 (`git log -p`) already points that way.
- **Fork 03 §1.1's stale-record test.** It decides between inherited and own by whether the adding commit is in `origin/<defaultBranch>..HEAD`, and it stores no marker (`03-storage-and-concurrency.md:37-46`). Its interaction with (e1):
  - **Once a name's files are pruned,** a reused name finds nothing on the default branch, so the test's case is gone.
  - **The test still serves the window** between a head's deletion and the next prune, and names whose files no pattern resolves.
  - **(e1) does not cause the case below.** Under merge commits, a branch that continues after its own merge has its ledger's adding commit reachable from the default branch. The test then reads the branch's own record as inherited and recreates it instead of resuming (**Inference**, from §3.1's walk). Fork 03 should state this case; it exists under keep as well.
- **Order relative to #525 and #526.** Independent: neither changes which paths are per-branch.

## Proposed decision

- **Keep today's behaviour as the default. Add one opt-in setting for what happens after a branch is finished.**
  - Reason: no agent or script reads a merged branch's artifacts (§1.3).
  - Setting: an optional top-level key `"mergedArtifacts": "keep" | "prune"` in `schemas/devscene.config.schema.json`, with **no schema default**; absent means `keep`. An "**added optional key with no default**" does not raise the config version (`:22`).
- **`prune` is (e1): remove finished branches' per-branch artifacts from the default branch, through a pull request.**
  - "Finished" means `origin` has no head for the branch and, on GitHub, no PR from it is open.
  - Reasons: it works under any merge method, because live branches are untouched (§3.1). It needs no finalize step and no `refs/pull` retention. It works without a forge. It leaves every artifact in history.
- **Do not ship (a) now.** It depends on unpromised `refs/pull` retention (§3.2), requires squash merges, and ends rounds at finalize. Revisit it if adopters need clean *history*.
- **Do not generalise (c).** Document `publish-main.sh` as a pattern (§2).
- **Document (d)** as a one-line opt-in (§3.5).
- **By party:**
  - **CLI and templates:**
    - `STATE_DIR_ENTRIES` rows gain a branch pattern, and the cross-branch set is declared beside `STATE_DIR_LEDGERS` (`stateDir.ts:4-8`, `:145`). The set is the READMEs, both ledgers, `docs_catalog/needs_review.md`, `docs_catalog/parity_gaps.md` and `docs_catalog/reviews/`.
    - A new `prune-merged-artifacts.sh`, as a template under `cli/templates/scripts/` mirrored in `scripts/`, with `--dry-run`, a no-op exit and a printed link.
    - A workflow template, written only when `mergedArtifacts` is `prune` and `forge` is `github`. It runs on push to `defaultBranch` with `contents: write` and `pull-requests: write`, uses `HARNESS_PR_TOKEN` when set, and excludes `devscene/prune` from `devscene-control.yml`'s `pull_request` prefilter.
    - `doctor` reports the key, and warns when heads are never deleted.
    - Tests: `cli/test/prune-merged-artifacts.test.mjs` (pattern resolution, the finished test, cross-branch files kept, the no-op), state-dir and generator suites for the new rows, a `doctor` suite, and a negative schema fixture `schemas/negative/merged-artifacts-unknown.json`.
  - **Plugin:** the improvement-observation and clarification-digest instructions and READMEs state that the fold precedes the prune PR or reads history (`improvement_observations_instructions.md:18`, `:122`; `improvement_observations/README.md:5`; `clarification_digests/README.md:5`).
  - **`devscene-flow-host`:** nothing for the prune. A later read model reads history.
  - **`graphscene`:** nothing.
- **No migration step** (`_brief.md:21`). Switching `prune` on removes whatever the default branch holds for finished branches at the next prune.

## Dependencies on other forks

- **Fork 02:** the record is a branch-named file under `<stateDir>/` (`run_state/<branch>.json`, screened pairs only).
- **Fork 03:**
  - The store of record stays git.
  - Under `prune`, "never pruned" becomes "kept in history".
  - Its stale-record test keeps a smaller role, and should state the continue-after-merge case under merge commits (§4).
- **Fork 01:** every committed per-branch file sits under `<stateDir>/`, with a branch-derived name.
- **Fork 04:** its Changesets warning (its §3.1) is prior art for (e1).

## Open questions

- **Tree or history?** Do adopters object to the tree, or to history and clone size? (e1) fixes the tree only.
- **Does GitHub commit to keeping `refs/pull/<n>/head`?** Measured for 354 PRs over 2.5 months; no page promises it.
- **Which token should the prune PR use?** Should it rely on `HARNESS_PR_TOKEN`, or accept approval-required CI runs?
- **`docs_catalog/reviews/<slug>/`:** keep it as cross-branch slug history, or prune it? The next-free index tolerates an empty directory (`docs_phase_instructions.md:41`).
- **Prune trigger:** should the prune run on `delete` of a run branch, which `devscene-control.yml` already receives, instead of on push to the default branch?
- **A restored and continued branch after a prune** under merge commits (§3.6): document it, or refuse a refresh that deletes branch-own files?

## Fork verdict

On this repository, the default branch holds 35 cross-branch files and 5 717 per-branch ones, and nothing automated reads the per-branch ones after merge. `lessons.md` is cross-branch but written on the run branch, so removal must target named per-branch files, never reset `<stateDir>/`. Review exposed a constraint the first draft missed. A run can continue on its branch after its merge, and `refresh-branch.sh` merges the default branch in, so any removal on the default branch while the branch lives deletes the live run's own files under merge commits. The recommendation therefore narrows: still an opt-in post-merge prune, `"mergedArtifacts": "prune"`, but limited to **finished** branches, those whose head is deleted with no open PR. That keeps it independent of the merge method. Strip-before-squash keeps history clean, but it rests on unpromised `refs/pull` retention and ends rounds early. The two-trunk publication solves a different problem. The main cost of `prune` is that history still grows. The prune PR also does not run the adopter's CI without a PAT or an approval. Confidence is high on the inventory and the timing constraints, and medium on the prune mechanism and the per-row path patterns, which no run has exercised.

## Review response

- MF1: applied. §3.1 now walks a branch that continues after its merge, under merge commits and squash. (e1) prunes only **finished** branches (no remote head, no open PR) through per-row anchored patterns (§1.4), so the merge method stays free. "Needs no merge-method rule" now rests on that rule; the old line 134 and the §3.7 row are rewritten.
- MF2: applied. 41 rows at `:90-138`, fork 02 cited at `:165`/`:253`, cleanup cited at `:37` and `:707`.
- SF1: applied. The `GITHUB_TOKEN` trigger rule is in (e1)'s costs, the §3.7 setup cell and Open questions. The workflow uses `HARNESS_PR_TOKEN` when set.
- SF2: applied. The sensitive-data guide is cited in §3.2 and in Searches. Retention stays unpromised. The Support detail is not stated, because the fetched page did not say it.
- SF3: applied. (e2) is now Documented from the rulesets page.
- SF4: applied. The test is named the stale-record test. §4 covers the continue-after-merge misread and what `prune` removes and leaves. Dependencies are updated.
- SF5: applied. Measured is folded into Documented, with the command as source. Inferences in tables are labelled.
- SF6: applied. `branch-status`, `deliver` and the progress comment are shown unaffected (§1.3). Tests and a negative fixture are named. The prune PR's `control` job outcome and the prefilter exclusion are stated.
- NtH1: applied. GitLab issue 429894's conflict is added, and the claim stays Unverified. The keep-around refs detail is not added: the fetched page did not mention them.
- NtH2: applied. The re-added artifact set under squash is in (e1)'s "does not break".
- NtH3: applied. The no-op rule covers both nothing-to-prune and the prune PR's own merge.
- NtH4: applied. A `cleanup-merged-worktrees.sh` column is in §3.7.
- NtH5: nothing to apply (a passing check).
