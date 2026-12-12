# Run state record research — synthesis

**Who reads this:** the maintainer deciding how DevScene holds structured run state, and whether adopters may keep run artifacts off their default branch; and the planning sessions of the branches that follow from it. **It owns:** the merged answer of five forks; one paste-ready text per decision; the resolution of every conflict between the revised forks; where issues #525 and #526 are affected; the cross-fork risks; one list of open questions. **It does not own:** the evidence. Every finding is cited to the fork section that holds it (`02 → §4.3`), and its sources are cited there. Nothing was re-researched, except the code checks named below.

## Decision (2026-12-04)

The maintainer keeps the current state. No `run_state/<branch>.json` record: the screened pairs, the graph hash and every other line stay in the flow-progress ledger. No `mergedArtifacts` setting and no prune PR; removing finished branches' artifacts through a new PR is rejected. Git on the branch stays the store of record. The one part kept for later is a database as a **read model** rebuilt from git, for DevScene Studio, when that work starts (§3, §5.8). Ledger before screen was already decided in #504 → `Ledger creation` ("Decided 2026-12-04: ledger first, so the screen finds its ledger"), so Q13 is closed. The sections below stand as the record of what was weighed; their recommendations and §8's other questions are not taken up.

**Correction to §5.3 (checked 2026-12-04).** The reused-name hazard is mostly guarded before a run starts. `/devscene:branch-prompt` step 4 refuses a name that has a record in the run registry (`plugin/commands/branch-prompt.md:36`). Registry records are kept after a merge: only `create-worktree.sh`'s rollback calls `hr_registry_drop` (`cli/templates/scripts/create-worktree.sh:473`). An issue trigger derives its name through `hr_derive_branch` → `hr_branch_taken_judge` (`cli/templates/scripts/remote-run.sh:4644`). That check refuses a name whose task prompt, story plan, docs checklist or directory is already under the state directory on `origin/<defaultBranch>` (`cli/templates/scripts/lib/harness-run-lib.sh:4075`). What remains is narrower: a hand-written inbox drop, a different machine or a cleared registry. The watcher itself refuses only a live, parked, paused or park-loop record (`autonomous-watcher.sh` → the duplicate test). `create-worktree.sh` refuses a local branch. A fresh cut also fails when the name is still on `origin`, unless the old tip is an ancestor of the new cut. The cut pushes without force (`cli/templates/scripts/create-worktree.sh:560`), so the push is rejected. The watcher then archives the drop as failed before launch (`autonomous-watcher.sh` → `fail_before_launch`, "working-copy creation failed"). After a squash or rebase merge the old tip is not an ancestor, so the launch fails. After a merge-commit merge it is, so the push fast-forwards and the run inherits the ledger. A deleted remote branch is not caught at this point. This repository does not delete branches on merge.

## How this was researched

**Date and route.** One round on **2026-12-04**, on branch `chore_run_state_record_research`, cut from `dev` at `d9a6d914`, under a brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)). Forks 01–04 ran in parallel. Fork 04 started from other tools and did not read 01–03. Fork 05 was added by the maintainer mid-round, after 01–04 were written, and read them. Two framings were added mid-round and are recorded in the brief: fork 05's question, and **no backward compatibility for ledgers already on a branch**, since the run-phases graph work is unreleased (`_brief.md` → *Framing*). Every fork review was **FAIL**. Every fork was revised by its author, who checked each finding against source. Forks 01 and 04 got a separate follow-up edit for the compatibility framing; fork 03 applied it inside its SF4 response, and fork 02's review raised it as SF5. **No fork had a second review.**

