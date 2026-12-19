# Run state record research — Storage and concurrency

**Who reads this:** the maintainer deciding how run state is held next to the flow-progress ledger, and the planning sessions of `chore_remove_run_mode` (#525), `feat_setup_ledger` (#526) and whatever branch builds the record. **It owns:** where a branch's run records live and what happens to them after merge; every writer that can touch one branch's records at once, and what serialises it; whether a structured record changes conflicts; the storage alternatives, weighed as evidence; where a database fits. **It does not own:** the inventory of each line form and its readers (fork 01); one file or two, and the format (fork 02); other tools' prior art (fork 04); artifacts off the default branch (fork 05).

## How this was researched

Date: 2026-12-04, branch `chore_run_state_record_research` at `d9a6d914`. Web sources were retrieved on the same date. Revised after review the same day (`## Review response`).

**Route.** The registry, lock, copy-liveness, clone-sync, placement and bundle sections of `harness-run-lib.sh`; `create-worktree.sh`, `push-branch.sh`, `remote-run.sh`; the watcher's launch guards; the two run workflows; `docs/remote-execution.md`, `docs/github-run-control.md`, `docs/watcher.md`; the flow host's push, store, screen and ledger modules; GraphScene's store protocol; the retrieval, RAG and Studio documents; `repoRoot.ts` and `.gitattributes`; issues #525, #526. Footprints measured with `git ls-files` and `du`.

`scripts/` and `cli/templates/scripts/` hold byte-identical copies of `push-branch.sh`, `remote-run.sh`, `lib/harness-run-lib.sh` and the state-dir `flow_progress/README.md` (`diff -q` printed nothing), so citations name `scripts/` and `harness-runs/`. Nothing was run.

**Web:** git-scm.com (`git-notes`, `gitattributes`, `git-fetch`), docs.github.com (concurrency, caching, artifacts, triggers), sqlite.org, neon.com, supabase.com.

Statements are **Documented** (a cited source says it), **Inference** (this fork's conclusion) or **Unverified**. An unlabelled sentence with a citation is Documented.

**Searches that found nothing:**
- No use of SQLite, `git notes`, `refs/notes` or an orphan state branch anywhere in `scripts/`, `cli/src/` or `docs/*.md` outside research folders.
- No guard in the watcher, `create-worktree.sh` or the plugin against a new branch whose name matches a merged branch's ledger already on the default branch.
- No code in the flow host or the watcher that stops a run when its push loses a race; both only record it.
- `harness-review` does not occur in `scripts/remote-run.sh`: the verb takes no concurrency group.

## 1. Scope: one branch's records, and what happens after merge

**Per-branch by path.** The ledger is `<state_dir>/flow_progress/<branch>_progress.md` (`plugin/instructions/autonomous_pause_and_ledger.md:39-42`). Its three artifact kinds, `ledger`, `ledger-flip` and `graph-hash`, all stage that one path (`scripts/lib/unit-commit-lib.sh:609-619`). Walk state is kept per flow and branch, at `.flow_walker_state/<flow>/<branch>.json` (`devscene-flow-host/src/devscene_flow_host/host/store.py:1-7`), and is gitignored (`.gitignore:51`).

**Kept on the default branch, never pruned.** Pull requests are squash-merged: each of the last five commits has one parent (`git log --format='%h %p'`). The whole state dir travels with them.

On this branch, `harness-runs/` holds 5 752 of the repository's 7 191 tracked files: 136 MB of tracked bytes, 141 MB on disk. `flow_progress/` holds 180 ledgers plus its README, in 724 KB. 58 of those ledgers carry `screened:` lines and 2 carry `- graph-hash:` (all measured). Nothing removes them: the ledger is "append-only and is never rewritten, compacted or cleared by hand" (`harness-runs/flow_progress/README.md:9`).

**Inference.** Keeping records on `dev` and `main` gives a free audit trail, and it is the input a read model needs (§7). It has two costs.
- **Growth.** About 4 KB per ledger, which is small next to the prose artifacts. A second per-branch record of that size changes nothing measurable.
- **Reused names.** A branch cut later under the same name inherits the merged branch's ledger from `dev`. The create path is idempotent: it "reads the existing ledger rather than resetting it" (`harness-runs/flow_progress/README.md:7`). Such a run would therefore resume an all-`[x]` ledger. No guard was found (Searches).

  The remote side met the same hazard with the state bundle: "a run on a reused branch name restored the bundle of an earlier, deleted branch's run". It fixed it with a lineage bound: a run counts only when its `headSha` is in `git rev-list refs/remotes/origin/<defaultBranch>..HEAD` (`docs/remote-execution.md:268`). §1.1 proposes the same test for records. **Unverified** whether a real run has hit the hazard.

### 1.1 A stale-record test derived from history, not a stored marker

**Inference.** A record is the branch's own when the commit that added its path is in `origin/<defaultBranch>..HEAD`. That commit is `git log --diff-filter=A --format=%H -1 -- <path>`.

- **A record inherited from `dev` fails the test.**
  - Under squash merge, the path was added on `dev` by the squash commit.
  - Under merge commits, it was added by the old branch's commit, which is now an ancestor of `dev`.

  Either way, the adding commit is reachable from `origin/<defaultBranch>`, so the test reads the record as stale. Squash merge is therefore not assumed.
- **The branch's own record passes**, before its first push as well, because the range is computed against the local `HEAD`.
- **`refresh-branch.sh` keeps working.** It merges the default branch in and never rebases (`docs/remote-execution.md:268`), so the branch's own adding commit stays outside the range's exclusion.
- **No new field is needed.** No fallback or conversion is proposed for a ledger written before the change and resumed after it: by the settled framing (`_brief.md`) that is not a case to serve. The test still matters for the 180 merged ledgers already on `dev`, which a reused name would inherit.
- **When the range cannot be formed** (`origin/<defaultBranch>` absent), the test is unbounded, as `restore`'s is (`docs/remote-execution.md:268`, "When the list cannot be formed"). The record is then trusted, and a warning line is printed.
- **On a stale record**, the create path writes a fresh record over it, in the same commit as the ledger's creation. It does not resume.

Compared with the bundle bound, this tests the record's own adding commit instead of a run's `headSha`. Both rest on `push-branch.sh` never forcing (`scripts/push-branch.sh:303-310`), and on jobs checking out with `fetch-depth: 0` (`docs/remote-execution.md:268`).

**Inference on pruning and archiving.** Pruning after merge would remove the read model's input, and it would save little. Archiving to another ref adds a second push path (§6). Keeping the records is the cheapest of the three; the reused-name hazard is closed by §1.1, not by storage.

## 2. Who can write one branch's records, and what serialises them

| Writer | Where it writes | What serialises it today |
|---|---|---|
| The run in its run copy: the driving fork, flow-host function nodes, `commit-on-branch.sh` | The branch in the run copy, then `origin/<branch>` | **One live copy per branch.** `create-worktree.sh` refuses a second (`scripts/create-worktree.sh:90-92`, `:321-334`), through `hr_run_copy_live_var` (`scripts/lib/harness-run-lib.sh:5295-5308`). **Ref discipline.** Refs move by compare-and-swap `update-ref`, and a diverged clone is refused at sync-in (`:4970-4988`). **One ledger writer.** Inside the copy, only the driving fork writes the ledger (`harness-runs/flow_progress/README.md:5`). |
| The watcher's pre-launch commits: task prompt and docs checklist, plus the review file on a remote run | The branch in the main checkout, by plumbing | `hr_commit_placed` moves `refs/heads/<branch>` "only by a compare-and-swap `update-ref`" (`harness-run-lib.sh:174-180`, `:5789-5799`). The launch guards archive a duplicate drop, and a drop for a branch that a `parked`, `paused` or `park_loop` record owns (`docs/watcher.md:13`, `scripts/autonomous-watcher.sh:5629-5640`). |
| The watcher and its engine subshell, and `remote-run.sh` | The run registry: machine-local JSON | A `mkdir` lock beside the file, broken as stale after 10 s; readers take no lock (`harness-run-lib.sh:3545-3600`; `hr_registry_lock` at `:3639`). |
| A remote `run` job | `origin/<branch>` from a fresh checkout, plus the `harness-state` artifact | Concurrency group `harness-run-<branch>` (`devscene-run.yml:612-614`). |
| A review job (`devscene-control.yml`) or the `collect` job placing a round | `origin/<branch>` | **The group belongs to the job, not the verb.** The job holds `harness-review-<branch>` (`devscene-control.yml:275-277`, `devscene-run.yml:1226-1228`). It places a round only when no `run` job is running or queued (`docs/github-run-control.md:273-279`). |
| `remote-run.sh review` run on a user's machine (the GitHub route of `/devscene:branch-user-review`, `plugin/commands/branch-user-review.md:37`, step 7) | `origin/<branch>` | **Check-then-act only.** It reads settledness from GitHub (`scripts/remote-run.sh:166-175`), then commits and pushes. It holds no group (Searches). See §3. |
| A local `/devscene:branch-user-review` round | The main checkout's inbox, then the run copy | **Local view only.** Candidates are `completed` or `failed` records of the *local* registry (`plugin/commands/branch-user-review.md:30`). A record with `execution: github-actions` takes the GitHub route instead (`:37`). |
| Any push | `origin/<branch>` | **Fast-forward only.** `push-branch.sh` pushes one refspec, `refs/heads/<branch>:refs/heads/<branch>` (`scripts/push-branch.sh:700`). It never forces, and never retries, fetches or rebases a `! [rejected]` push (`:303-310`, `:735-737`). |

**The rule of record:** "A push that loses a race fails loudly, and is never fetched, rebased or retried" (`docs/github-run-control.md:281`). There are two reasons. A rebase would make the pushed history differ from the tree the gates ran on. And an unattended job cannot resolve a conflict (`:283-284`).

**Readers that need the record on the branch.** Fork 01 owns the full list. This fork assumes that every record it places "on the branch" can be read the way the ledger is read today:
- **From the remote ref.** `remote-run.sh` tests for the ledger on `refs/remotes/origin/<branch>` with `git cat-file` (`scripts/remote-run.sh:4878-4881`). It renders the progress comment through `hr_ledger_phases` (`:383-386`).
- **The docs engine's ledger is a different file**, `docs_catalog/<branch>_docs.md` (`plugin/commands/branch-status.md:75`), and it posts no progress comment (`remote-run.sh:385-386`).
- **The user-review re-seed** carries `screened:` lines into the new round (`autonomous_pause_and_ledger.md:285-287`). A separate record file would carry them with no re-seed at all, because it is not overwritten per round. That is fork 02's to confirm.

## 3. Where that serialisation does not hold

**Within one machine it holds.** Both refs move by compare-and-swap, a second copy is refused, and the registry is locked. **Inference:** a structured record in the run copy is as safe as the ledger, because the same writers and the same ref discipline cover it.

**Across machines nothing serialises before the push.** The local liveness checks read the *local* registry and the local `git worktree list` (`harness-run-lib.sh:5326-5360`). GitHub's concurrency groups cover only jobs. This leaves four cases open:

1. **Two people, two local runs of one branch.** Each watcher sees no live copy and launches. The first push lands; the second gets `! [rejected]`.
2. **A local user-review round while someone else's remote run is in flight.** The local record is `completed` from an earlier local run and carries no `execution` field. The command therefore takes the local route (`plugin/commands/branch-user-review.md:30`, `:37`) and never asks GitHub. **Inference** from the routing text; not observed.
3. **`remote-run.sh review` from a machine.** It checks settledness (`remote-run.sh:166-175`), then commits and pushes (`:202-205`). A review job placing a round, or a `run` dispatched between the check and the push, can win. The loser's push fails and `review` exits 4 (`docs/github-run-control.md:286`), so `origin` stays safe. Still, this is a check-then-act window, not serialisation.
4. **A person's own push while a run is going** (`docs/github-run-control.md:281` names it).

**What a lost race does to a losing run.**
- `push-branch.sh` prints `push failed for <branch>: origin has commits this branch does not (not retried)` and exits 0 (`scripts/push-branch.sh:735-737`). Its header keeps every failure non-fatal on purpose: "a stale remote is recoverable and a halted run is not" (`:27-36`).
- The flow host files that line under `failed`, the same kind as a network failure after three attempts, a policy refusal or `— nothing to push` (`host/push_points.py:15-18`, `:51`).
- On `failed` it records a `silent-failure` observation, "the landed commit stays unpushed until the next push", and continues (`host/planning_functions.py:198-204`; also `host/drive_start.py:119-126`).

**Inference:** the losing run keeps committing on a lineage that can never fast-forward, and its records diverge from `origin`'s until a person merges or discards one lineage.

The settled claim "one writer per branch plus non-fast-forward covers concurrency" therefore **holds in part**. It holds for `origin`'s integrity. It does not stop a cross-machine loser early, and it gives the loser no clean stop.

**A database would not fix this.** A shared database lock could stop a second launch, but the work products are still commits on a git branch, so the first fast-forward still decides (Inference). Two changes in git narrow the gap, and neither is about storage:
- **A launch pre-check.** At launch and resume, require that `origin/<branch>` is an ancestor of the local tip; refuse when the tip is behind or diverged.
  - A tip *ahead* of `origin` passes. A run killed between a work commit and its push leaves exactly that, and the drive start publishes it (`host/drive_start.py:116-126`).
  - When `origin` is unreachable, the check is skipped with one warning line. Today's offline launch keeps working (`scripts/create-worktree.sh:19-25`).
  - It is a pre-check, not a lock. Two launches inside the same window both pass, so the push rejection stays the actual guard (Inference).
- **A distinct push kind for a lost race.** `push_points.py` gains a `rejected` kind, matched on the `origin has commits this branch does not` line. The push node parks only on `rejected`. Every other `failed` cause stays an observation, as `push-branch.sh`'s non-fatal rule intends.

## 4. Does a structured record change conflicts?

Conflicts on a branch's records arise in only three ways:
- **Two lineages of one branch meet:** the races above, resolved by hand.
- **`refresh-branch.sh` merges the default branch in** (`scripts/refresh-branch.sh:2`). That touches the run's records only when the default branch has a file at the same path: the reused-name case, which §1.1 handles.
- **The squash merge to `dev`**, which never conflicts on a per-branch path.

| Shape | Same-region edit on two lineages | Reading the result |
|---|---|---|
| Markdown ledger, edited in place (`[ ]` → `[x]`) | A line conflict on the flipped line, or a clean merge when the lines differ | Readers match exact text: `hr_ledger_phases` (`harness-run-lib.sh:2876-2880`) and the screen's `grep -F -x` of `  - screened:` (`prompt-injection-screen.sh:618-620`). Conflict markers fail every reader. |
| One JSON document, rewritten whole | The same line conflict. A clean textual merge can still be invalid JSON. | A parser fails outright: louder than Markdown, no worse |
| Append-only, one self-contained record per line, with `merge=union` | Git's built-in `union` takes "lines from both versions, instead of leaving conflict markers", in "random order" (git-scm.com/docs/gitattributes) | Mergeable without a person, **only** if no reader depends on line order or on one line per key |

**Inference.** The format barely moves the conflict surface, because conflicts are rare by construction: one writer per branch, on per-branch paths. What matters is what a file holds.

- **Union fits** a file of order-free, set-valued facts. The screened `(path, sha)` pairs are one: a union of two sets is the right answer.
- **Union must never apply** to a file carrying any of these:
  - **Phase marks.** Two lineages holding `- [ ] P1` and `- [x] P1` would merge into both lines, in either order, with no marker. The first-`[ ]` resume rule and `hr_ledger_phases` would then read whichever line came first: a silent failure.
  - **The round header.**
  - **Any "latest" value.** The recorded graph hash is one: after a union merge, "last line wins" is undefined. Such a value needs an order key that does not depend on position, such as the round number or the commit that wrote it, or it must stay in an edited-in-place file.

So union is an option only for a file that fork 02 makes hold nothing but such sets. It is not for the ledger, and not for a mixed record.

**Cost of adopting union.** It is built in and needs no `.git/config` driver (gitattributes). But `.gitattributes` is init's "one create-if-absent target" (`cli/src/generators/repoRoot.ts:13-14`), and its template leaves "merge strategies" to the project (`.gitattributes:4-6`), so an adopter with the file never gets the line. **Inference:** shipping it needs a managed block or a `doctor` check and a policy change; against rare conflicts, leave it out until one is observed.

## 5. The settled framing, point by point

| Settled reason | What the evidence says |
|---|---|
| The tick lands in the same commit as the phase's artifact; a store outside git splits that | **Holds.** The rule is at `autonomous_pause_and_ledger.md:50-55`. The project already reversed one out-of-git carrier: the bundle once carried planning drafts, and they moved to per-round commits because a draft newer than a commit "placed beside it would mix two revisions" (`docs/remote-execution.md:215`, `:268`). |
| Adopters have no database that GitHub hosts; runners would need one reachable, with credentials | **Holds.** GitHub offers artifacts and caches, not a database. Supabase pauses a Free project after a week of too little activity (supabase.com/docs/guides/platform/free-project-pausing), and a week-long park is normal (`docs/remote-execution.md:270` sizes bundle retention for long parks). Neon Free suspends compute after 5 minutes idle and caps storage at 1 GB per project (neon.com/docs/introduction/plans). That suspend loses no data; it costs cold-start latency (Inference). |
| One writer per branch plus non-fast-forward covers concurrency | **Holds in part** (§3). `origin` is protected. A cross-machine loser is not stopped and diverges. The gap is the same under every store. |
| Prose artifacts are read with `Read` and in the PR diff | **Holds.** Settled, and outside this fork. |
| A `file \| DB \| DB+file` mode setting triples the test matrix and leaves two copies | **Holds, with a live example.** The remote side already keeps two copies of run state: the branch and the `harness-state` artifact. Keeping them apart takes a lineage bound, a withhold rule for drafts and walks, an expiry path and a `previous` move-aside (`docs/remote-execution.md:268-273`, `scripts/remote-run.sh:3052-3055`, `:3154-3166`). |

Run state already lives outside git (`.gitignore:44-91`; the `harness-state` artifact, `devscene-run.yml:413-415`). The framing concerns the **store of record for resume**: on bundle expiry "the ledger on the branch is untouched" (`docs/remote-execution.md:270`).

## 6. Storage alternatives, weighed as evidence

| Alternative | Adopter cost | What it breaks |
|---|---|---|
| **SQLite file in the repo** | None to set up; offline and on runners alike. Shell readers would need `sqlite3` or Python beside `jq` (`cli/src/doctor/checks.ts:1677-1687`). | The PR diff: binary, so nothing shows without a `textconv`, and a merge conflicts without a `.git/config` driver (gitattributes). Every write rewrites pages. Its one-writer lock assumes one filesystem (sqlite.org/whentouse.html). §1.2 survives. |
| **Postgres, self-hosted or free tier** | A server, a secret on every runner and machine, reachability from Actions, no offline use; free tiers pause (§5). docs-retrieval shows the cost for a derived index (`docs-retrieval-service/README.md:7`, `:152-157`). | §1.2 (two writes, no shared atomicity); resume from the pushed branch alone; fork jobs without the secret. |
| **Orphan state branch** | A second refspec: `push-branch.sh` pushes one (`:700`). One shared branch makes every run's push race every other's. | §1.2 (two refs, two pushes, can half-land); the squash merge no longer carries records. |
| **git notes or custom refs** | Not fetched by `+refs/heads/*` (git-scm.com/docs/git-fetch); notes follow rewrites only with `notes.rewriteRef`, which has no default (git-scm.com/docs/git-notes); no `push` trigger filters such refs (docs.github.com). | §1.2 as above; a squash commit carries no notes (Inference); invisible in the PR. |
| **Actions artifacts** (used: `harness-state`) | Per run, immutable from v4 (docs.github.com); 90 days by default, up to 400 (`devscene-run.yml:413-425`); none for local runs. | §1.2; resume after expiry; local runs. Fine as an extra carrier for losable state. |
| **Actions cache** | Evicted after 7 days unused; 10 GB; no sibling-branch restore; keys immutable (docs.github.com, dependency caching). | Everything a state store needs. Used only for the retrieval cache (`devscene-run.yml:851-852`). |

**Inference.** None of these closes §3's cross-machine race, because the deciding write is still a branch push. A database lock would be visible before work starts. An `ls-remote` pre-check only narrows the window (§3), but it costs nothing to run.

## 7. Where a database does fit

**A read model rebuilt from git.** DevScene Studio and analytics want cross-branch queries: runs by state, park waits, success rate over time, which phases fail.
- **The free core.** The Studio research asks for "one committed, versioned JSON record per branch" (`docs/studio-manager-edition-research/README.md:133`).
- **The manager view** reads GitHub with the manager's own login (`:32`, `:90`).
- **The pattern already exists for docs.** A local index built from committed files is a cache that can be thrown away. The docs index is one: PGlite under `<stateDir>/docs_index/`, ignored as a whole directory and refreshed incrementally from the corpus (`docs/retrieval.md:17-19`).

**What the record must guarantee to keep rebuilding cheap** (Inference):
1. **A fixed path per branch**, so `git ls-tree <ref> -- <dir>/` lists every record.
2. **A schema version field and a JSON Schema under `schemas/`.** A reader can then refuse or migrate, as `remote-run.sh` does for `status.json` against `HR_REMOTE_STATE_SCHEMA` (`scripts/lib/harness-run-lib.sh:6359`, `:6949`).
3. **Facts only, nothing derived.** Store the screened pair and the recorded hash, not "phase 1 done".
4. **Stable identities:** branch, round, and run or job ids where they exist. The §1.1 test separates two lineages of one name.
5. **Append-only or monotonic fields where possible**, so an indexer can take `git log -p -- <path>` since the last commit it saw.
6. **No personal data beyond what the branch already shows.** Run records lead to people (`docs/studio-manager-edition-research/README.md:31`, `:42`).

**A later backend behind an interface**, on GraphScene's `StateStore` / `FileStateStore` pattern (`graphscene/README.md:7`, `:54`): a flow-host `RunRecordStore` with a file implementation leaves room for a mirror or read path without a mode setting (Inference). The file stays the store of record.

## 8. Relation to the open database choices elsewhere (not decided here)

docs-retrieval's Postgres holds a *derived* index over a committed corpus; PGlite is the default (`docs/retrieval.md:11`, `:19`; `docs/rag-extraction-research/README.md:250`). GraphScene is storage-neutral (`.claude/context/graphscene.md:12`), and its walk state is a cache rebuilt from committed evidence (`docs/remote-execution.md:294`). **Inference:** in all three, git is the truth and any database is a rebuildable index, which keeps the three choices independent.

## Proposed decision

- **Store of record: the branch.** Records are files under `<state_dir>/`, committed with the phase's artifact and pushed by `push-branch.sh`.
  - This keeps the one-commit rule and resume from a pushed branch (`autonomous_pause_and_ledger.md:50-55`, `docs/remote-execution.md:270`).
  - Records stay on `dev` and `main` after merge, never pruned (§1).
  - Records that must survive a bundle expiry go on the branch: the screened pairs, the graph hash, the round, skip provenance. Walk state, counters, the registry and clarification working files stay machine-local or in the bundle (`docs/remote-execution.md:268-294`).
- **Stale-record test from history** (§1.1). A record whose adding commit is not in `origin/<defaultBranch>..HEAD` is inherited, not resumed. This needs no stored marker, and works under squash and merge commits alike; no compatibility path for in-flight ledgers (settled). It closes the reused-name hazard, mirroring the bundle's lineage bound.
- **No `merge=union` now.** It is safe only on a file of order-free sets, never on phase marks, the round header or a "latest" value. Shipping it would need a managed `.gitattributes` block (§4). Revisit only if a conflict is observed.
- **Narrow the cross-machine gap in git, not with a database** (§3), in a separate branch:
  - an ancestor pre-check at launch and resume;
  - a `rejected` push kind that parks the run, with every other `failed` cause left an observation.
- **No database as store of record.** A read model may come later, rebuilt from committed records behind a flow-host interface, on §7's guarantees.
- **Landing order:**
  - **After #525**, because #525 changes the ledger's top block that a split record would take from.
  - **The stale-record test lands with or after #526.** #526's `task_setup` ledger node is the one place that decides create versus resume, so the test belongs in it.
  - **The pre-check and the `rejected` park** are independent of both, and can land at any time.
- **By party:**
  - **plugin:** the ledger contract names the stale-record rule on create, and which file holds what (fork 02).
  - **CLI and templates:** no change to `push-branch.sh`'s single refspec or to `.gitattributes`. The watcher's launch gains the pre-check.
  - **devscene-flow-host:** `records/` owns the reader and the stale-record test; `host/push_points.py` gains `rejected`; the push node parks on it.
  - **graphscene:** unchanged.

## Dependencies on other forks

- **Fork 01:** assumes its class split. Run state that must survive a job boundary (screened pairs, graph hash, round, `remote-skipped:`) is distinct from machine-local control. Fork 01 also owns the full reader list; this fork assumes every on-branch record is readable from `refs/remotes/origin/<branch>`, as the ledger is (§2).
- **Fork 02:** assumes its shape is one or more files on the branch, staged by `commit-on-branch.sh` in the work's commit. §4's union option applies only if it produces a file of order-free sets.
- **Fork 04:** none assumed. Its prior art may sharpen §6's custom-refs row.
- **Fork 05:** not read. If it moves artifacts off the default branch, §1's "kept on `dev`" and §7's read-model input change, and §1.1's test still holds for whatever stays on the branch.

## Open questions

- Has a real run ever reused a merged branch name and resumed the old ledger? Does the watcher's identical-re-drop path for a task prompt mask it? A run or a watcher test settles this.
- Should the pre-check refuse a diverged tip outright, or park with both tips named? The maintainer decides.
- Should a `rejected` push park, or only stop later pushes? The run-control rule says "fails loudly"; a park is louder than an observation.
- Is the 136 MB of tracked run artifacts on `dev` a concern for adopters? It is mostly prose, and fork 05 owns it, but a read model's ingest cost scales with it.

## Fork verdict

The store of record should stay files on the branch. The one-commit rule is written down. The project already reversed one out-of-git carrier for the reason the framing gives. Every database-like alternative either leaves git or moves to a second ref, and breaks §1.2 or resume from the pushed branch.

One settled reason holds only in part. Non-fast-forward rejection protects `origin`, but nothing stops a cross-machine loser before its first push. That includes `remote-run.sh review` run from a machine. On a lost push the flow host continues on a diverged lineage, leaving only an observation. No store fixes that. An ancestor pre-check and a park on a distinct `rejected` push kind narrow it in git.

Whether a file is append-only matters more for conflicts than its format. Union merge is safe only for order-free sets, and is not worth shipping now. Records kept on `dev` carry a reused-name hazard; a stale-record test derived from history closes it without a stored marker.

A database fits as a rebuildable read model for Studio and analytics, on the pattern the docs index already uses.

Confidence is high on the repository facts and the cited web facts. It is medium on the cross-machine scenarios, which are read from code and docs, not observed.

## Review response

- MF1 — applied: `remote-run.sh review` from a machine is now §3 case 3; §2 splits the job's group from the verb's check-then-act and records that `harness-review` does not occur in `remote-run.sh`.
- MF2 — applied: the launch check is now "`origin/<branch>` is an ancestor of the tip". A tip ahead passes, so a kill between commit and push still resumes (`drive_start.py:116-126`). Offline it is skipped with a warning, and it is labelled a pre-check, not a lock.
- MF3 — applied: union is allowed only on a file of order-free sets, and never on phase marks, the round header or a "latest" value. The "§4 still holds for `screened:` lines inside the ledger" clause is dropped. The proposal is now "no union now".
- SF1 — applied: the graph hash is named as a "latest" value that needs a position-free order key or an in-place file.
- SF2 — applied: a new `rejected` kind, matched on `origin has commits this branch does not`. Only it parks; the other `failed` causes stay observations (`push_points.py:15-18`, `:51`).
- SF3 — applied: the `ls-remote` claim is labelled Inference and stated as narrowing the window; the push rejection stays the guard.
- SF4 — applied: one rule replaces the marker. The adding commit must be in `origin/<defaultBranch>..HEAD`. §1.1 covers squash and merge commits, the unbounded case and the comparison with `headSha`. The finding's "ledger with no marker" case is now out of scope under the new settled framing (no backward compatibility for ledgers on a branch), so no legacy rule is proposed.
- SF5 — applied: §4 cites `repoRoot.ts:13-14` and `.gitattributes:4-6`, and states the managed-block or `doctor` need and the policy change. This is one reason for "no union now". The watcher's untrusted-drivers note was not added: it concerns the run copy's attributes, not the committed template.
- SF6 — applied: a landing-order bullet. After #525; the stale-record test with or after #526's ledger node; the pre-check and the `rejected` park independent.
- SF7 — applied in part: §2 names the origin-ref read (`remote-run.sh:4878-4881`), the progress comment (`:383-386`), the docs engine's own ledger and the re-seed interaction. The full reader list is deferred to fork 01, with this fork's assumption stated.
- SF8 — applied: Supabase's weekly pause is the hazard; Neon's suspend is cold-start latency, labelled Inference.
- SF9 — applied in part: cut §5's closing restatement, the §6 summary bullets and the verdict's first bullet pair, and condensed the method, §6, §7 and §8. The body is still about 4 370 words, because MF1–MF3 and SF4–SF7 added required content.
- NtH1 — applied: 180 ledgers plus the README; 136 MB tracked bytes and 141 MB on disk, both named.
- NtH2 — applied: the schema check is cited to `harness-run-lib.sh:6359`, `:6949`, and the `jq` check to `cli/src/doctor/checks.ts:1677-1687`.
- NtH3 — applied: the memory-note sentence on `init` pruning is removed.