| Fork | Review (MF / SF / NtH) | Review checks | Final state (from its Review response) |
|---|---|---|---|
| [`01-state-inventory.md`](01-state-inventory.md) | [FAIL](reviews/01-state-inventory.md) (2 / 8 / 3) | 46 citations, 0 fetches, 14 searches, 7 hard cases | All applied. Writer split narrowed to the appending writers; transition rule withdrawn under the framing |
| [`02-record-shape.md`](02-record-shape.md) | [FAIL](reviews/02-record-shape.md) (2 / 7 / 3) | 41 citations, 0 fetches, 12 searches, 6 hard cases | All applied; SF3 in part. **Shape narrowed:** the graph hash stays in the ledger; the record holds only screened pairs |
| [`03-storage-and-concurrency.md`](03-storage-and-concurrency.md) | [FAIL](reviews/03-storage-and-concurrency.md) (3 / 9 / 3) | 41 citations, 8 fetches, 11 searches, 7 hard cases | All applied; SF7, SF9 in part. Launch check became an ancestor test; union merge dropped |
| [`04-prior-art.md`](04-prior-art.md) | [FAIL](reviews/04-prior-art.md) (2 / 6 / 5) | 6 citations, 17 fetches + 4 `gh api`, 3 searches, 7 hard cases | All applied; NtH4 in part. `cat_sort_uniq` and Changesets corrected |
| [`05-artifacts-off-default-branch.md`](05-artifacts-off-default-branch.md) | [FAIL](reviews/05-artifacts-off-default-branch.md) (2 / 6 / 5) | 46 citations, 9 fetches, 1 web + 14 repository searches, 5 measurements, 11 hard cases | All applied. Prune limited to finished branches |
| This synthesis | see [`reviews/README.md`](reviews/README.md) | | see `## Review response` |

**Limits of the method.**
- **Read, never run.** Every design is unbuilt; no real run exercised a split record, a prune or the ancestor check.
- **Revisions ran in parallel**, so a fork citing another may cite a pre-revision state. §5 names and resolves each case found.
- **No second review**, so the revisions are unchecked.
- **Lengths.** Forks 03, 04 and 05 stay above the brief's 4 000 words after revision; 03 and 04 say why in their Review responses, 05 does not.
- **"Recommended", not "settled".** The brief's framing is settled (no database as the store of record, prose stays Markdown, no backward compatibility, nothing in GraphScene). Everything else here is a recommendation; the paste-ready blocks mark each item still open with its §8 question.

**Code checks for this synthesis.** `commit_screened` commits with `push=False` (`devscene-flow-host/src/devscene_flow_host/host/screen_functions.py:241`), while the rescreen commit pushes (`:258`); this confirms fork 01's unpushed-screen finding. `refresh-branch.sh` merges the default branch into the run branch (`scripts/refresh-branch.sh:2`), which fork 05's MF1 rests on. `feat_setup_screen_progress.md` was added on `dev` by the squash commit `d9a6d914` (`git log --diff-filter=A`), so this repository's own ledgers are inherited by squash, as fork 03 §1.1 assumes. `defaultBranch` is `dev` and `stateDir` is `harness-runs` (`devscene.config.json:4`, `:10`). `harness-runs/task_prompts/` tracks 185 files besides its README. The watcher's prompt placement commits nothing for an identical re-drop (`scripts/autonomous-watcher.sh:5752-5770`), and `create-worktree.sh` cuts a new branch only in its default mode, recreating an existing one with `--existing` (`scripts/create-worktree.sh:13-48`); §5.3 rests on both.

**Three kinds of statement**, as in `docs/paid-team-layer-research.md`: **Documented** (a fork cites a source), **Inference** (this synthesis's own unless attributed; every §5 resolution), **Unverified** (as a fork marked it).

---

## 1. The answer in brief

| Question | Answer (recommended unless marked settled) |
|---|---|
| **A database?** | No, as the store of record (settled by the brief). Git on the branch stays the store. A database fits only as a **read model rebuilt from git** for Studio or analytics, as the docs index already is; if a backend is ever offered, it mirrors the files behind an adapter, never replaces them. No `harness-artifacts-mode` setting. |
| **One file or two?** | **Two, split by lifetime, not by tick versus non-tick.** The Markdown ledger keeps everything that lives for one ledger generation (header, round, `phases:`, `remote-skipped:`, `- graph-hash:`, the marks). A new `<stateDir>/run_state/<branch>.json` holds the one fact that outlives a round: the screened `SAFE` pairs. One file stays a fair fallback (Q1). |
| **Who writes the record?** | `prompt-injection-screen.sh` alone: `verdict` writes on `SAFE`, `plan` reads. No agent and no Python code writes or resets it (Q2). |
| **Concurrency** | One machine: covered. Two machines: **not fully covered** today, and no store fixes it. Narrow it in git: an ancestor pre-check at launch and resume, and a distinct `rejected` push kind that parks. |
| **Reused branch names** | A real hazard (180 merged ledgers on `dev`). Fork 03's history test breaks under merge commits and loops after a fresh write; so does this synthesis's first correction. Decide create versus resume from **how the run was launched**, not from file history (§5.3). |
| **Artifacts off the default branch** | Default unchanged. Opt-in `"mergedArtifacts": "prune"`: a PR on the default branch removes **finished** branches' per-branch files, keeping the cross-branch set. Strip-before-squash and a two-trunk publication are not recommended. |

---

## 2. Record shape

The ledger's non-tick lines mostly share the checklist's lifetime: the round, the seeding provenance and the graph hash belong to one ledger generation (`02 → §1`, `§3 C`). Moving the hash to a branch-scoped record would make a later user-review round park on a graph change that did not happen (`reviews/02 → MF1`; `02 → §3 C`). Only the screened pairs outlive a round; today an agent copies them at every re-seed (`02 → §1`; `01 → §5`). Prior art supports a second, tool-owned structured file beside a human-read one, both in one update (`04 → ## What transfers`, DVC, Changesets, Gerrit), but it splits **by writer**, which would also move the graph hash (§5.7 resolves this).

**Text for an issue**

```markdown
**Recommended (research branch `chore_run_state_record_research`); items still open name their question in the research's §8:**
- **Two files, split by lifetime** (one file stays a fair fallback: Q1). `<stateDir>/flow_progress/<branch>_progress.md` stays Markdown and keeps the header, the round, `phases:`, `remote-skipped:`, `- graph-hash:` and the marks — everything that lives for one ledger generation. `<stateDir>/run_state/<branch>.json` (path: Q3) holds the screened `SAFE` pairs, the one fact that outlives a round.
- **Format.** JSON with `version: 1`, written whole and replaced atomically, refused on an unknown version. `jq` is already a hard prerequisite. The script's own `jq` check plus a fixture test validate it; a JSON Schema under `schemas/` follows when a second reader (a read model) appears (Q4).
- **One writer** (Q2). `prompt-injection-screen.sh verdict` writes on `SAFE` for the task and user-review engines; `plan` reads. No agent and no Python code writes or resets the record. The docs engine records nothing (Q5). A screen that parks has already recorded the files that passed before the park: a contract change, recommended for acceptance. The record is never reset: its pairs are content-addressed (path plus sha256), so an inherited pair only skips bytes already screened `SAFE` (Inference).
- **Commits.** A new `run-state` artifact kind; the `ledger` kind stages both files when a creation or re-seed writes both. The record's commits push.
- **Amends #526.** `record_screened` and `host/screen_record.py` go, so "`record_screened` finds its ledger" no longer holds, and `P0`'s `[x]` either rides on the screen's last record commit (`--artifact run-state --flip P0`) or flips alone: #526 decides. The ledger node still writes `- graph-hash:`.
- **No migration.** In-flight branches restart; the graph work is unreleased.
- **By party.** plugin: `autonomous_pause_and_ledger.md` §1.3–§1.4 (screening record, re-seed, the P0 subject sentence), `prompt_injection_screen.md` step 5, the autonomous plan-writing forks' creation and re-seed text. CLI and templates: `ucl_artifact`, `verdict` and `plan`, `STATE_DIR_ENTRIES` and `run_state/README.md`, the fixed-subject lists, five test suites, the `scripts/` mirrors. devscene-flow-host: delete `host/screen_record.py`, change `host/screen_functions.py` and `task_setup.graph.json`, five test suites. graphscene: nothing.
```

The full path lists are in `02 → ## Proposed decision`.

---

## 3. Storage and concurrency

The store of record stays files on the branch: the one-commit rule is written down, and the project already reversed one out-of-git carrier (planning drafts in the state bundle) because two copies mixed revisions (`03 → §5`, citing `docs/remote-execution.md:215`). Every database-like alternative leaves git or moves to a second ref, and breaks §1.2 or resume from the pushed branch (`03 → §6`). Prior art agrees: databases came in only for shared environments with many writers, secrets in state or service scale; Gerrit moved the other way, from SQL into git (`04 → ## What transfers`, *When a database became worth it*).

One of the maintainer's accepted reasons holds only in part. Non-fast-forward rejection protects `origin`, but nothing stops a cross-machine loser before its first push: on a lost race `push-branch.sh` exits 0 and the flow host records an observation and carries on (`03 → §3`). `remote-run.sh review` run from a machine holds no concurrency group (`03 → §3`, case 3), and a run job and a review job on one branch sit in two Actions groups (`04 → §5`).

**Text for an issue**

```markdown
**Recommended (research branch `chore_run_state_record_research`); items still open name their question in the research's §8:**
- **Store of record: the branch** (settled). Run records are files under `<stateDir>/`, committed with the phase's artifact and pushed. No database as the store of record; no artifacts-mode setting. A database may come later only as a read model rebuilt from committed records, behind a flow-host interface.
- **No `merge=union` now.** Safe only on a file of order-free sets, never on phase marks, the round header or a "latest" value; shipping it needs a managed `.gitattributes` block.
- **Cross-machine gap, narrowed in git (own branch, independent of #525/#526):** an ancestor pre-check at launch and resume (`origin/<branch>` must be an ancestor of the local tip; skipped with a warning offline; a pre-check, not a lock), and a distinct `rejected` push kind, matched on the non-fast-forward refusal, that parks the run (park or stop later pushes: Q7). Other `failed` causes stay observations.
- **Create or resume is decided by the launch, not by file history** (Q6; lands with #526's ledger node). The launcher already knows two facts: whether it cut the branch fresh (`create-worktree.sh` default mode) and whether it committed a new task prompt (the watcher's prompt commit landed rather than returning "identical re-drop"). A fresh cut, or a new prompt on an existing branch, is a **fresh launch**: the ledger node writes a new ledger over whatever the tree holds. Anything else resumes the ledger as it stands. The launcher passes the fact to the driver as a flag; a remote job gets it as a dispatch input. The screened record is never reset (see the record-shape text).
- **By party.** plugin: the ledger contract states the fresh-launch rule. CLI and templates: the watcher's launch gains the pre-check and passes the fresh-launch flag; `remote-run.sh` carries it into the job. devscene-flow-host: the ledger node takes the flag; `host/push_points.py` gains `rejected`; the push node parks on it. graphscene: nothing.
```

---

## 4. Artifacts off the default branch

While a run lives, its artifacts must be on the pushed branch (settled). After the merge, nothing automated reads a merged branch's artifacts (`05 → §1.3`). This repository's default branch holds 35 cross-branch files and 5 717 per-branch ones (`05 → ## Fork verdict`). `lessons.md` is cross-branch but written on the run branch, so any removal targets named per-branch files and never resets `<stateDir>/` (`05 → §1`).

A run can continue on its branch after its PR merged, and `refresh-branch.sh` merges the default branch in; under merge commits, and under squash once a refresh has run, removing a live branch's files on the default branch deletes the run's own task prompt and story index (`reviews/05 → MF1`; `05 → §3.1`). So any removal waits until the branch is **finished**.

| Option | Verdict | Why (fork 05) |
|---|---|---|
| (e1) post-merge prune of finished branches, by PR | **Recommended, opt-in** | Any merge method; no finalize step; no `refs/pull` retention; any forge (§3.1, §3.7) |
| (a) strip before a squash merge | Not now | Rests on `refs/pull/<n>/head` retention, measured (354 of 354) but promised by no GitHub page; squash only; ends review rounds early (§3.2) |
| (b) a separate state ref per branch | No | Breaks the one-commit rule (§3.3; `03 → §6`) |
| (c) a two-trunk publication (`publish-main.sh`) | Do not generalise | Leaves the accumulation on the working trunk and moves only the clean tree to a branch nobody develops on (§2) |
| (d) `linguist-generated` in `.gitattributes` | Document as a one-line opt-in | Hides diffs only (§3.5) |

**Text for an issue**

```markdown
**Recommended (research branch `chore_run_state_record_research`); items still open name their question in the research's §8:**
- **Default unchanged** (whether tree-only cleaning is what adopters want: Q10). An optional top-level key `"mergedArtifacts": "keep" | "prune"` in `schemas/devscene.config.schema.json`, no schema default, absent means `keep`; the config version does not rise.
- **`prune`** removes finished branches' per-branch artifacts from the default branch through a pull request. Finished: `origin` has no head for the branch and no PR from it is open. The cross-branch set (the READMEs, `lessons.md`, `improvement_suggestions.md`, the `docs_catalog` registers and, pending Q12, `docs_catalog/reviews/`) is declared beside `STATE_DIR_LEDGERS` in `cli/src/generators/stateDir.ts`; each `STATE_DIR_ENTRIES` row gains a branch pattern; an unresolved path is kept.
- **Mechanism.** A `prune-merged-artifacts.sh` template (mirrored in `scripts/`) with `--dry-run`; a workflow written only when `prune` and `forge: github`, on push to `defaultBranch` (trigger: Q11), `contents: write` + `pull-requests: write`, `HARNESS_PR_TOKEN` when set, `devscene/prune` excluded from `devscene-control.yml`'s `pull_request` prefilter. `doctor` reports the key and warns when head branches are never deleted.
- **Costs accepted.** History and clone size still grow; only the tree is cleaned. With `GITHUB_TOKEN`, the prune PR runs no CI without `HARNESS_PR_TOKEN` or an approval (token: Q11). The repository setting "Allow GitHub Actions to create and approve pull requests" must be on. The improvement-observation and clarification-digest folds happen before the prune PR merges or read history.
- **Not shipped:** strip-before-squash, a per-branch state ref, a generalised two-trunk publication. `linguist-generated` is documented as an opt-in.
```

---

## 5. How the answers fit together

### 5.1 What the record holds — fork 01 vs fork 02

Fork 01 lists identity, round, the `phases.*` snapshot, `remote-skipped`, the graph hash and the screened pairs (`01 → §5`). Fork 02's revision keeps only the screened pairs, because everything else is round-scoped (`02 → §1`). **Resolution: fork 02.** Its split was reviewed and corrected on exactly this point (`reviews/02 → MF1`), and it answers fork 01's open question "does the re-seed keep or rewrite the graph hash?": it rewrites it, with the ledger.

### 5.2 Who owns the record — fork 01 vs fork 02

Fork 01 put the reader in `devscene-flow-host/records/` with Python writers (`01 → ## Proposed decision`). Fork 02 makes the screen script the sole writer and reader, so no two languages rewrite one file (`02 → §4.3`; `reviews/02 → SF2`). **Resolution: fork 02 as the recommendation, held open** (§8, Q2). A flow-host command the agent paths call is the alternative; both keep one writer. Because the record is never reset (§2's text), no Python stale-record handling touches it, which keeps §2 and §3 consistent.

### 5.3 Inherited ledgers — fork 03's test replaced

Fork 03 calls a record the branch's own when the commit that **added** its path is in `origin/<defaultBranch>..HEAD` (`03 → §1.1`). Two cases break it (**Inference, unrun**; the second confirmed by `reviews/README.md`):
- **Continue after merge, under merge commits** (`05 → §4`; `reviews/05 → SF4`). The branch's own ledger was added on the branch; the merge makes that commit reachable from `origin/<defaultBranch>`, so the branch's own ledger reads as inherited.
- **After a fresh write over an inherited ledger.** Fork 03's create path writes over the stale ledger (`03 → §1.1`, last bullet). That is a modification, so the path's adding commit stays the old branch's, and every later drive reads the ledger as stale again and re-creates it.

The first draft of this synthesis replaced it with "inherited when last changed before the current task prompt was". Its review broke that too (`reviews/README.md → MF2`): an identical re-drop commits no prompt (`autonomous-watcher.sh:5752-5770`), so under merge commits the old ledger reads as own; and a `rescreened-input` commit after a screen park changes the prompt, so a later drive reads the run's own ledger as inherited and resets `P0`.

**Proposed rule (Inference, unrun): decide create versus resume from the launch, not from history.** Every rule derived from file history has to guess what the launcher already knows. The watcher knows whether `create-worktree.sh` cut the branch fresh (default mode) or recreated an existing one (`--existing`), and whether its prompt commit landed or returned "identical re-drop". So:
- **Fresh cut** (any prompt, identical or not): fresh launch. The ledger node writes a new ledger over whatever the tree inherited. Covers a reused name under both merge methods, including an identical re-drop.
- **Existing branch, new prompt committed**: fresh launch. A follow-up run on a merged branch with new work starts a new ledger.
- **Existing branch, no new prompt** (resume, watchdog restart, a continued remote job, a user-review round, an identical re-drop onto a live branch): resume the ledger as it stands. Covers a branch continuing after its merge, and the `rescreened-input` path, since no launch happens there.

The flag travels from the watcher to the driver, and to a remote job as a dispatch input. It needs no stored marker and no history walk. The screened record needs no rule: it is never reset, and an inherited pair only matches bytes already screened `SAFE` (§2's text). Under `mergedArtifacts: prune`, inherited ledgers also leave the tree once their branch is finished. Open: whether an identical re-drop onto a live, finished branch should resume (and end at Done) or start fresh (§8, Q6).

### 5.4 Fate after merge — fork 03 vs fork 05

Fork 03 keeps records on `dev` forever, partly as the read model's input (`03 → §1.1`). Fork 05 offers a prune. **Resolution: both.** `keep` is the default; under `prune`, "never pruned" becomes "kept in history", and a later read model indexes history rather than the tree (`05 → ## Dependencies on other forks`).

### 5.5 Pushing the screen commits — fork 01

`commit_screened` does not push (code check above), so a remote job cut before a later push loses the screened lines, and the next job re-screens and can miss a graph-change park (`01 → §3`, item 5). Fork 02 defers the push to fork 01 and states its cost (`02 → §4.4`). **Resolution:** the record's commits push (written into §2's text), and the graph-hash commit's push is settled with #526, which already moves its writer.

### 5.6 Landing order

Forks 01, 02 and 03 agree on **after #525** (`01`, `02`, `03 → ## Proposed decision`). Fork 02 puts the record in its own small branch before #526; fork 01 allows landing with #526. **Resolution:** #525 → `chore_run_state_record` → #526 (which takes the fresh-launch rule of §5.3, the `P0` mark and the graph-hash push). The concurrency pre-check and `rejected` park are independent and can land any time. `mergedArtifacts` is independent of all of them.

### 5.7 Split by lifetime or by writer — fork 02 vs fork 04

Fork 04's prior art splits by writer and write pattern, and its inference puts both `screened:` and `graph-hash` in the script-owned file (`04 → ## What transfers`, *One file or several*). Fork 02 keeps the hash in the ledger because it lives one ledger generation (`02 → §3 C`). **Resolution: fork 02.** Fork 04 did not read the ledger's re-seed rule, and a branch-scoped hash makes a later round park on a false graph change (`reviews/02 → MF1`). The cost is that the ledger keeps one Python writer (`write_graph_hash`) beside the agents, so the split is not clean by writer; fork 04's evidence is still met where it matters, since the record that outlives the round has one writer.

### 5.8 A schema now or later — fork 02 vs fork 03

Fork 03 asks for a version field and a JSON Schema under `schemas/` so a read model can refuse or migrate (`03 → §7`, guarantee 2). Fork 02 validates with the script's `jq` check and a fixture, and adds a schema file with the first second reader (`02 → §4.2`). **Resolution: fork 02 now, fork 03 when the read model is built.** The `version` key both ask for lands now; the read model is the second reader that triggers the schema (Q4).

---

## 6. Findings against #525 and #526 as written

- **#526 → Done by `feat_setup_screen`: "The screened record lives in the ledger."** Changed by §2: it moves to `run_state/<branch>.json`, and `record_screened` / `append_screened_line` go (`02 → §4.3`).
- **#526 → Decided: "Ledger first … `record_screened` finds its ledger."** "`record_screened` finds its ledger" is a consequence, and it no longer holds (`02 → ## Proposed decision`). Ledger first stands on its own reason: nothing taken from the task prompt is written before the screen. #526 set screen first aside because it needed a record `plan` can read before the ledger exists and a node writing the results in afterwards; the new record removes both (`02 → §4.3`). So screen first becomes viable again, but nothing argues for switching: the order is the #526 planner's call, with both now open (fork 01's question, `01 → ## Open questions`).
- **#526 → Leads: "`P0`'s mark."** The lead rests on `record_screened` keeping an existing mark. With `record_screened` gone and `commit_screened` no longer a `ledger-flip --entry P0` commit, `P0`'s `[x]` either rides on the screen's last record commit (`--artifact run-state --flip P0`) or flips alone (`02 → §4.4`). #526 decides.
- **#525 → Leads: the ledger's `## Run mode` block keeps `phases:`, `remote-skipped:` and `- graph-hash:`.** Consistent with §2; the heading rename #525 weighs is a cost to every option equally (`02 → §3 A`).
- **#526 → Leads: "The gate's place … 'no line recorded: record and commit' path may then go."** The no-compatibility framing removes only its *legacy* reason. The user-review re-seed drops the hash (`autonomous_pause_and_ledger.md:210-216`), so a re-seeded ledger still needs "no line recorded: record and commit" until that engine's own ledger node writes the hash (`02 → §5`). #526 keeps the path or moves it; it must not delete it.

---

## 7. Cross-fork risks

- **`verdict` as the writer is unexercised** (`02 → ## Fork verdict`: medium confidence). A screen that parks now leaves earlier `SAFE` pairs recorded; a resume must not re-screen them.
- **The §5.3 rule is a synthesis inference**, written after two history-derived rules failed review. It has been walked on paper only. Its weak point is the flag's transport: a relaunch path that forgets to pass "resume" would overwrite a live ledger, so every launch site (watcher, `remote-run.sh`, the resume and watchdog paths) must state the flag explicitly.
- **Ancestor pre-check offline** is skipped with a warning (`03 → §3`), so the cross-machine gap stays open for offline launches.
- **Prune PR without CI** (`05 → ## Proposed decision`): an adopter with required checks and no `HARNESS_PR_TOKEN` must approve each prune by hand, or never gets one.
- **A restored branch after a prune, under merge commits** (`05 → §3.6`): `refresh-branch.sh` would delete its own files. Fork 05 asks whether to document or refuse it.
- **Parallel-revision drift.** Fork 03's dependencies still describe fork 02 as "one or more files"; fork 05's cite fork 02's narrowed record correctly. No other stale cross-reference was found.

---

## 8. Open questions for the maintainer

1. **Two files or one?** Is a new file worth it for one fact (no agent copy at re-seed, one screening owner, one fewer ledger writer), or keep the pairs in the ledger (`02 → ## Open questions`; option A stays fair)?
2. **Record writer:** `prompt-injection-screen.sh verdict` (recommended), or a flow-host command the agent paths call?
3. **Path:** `<stateDir>/run_state/<branch>.json`, or a file inside `flow_progress/`?
4. **Schema file:** with the read model (recommended, §5.8), or now?
5. **Docs engine:** keep recording nothing, or record its checklist pairs (each tick changes the hash)?
6. **Fresh-launch rule (§5.3):** take it? Does an identical re-drop onto a live, finished branch resume (and end at Done) or start fresh?
7. **Lost push race:** the ancestor pre-check refuses a diverged tip, or parks naming both tips? A `rejected` push parks, or only stops later pushes?
8. **One Actions group** for a run job and a review job on the same branch, or rely on non-fast-forward rejection (`04 → §5`)?
9. **The UNSAFE record:** stays machine-local, or joins the committed record (`01 → §3`, item 1)? Today a fresh clone or an expired bundle loses it.
10. **`mergedArtifacts`:** do adopters object to the tree, or to history and clone size? (e1) fixes the tree only.
11. **Prune PR:** trigger on push to the default branch or on `delete` of a run branch (which `devscene-control.yml` already receives)? Rely on `HARNESS_PR_TOKEN`, or accept approval-required CI runs?
12. **`docs_catalog/reviews/<slug>/`:** cross-branch, or pruned?
13. **Screen first or ledger first** in #526, now that the record removes the reasons screen first was set aside (§6)?
14. **Owed real-run checks:** a user-review round ≥ 2 that re-screens nothing it already passed, with no carry step; a reused branch name launching fresh; a flagged prompt resumed after an edit and an answer, keeping its ledger; a prune PR on a repository with required checks; the number of ledger-touching commits an unsquashed run makes (`01 → ## Open questions`).

Closed or moot: fork 01's "is the `phases` snapshot still needed after #525?" belongs to #525's own planning, which owns the block; fork 05's `refs/pull` retention question is moot while strip-before-squash is not shipped.

---

## 9. Verdict

The maintainer's two-file instinct holds, but the line falls by **lifetime**, not by tick versus non-tick: almost every non-tick line belongs to one ledger generation, and only the screened pairs outlive a round. So the new record is small — one JSON list written by one script — and the ledger stays the round's Markdown checklist; keeping the pairs in the ledger remains a fair fallback. Reused branch names are best handled by passing the launch kind from the watcher, since two history-derived rules failed review. Git on the branch stays the store of record; the evidence for that is stronger than the original reasons, with one correction: two machines on one branch are not fully serialised today, and the fix is two small git-side checks, not a database. For adopters who do not want artifacts on their default branch, an opt-in prune of finished branches works under any merge method, at the cost of history still growing. Confidence is high on the repository facts and the rejected alternatives, and medium on the three unexercised mechanisms: `verdict` as writer, the fresh-launch rule and the prune workflow.

## Review response

- **MF1:** applied. Every block now opens "Recommended … items still open name their question"; each open item carries its §8 number; only the brief's framing is called settled, and the method section says so.
- **MF2:** applied. Both history rules are recorded as failed in §5.3, which now proposes deciding create versus resume from the launch kind the watcher already knows; the `rescreened-input` path and the identical re-drop are walked there. "Ancestor including itself" no longer arises.
- **MF3:** applied. §6's gate bullet now says the user-review re-seed still needs the path until that engine's ledger node writes the hash (`02 → §5`).
- **MF4:** applied. The record is never reset, since its pairs are content-addressed (Inference, stated in §2's text); the stale-ledger handling touches only the ledger, and §2, §3 and §5.2 now agree.
- **SF1:** applied. Q1 (one file or two), Q4 (schema; resolved in §5.8), Q9 (UNSAFE record), commit counts under Q14, and the token under Q11 were added; the `phases` snapshot and `refs/pull` retention are closed with reasons.
- **SF2:** applied. §6 states #526's own reason for Ledger first, that the record removes both reasons against screen first, and lists the choice as Q13.
- **SF3:** applied. A §6 bullet hands `P0`'s mark to #526, and §2's text names both routes.
- **SF4:** applied. §2 now says prior art splits by writer; §5.7 resolves it against fork 02's lifetime argument.
- **SF5:** applied. §3's block states the fresh-launch rule inline, marks it Q6 and lands it with #526, as §5.6 does.
- **SF6:** applied. Fork 05's row gives 1 web + 14 repository searches and 5 measurements.
- **NtH1:** applied. The follow-up-edit and length sentences are corrected.
- **NtH2:** applied. "185 files besides its README".
- **NtH3:** applied. "Fork 01 lists".
- **NtH4:** applied. "Fork 02 defers the push to fork 01".
- **NtH5:** applied. Row (c) reworded.
- **NtH6:** applied. "and under squash once a refresh has run".
- **NtH7:** applied. "creation and re-seed text".
- **NtH8:** applied. The Actions PR setting is under "Costs accepted".
- **Not re-reviewed.** The fresh-launch rule is new in this revision and has had no review.
