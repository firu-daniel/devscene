# Run state record research — How other tools keep run state next to code

**Who reads this:** whoever writes the synthesis over forks 01–04, and the maintainer weighing a one-file or two-file run record against what other tools do. **It owns:** where code-review tools, infrastructure-as-code tools, release and pipeline tools, workflow engines, CI systems, Jujutsu and agent harnesses keep run or workflow state; its format, how it is versioned with the code, how concurrent writers are handled, what went wrong; and what of that transfers to a per-branch, git-committed run record. **It does not own:** an inventory of DevScene's own ledger lines (fork 01), the recommended shape and file names (fork 02), the storage and concurrency analysis for DevScene (fork 03), or any decision.

## How this was researched

**Date and route.** Written on 2026-12-04 on branch `chore_run_state_record_research`, without reading forks 01–03. Every web source was retrieved on **2026-12-04**. Route: the brief; `plugin/instructions/autonomous_pause_and_ledger.md` → `## 1. Flow-progress ledger` for the baseline; then each tool's primary docs. Where a docs page was a rendered single-page app or moved, I read the source on GitHub with `gh api` (`changesets/changesets` `docs/guide/*.md`, cited as `cs/<file>`; the `google/git-appraise` commit list). `docs/run-phases-graph-research/06-prior-art.md` was read for shape only.

**Sources (URLs).**
Gerrit: https://gerrit-review.googlesource.com/Documentation/note-db.html, https://gerrit.googlesource.com/gerrit/+/5726c97909c417032f12620ab17aac11cc55db3f/Documentation/dev-note-db.txt, https://gerrit.googlesource.com/homepage/+show/md-pages/docs/Notedb.md, https://gerrit-review.googlesource.com/Documentation/pgm-reindex.html.
git-bug: https://github.com/git-bug/git-bug/blob/master/doc/design/data-model.md, https://github.com/git-bug/git-bug/blob/master/doc/design/architecture.md.
git-appraise: https://github.com/google/git-appraise; git notes: https://git-scm.com/docs/git-notes.
Terraform: https://developer.hashicorp.com/terraform/language/state, …/state/locking, …/state/sensitive-data. OpenTofu: https://opentofu.org/docs/language/state/encryption/.
Pulumi: https://www.pulumi.com/docs/iac/concepts/state-and-backends/, https://www.pulumi.com/docs/iac/operations/stack-management/using-a-diy-backend/.
Changesets: `cs/why.md`, `cs/technical-decisions.md`, `cs/cli.md`, `cs/prereleases.md` (https://github.com/changesets/changesets/tree/main/docs/guide).
DVC: https://doc.dvc.org/user-guide/project-structure/dvcyaml-files, https://doc.dvc.org/user-guide/how-to/resolve-merge-conflicts, https://doc.dvc.org/command-reference/repro, https://doc.dvc.org/start/data-pipelines/data-pipelines.
LangGraph: https://docs.langchain.com/oss/python/langgraph/persistence, https://docs.langchain.com/oss/python/langgraph/checkpointers.
Temporal: https://docs.temporal.io/workflow-execution/event, https://docs.temporal.io/workflow-execution/continue-as-new.
GitHub Actions: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts, https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching, https://docs.github.com/en/organizations/managing-organization-settings/configuring-the-retention-period-for-github-actions-artifacts-and-logs-in-your-organization, https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax (`concurrency`).
Jujutsu: https://docs.jj-vcs.dev/latest/technical/concurrency/, https://docs.jj-vcs.dev/latest/operation-log/.
Agent harnesses: https://docs.openhands.dev/sdk/guides/convo-persistence, https://swe-agent.com/latest/usage/trajectories/, https://aider.chat/docs/git.html, https://aider.chat/docs/config/options.html, https://code.claude.com/docs/en/agent-sdk/sessions, https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/track-copilot-sessions.

**Three kinds of statement.** **Documented**: a source above states it; quotes are verbatim. **Inference**: my own conclusion. **Unverified**: no source checked states it, sources disagree, or only a secondary source says it. An unlabelled sentence that names its source is Documented.

**Searches that found nothing usable.** No primary doc for: git notes being left out of the default fetch and push refspecs (the `git-notes` page does not say; I state it as Unverified below); Pulumi guidance on committing a `file://` backend to git; OpenHands handling two writers on one conversation directory; Changesets stating in its docs that `version` deletes the consumed files (only implied, below); GitHub Copilot's coding agent keeping a progress checklist in the PR body (only a GitHub blog post says so, and the current docs page I read does not). No tool found keeps a per-branch run record committed on the branch itself as DevScene does; the nearest are Changesets' `pre.json` and DVC's `dvc.lock`.

---

## 0. The baseline, in one paragraph

DevScene's ledger is `<state_dir>/flow_progress/<branch>_progress.md`, "**Committed & pushed** — it is the authoritative durable resume state" (`plugin/instructions/autonomous_pause_and_ledger.md:40-41`). A phase entry's flip "lands **in** the commit that makes the phase's last artifact durable" (`:51-53`). Beside the checkboxes it carries non-tick lines that scripts read by exact text: `  - screened: <repo-relative path> sha256=<64 lowercase hex>` under `P0` / `R0`, whose "form is a wire" (`:115-118`), and `- graph-hash: sha256:<64 lowercase hex>`, written only by the run driver (`:211-216`). A user-review re-seed copies "every `screened:` line of the ledger being replaced" into the new ledger (`:285-288`). That is the shape the tools below are compared against.

---

## 1. Review and issue data moved into git: Gerrit NoteDb, git-bug, git-appraise

### 1.1 Gerrit NoteDb

- **Where and what.** "NoteDb is the storage backend for code review metadata." Patch sets are commits under per-change refs; change metadata lives on a meta ref per change (the page's example: `refs/changes/70/98070/meta`). Votes and general comments are recorded **in commit messages** on the meta branch; inline comments sit in a notes map "the key is the commit SHA-1 of the patchset that the comment refers to", with JSON values (note-db.html).
- **Why it moved off SQL.** NoteDb "replaced the traditional SQL backend for change, account and group metadata"; the advantages listed are Simplicity, Consistency ("Replication and backups can use a snapshot of the Git repository refs"), Auditability ("Rather than storing mutable rows in a database, modifications to changes are stored as a sequence of Git commits"), Extensibility and New features ("simple federation between Gerrit servers, as well as offline code review") (note-db.html). The design note states the goal: "to read code review metadata from the same set of repositories that store the data", which "allows for improved atomicity, consistency of replication" (Notedb.md).
- **Concurrent writers.** Updates "are retried with exponential backoff, plus some random jitter" on contention, and with `noteDb.changes.fuseUpdates=true`, "Code and meta updates within a single repository are fused into a single atomic BatchRefUpdate, so they either all succeed or all fail"; "This mode is only possible on a backend that supports atomic ref updates", which excludes the default file backend (dev-note-db.txt). A secondary source summarising a different revision of that file says git's only atomic primitive is compare-and-swap, so "concurrent writes carry a higher risk of exceptions" than under the SQL store — **Unverified** (I did not read that revision myself).
- **What went wrong.** Migration was heavy: online migration is "Much slower than offline; uses only a single thread, to leave resources available for serving traffic", and "data needs to be written to both ReviewDb and NoteDb" (note-db.html → Migration); with dual writes on, "resulting in effectively double the time for write operations" (dev-note-db.txt); "any upgrade from Gerrit 2.x to 3.x must go through 2.16" (note-db.html). Reads across many changes were the known weak spot: for a 100-change search, "sequentially reading the DAG for each of those might take a while" (Notedb.md). Gerrit answers queries from a **secondary index** that `reindex` "Rebuilds" from the repositories (pgm-reindex.html).

**Inference.** Gerrit is the strongest precedent for the maintainer's settled framing. It went from a SQL store to git precisely to get atomicity *with the code* (the fused code-plus-meta update is DevScene's work-and-tick-in-one-commit rule at ref level), and it kept a database-like component only as a rebuildable index for queries.

### 1.2 git-bug

- **Where and what.** Each batch of edits is an `OperationPack`: "We store this pack in git as a git `Blob`", "a string containing a JSON array of operations"; "Each time we add more `Operation`s to our bug, we add a new `Commit`", exposed "under `refs/<namespace>/<id>`" (data-model.md). The record is **append-only**: new operations never rewrite old ones.
- **Concurrent writers.** Wall-clock time is display-only; ordering uses Lamport clocks. Divergent histories get "the equivalent of a merge commit"; truly concurrent operations are ordered by "the lexicographic order of the `OperationPack`'s identifier" (data-model.md).
- **Read side.** A `cache` package gives "efficient querying, filtering, sorting"; `OpenDefault` composes "the storage, clocks and SQLite index in `.git/git-bug`" (architecture.md). Whether the index is fully rebuildable from refs is not stated there — **Unverified**, though it holds no data the refs lack by the design note's own description (**Inference**).

### 1.3 git-appraise

- **Where and what.** "The code review data is stored in git-notes", one ref per record type under `refs/notes/devtools` (`reviews`, `ci`, `analyses`, `discuss`). "Each item stored is written as a single line of JSON, and is written with at most one such item per line" (README).
- **Concurrent writers.** The one-record-per-line layout exists so notes merge with `cat_sort_uniq` (README), which "sorts the resulting lines, and removes duplicate lines" (git-notes). For conflicting review requests "the latest by timestamp" wins (README).
- **What went wrong.** The last commit on `google/git-appraise` is dated 2023-08-12 (`gh api repos/google/git-appraise/commits`). Notes also need explicit configuration to follow rewrites: `notes.rewriteRef` "Does not have a default value; you must configure this variable to enable note rewriting" (git-notes). That notes refs are not fetched or pushed by a default clone is **Unverified** from a primary source but widely reported.

**Inference.** Custom refs and notes keep state out of the working tree and out of the PR diff. That is the opposite of what DevScene wants (the ledger tick is reviewed in the PR diff and lands in the work commit), and each adds a ref the clone, push and rebase paths must carry by hand. What transfers from git-bug and git-appraise is not the ref but the **line discipline**: one record per line, append-only. The union merge does not come with it, though. `cat_sort_uniq` is a `git notes merge` strategy (git-notes → NOTES MERGE STRATEGIES); it does not govern a tracked file. A three-way merge of two branches that each append a line at the same place in a tracked file conflicts by default; a union needs a merge driver declared in `.gitattributes` (git's built-in `merge=union`, or a custom driver as DVC ships for `.dvc` files, §3.2). This repository declares none (`grep -rn 'merge=' .gitattributes cli/templates/` finds no driver), and a driver would have to reach every adopter's clone and the Actions runner.

---

## 2. Infrastructure state: Terraform, OpenTofu, Pulumi

### 2.1 Terraform and OpenTofu

- **Where and what.** "By default, Terraform stores each workspace's state in a local file named `terraform.tfstate`", "as a JSON text file"; "Do not directly edit this file" (state). Terraform keeps "a backup of the previous state in `terraform.tfstate.backup`" (state). **Inference:** the file is therefore a snapshot rewritten on each write, not a log.
- **Why it is not committed.** "Avoid storing your state in a version control system" that "does not support Terraform state locking and secure access control", because doing so "can result in data loss or exposure of secrets stored in the state file" (state). Local state is "a plaintext file, which includes any secret values you defined in your configuration" (sensitive-data). OpenTofu answers the secret half with encryption "of state and plan files at rest, both for local storage and when using a backend", and notes it "does not and cannot protect the sensitive values in the state file from the person running the `tofu` command" (opentofu encryption).
- **Concurrent writers.** "Terraform will lock your state for all operations that could write state"; if locking fails, "Terraform does not continue". `force-unlock` "should only be used to unlock your own lock"; unlocking while another holds the lock "could cause multiple writers" (locking).

**Inference.** Terraform's two reasons for keeping state out of git are secrets and lost updates. Neither bites DevScene's run record as described in §0: it holds repo paths, hashes and phase ids, not credentials, and git push already rejects a non-fast-forward, which is the compare-and-swap Terraform's lock emulates on backends that have none. The reason a remote backend became worth it for Terraform — many people applying to one shared environment from many machines — has no counterpart in one writer per branch.

### 2.2 Pulumi

- **Where and what.** State is "a transactional snapshot called a _checkpoint_", human-readable JSON whose exact format is undocumented; DIY backends keep history in `.pulumi/history/` (state-and-backends). Backends are Pulumi Cloud or DIY: S3, Azure Blob, GCS, PostgreSQL, the local filesystem.
- **Concurrent writers.** "A basic file-based locking system is enabled by default for all DIY backends", with lock files in `locks/` while an operation runs (using-a-diy-backend). Older material gated it behind `PULUMI_SELF_MANAGED_STATE_LOCKING=1` — **Unverified** whether that flag still matters.
- **What went wrong.** Pulumi Cloud "provides a transactional API that offers stronger guarantees than blob storage protocols" (using-a-diy-backend); DIY backends "cannot transparently recover from certain kinds of partial failures" "because they are fundamentally limited by the non-transactional protocols of blob storage" (state-and-backends). Moving between backends needs a dedicated `pulumi stack migrate` that copies "the latest checkpoint and the configuration" and re-encrypts secrets (state-and-backends).

**Inference.** Pulumi shows the cost of offering several backends: a migration command, a lock scheme per backend, and per-backend failure modes. That matches the brief's settled reason against a `file | DB | DB+file` mode setting.

---

## 3. Files committed with the code: Changesets and DVC

### 3.1 Changesets

- **Where and what.** One file per change: `.changeset/UNIQUE_ID.md`, "a Markdown file with YAML frontmatter. The contents of the Markdown is the change summary … and the YAML frontmatter describes the packages that have changed and their respective semver bump types" (`cs/why.md`). The unique name means two branches adding changesets never touch the same file (**Inference**; the docs give the layout, not this reason).
- **Why files.** "so the changeset descriptions are editable after creation", and "we are unopinionated about your git workflows, with squashing and modifying commits being completely safe" (`cs/technical-decisions.md`); intent "is stored in dedicated Markdown files committed alongside your code … preserved regardless of how your git history is squashed or rewritten" (same).
- **Lifecycle.** `version` "takes changesets that have been made and updates versions" (`cs/cli.md`); in prerelease mode "after versioning, the changesets are not deleted, instead they are moved to the `.changeset/pre` folder" (`cs/prereleases.md`), which implies normal mode deletes them — the deletion itself is **Unverified** from the docs.
- **The mode-state file.** Prerelease mode writes "a `pre.json` file in the `.changeset` folder that stores the current prerelease state", a typed JSON record (`PreState`) beside the Markdown files; users edit its `"tag"` by hand; `pre exit` "will set an intent to exit prerelease mode in the `pre.json` file but it won't do any actual versioning" (`cs/prereleases.md`).
- **Merging a prerelease branch back.** Under "Prerelease mode on a separate branch", the docs say "Make sure to revert the changes you made before merging back into the default branch", and the changes listed are configuration: set `baseBranch` back and remove the CI configuration for the prerelease branch; step 3 is "run the `pre exit` command, commit, and merge the changes back into the default branch" (`cs/prereleases.md:122-130`). So `pre.json` itself is merged, carrying its exit intent, not reverted. The page's opening warning, "Prereleases are very complicated! Using them requires a thorough understanding of all parts of npm publishes" (`cs/prereleases.md:4`), is about prereleases and npm publishing in general, not about the file.

**Inference.** Changesets is the closest shape to the maintainer's lead: **human prose in Markdown, machine state in one small JSON file, both committed beside each other**. The docs show no failure story tied to that split. The one lifecycle lesson is that the mode file reaches the default branch through an explicit closing command (`pre exit`) rather than being left as it was mid-mode — a per-branch DevScene record likewise needs a defined final state before merge.

### 3.2 DVC

- **Where and what.** `dvc.yaml` is the human-written pipeline; "DVC will maintain a dvc.lock file for each dvc.yaml"; "DVC will create and update them for you"; "Avoid editing these files"; stages are "listed again in dvc.lock, in order to know if their definitions change in dvc.yaml", each dependency and output with its hash (dvcyaml-files). `dvc.lock` is "file to record pipeline state" (repro), committed with `git add dvc.lock && git commit` (data-pipelines).
- **Rewritten, not appended.** `repro` reports "Updating lock file 'dvc.lock'" on later runs (repro).
- **Merge conflicts.** "There's no need to resolve lock file merge conflicts manually. … You can safely remove this file. … After merging dvc.yaml, you can reproduce a clean dvc.lock with dvc repro" (resolve-merge-conflicts). For `.dvc` files DVC ships a git merge driver (`merge.dvc.driver`, `*.dvc merge=dvc`) (same).

**Inference.** DVC splits by **writer**: the person owns `dvc.yaml`, the tool owns `dvc.lock`, and the lock records hashes of the inputs it ran on — the same job as DevScene's `screened: … sha256=` lines and `graph-hash`. DVC can tell users to delete a conflicted lock because the lock is **regenerable** by re-running. Whether a DevScene record is regenerable decides whether its conflicts can be handled the same way: a screening record can be rebuilt only by re-screening (an agent dispatch), and a graph hash only by the driver recomputing it.

---

## 4. Workflow engines: LangGraph and Temporal

### 4.1 LangGraph

- **Where and what.** "Checkpointers persist a thread's graph state as checkpoints", keyed by `thread_id` (persistence). `get_state_history` returns a thread's checkpoints "ordered chronologically with the most recent checkpoint" first; pending writes of nodes that succeeded in a failed super-step are kept so "you don't re-run the successful nodes" (checkpointers). The serializer `JsonPlusSerializer` "uses ormsgpack and JSON under the hood", with an optional pickle fallback and an `EncryptedSerializer` (checkpointers).
- **Backends.** `langgraph-checkpoint-sqlite` is "Ideal for experimentation and local workflows"; `langgraph-checkpoint-postgres` is "used in LangSmith" and recommended for production, as are MongoDB and Cosmos DB (checkpointers).
- **What went wrong.** Long threads "can produce significant storage growth over time"; the remedy, `DeltaChannel`, is beta, and pruning "must not delete write rows that a surviving checkpoint's delta channels depend on" (checkpointers).

### 4.2 Temporal

- **Where and what.** Event history is "An append-only log of Events", "durably persisted by the Temporal Service" (event).
- **What went wrong.** A workflow is terminated when history "exceeds 51,200 Events", with a warning "after 10,240 Events" (event). Continue-As-New lets you "checkpoint your Workflow's state and start a fresh Workflow"; the new run "has the same Workflow Id, but a different Run Id, and starts its own Event History"; the carried state "is passed in as arguments" (continue-as-new).

**Inference.** Both engines keep their state outside git because their writers are many concurrent threads or workflows on a service, at a write rate per step that would swamp a repository. The database became worth it at **multi-tenant service scale**, which a per-branch DevScene run is not. Temporal's Continue-As-New is a direct model for DevScene's user-review re-seed: a new history per round, with only the state the author chooses carried forward as an explicit argument — which is what copying `screened:` lines into the new ledger already does (`autonomous_pause_and_ledger.md:285-288`).

---

## 5. CI run state: GitHub Actions

- **Artifacts.** "An artifact is a file or collection of files produced during a workflow run"; artifacts and caches "cannot be used interchangeably"; deleting a run deletes its artifacts (workflow-artifacts). Artifacts and logs are "retained for 90 days" by default, configurable 1–90 days for public and 1–400 for private repositories (retention).
- **Caches.** "GitHub will remove any cache entries that have not been accessed in over 7 days"; 10 GB per repository by default; runs "can restore caches created in either the current branch or the default branch"; "You cannot change the contents of an existing cache" (dependency-caching).
- **Concurrency.** "there can be at most one running job or workflow in a concurrency group at any time"; by default (`queue: single`) a new queued run cancels "any existing `pending` job or workflow in the same concurrency group"; `queue: max` lets "Up to 100 jobs or workflow runs" wait, and cannot be combined with `cancel-in-progress: true`, which also cancels the running one (workflow-syntax).
- **DevScene's baseline.** The templates already key on the branch, with two groups per branch: `group: harness-run-${{ inputs.branch }}` (`cli/templates/github/workflows/devscene-run.yml:612-613`) and `group: harness-review-${{ inputs.branch }}` (`:1226-1227`); `devscene-control.yml:275-276` puts review events in `harness-review-<head.ref>`; `devscene-resume.yml:123-124` uses one global `harness-resume`.

**Inference.** Actions' own run state expires (90 days, 7 days) and is keyed by run, not by branch history. It is a transport between jobs, never a store of record for something resumed weeks later from a pushed branch. Its concurrency group does not serialise a run job against a review job on the same branch, because they sit in different groups; a per-branch record those two job kinds both write is serialised either by one group per branch or by git's non-fast-forward rejection on push. The default pending-cancel also means a queued second launch is dropped, not deferred, unless `queue: max` is set.

---

## 6. Jujutsu's operation log

- **What.** "Jujutsu records each operation that modifies the repo in the 'operation log'"; "Each operation object contains a snapshot of how the repo looked at the end of the operation", and points to its parent operation(s) (operation-log). `jj undo`, `jj op revert` and `jj op restore` work from it (same).
- **Concurrent writers, without locks.** A command loads the repo at the latest operation and records its own operation as a child; it "cannot fail to commit". Divergent heads are three-way merged and **conflicts are stored, not raised**: a bookmark moved two ways is recorded as "moved from A to B or C". Operations are "stored in content-addressed storage just like Git commits are"; "Writing the new file is what makes the operation visible" (concurrency).
- **What went wrong.** With the git backend, which is not fully lock-free, corruption is possible, recovered with `jj debug reindex` (concurrency, paraphrased). For two computers: "concurrent modification of a repository from different computers might conceivably lose some bookmark pointers", though "unlike in pure Git, losing a bookmark pointer does not lead to losing commits"; "such use of Jujutsu is not currently thoroughly tested, especially in the context of colocated repositories" (concurrency).

**Inference.** jj shows a snapshot-per-operation log can stay simple when each snapshot is immutable and content-addressed and only a head pointer moves. DevScene already has that structure in git: each commit snapshots the ledger, and the branch ref is the head. A run record therefore does not need its own history inside the file; `git log -p` over it is the operation log.

---

## 7. Agent harnesses that resume from files

| Harness | Where | Format | Versioned with code | Resume |
|---|---|---|---|---|
| OpenHands SDK | `workspace/conversations/<id>/` | `base_state.json` (overwritten) + `events/event-NNNNN-<id>.json` (one file per event, appended) | No | Same `conversation_id` and `persistence_dir` |
| SWE-agent | `trajectories/<instance_id>.traj` | JSON of (thought, action, observation) turns | No | Not documented; re-run the instance from its config |
| Aider | Repo root `.aider.chat.history.md`, `.aider.input.history` | Markdown / text | No: `--gitignore` "adding .aider* to .gitignore (default: True)" | `--restore-chat-history` (default False) |
| Claude Agent SDK | `~/.claude/projects/<encoded-cwd>/*.jsonl` | JSONL | No; local by default, optional `SessionStore` backend | `resume` by session id |
| Copilot coding agent | The branch and the PR | Commits, PR body | Commits yes | — |

- OpenHands: "Events are appended incrementally (one file per event), while base state is overwritten on each change"; `base_state.json` holds "agent configuration, execution status, statistics, and metadata" (convo-persistence).
- SWE-agent: the `.traj` file is "a `.json` formatted file containing the (thought, action, observation) turns"; a `query` field is kept "For debugging" (trajectories).
- Aider: "Whenever aider edits a file, it commits those changes with a descriptive commit message" (git.html), while its history files are git-ignored (options).
- Claude Agent SDK: "Sessions persist the **conversation**, not the filesystem"; the default lookup is "Same machine only". Across hosts it gives three routes: a `SessionStore` adapter "so the SDK mirrors transcripts to your own backend and another host can resume them", moving the `.jsonl` file, or "Don't rely on session resume. Capture the results you need … as application state and pass them into a fresh session's prompt. This is often more robust" (sessions).
- Copilot coding agent: commits are pushed to the branch, each message linking the session logs (track-copilot-sessions). That it keeps a task checklist in the PR body and ticks it as it pushes is stated only in a GitHub blog post — **Unverified**.

**Inference.** Every harness checked keeps its *conversation* state machine-local and out of git, and treats commits as the durable unit of progress. None commits a structured run record to the branch. The SDK's `SessionStore` is the one harness precedent of a pluggable backend for resume state: local files stay the default and the store is a mirror chosen per deployment. OpenHands is the one with a two-part split worth noting: an **overwritten state file** plus an **append-only event folder**, split by write pattern.

---

## What transfers

**One file or several.** Split by **writer and write pattern**, not by topic. DVC separates the human-owned `dvc.yaml` from the tool-owned `dvc.lock`; Changesets keeps Markdown per change beside one JSON `pre.json` for mode state; OpenHands keeps an overwritten `base_state.json` beside append-only events. All three support a second file when its writer (a script or the flow host) and its readers (scripts by exact text) differ from the first file's. **Inference:** for DevScene that argues for separating the checklist (which phase, ticked in the work commit, read in the PR diff) from records only scripts write and read (`screened:`, `graph-hash`), provided the second file lands in the same commit as the tick where §1.2's rule needs it — Gerrit's fused code-plus-meta batch is the precedent for "two records, one atomic update". No source checked reports a failure caused by such a split; the cost it adds is one more path every stage set, reader and re-seed must name.

**Structured or human-readable.** Tool-written state is structured and marked do-not-edit everywhere it appears (Terraform "Do not directly edit this file", DVC "Avoid editing these files", Pulumi, LangGraph). Human-written intent is Markdown (Changesets), sometimes with structured front matter. Gerrit sits between: key-value footers in commit messages, readable in `git log`. **Inference:** a machine-written run record wants a schema and a parser, not grep over prose; what is reviewed in the PR diff should stay legible as a diff, which favours one key or record per line (JSON Lines, or pretty-printed JSON with stable key order) over a single minified object.

**Append-only or rewritten.** Logs append (Temporal, git-bug, git-appraise, jj, OpenHands events); snapshots rewrite (Terraform, DVC, Pulumi, OpenHands base state). **Inference:** in a git-committed record, git history already is the append log (jj's lesson), so the file can be a snapshot of current state. A rewritten snapshot merges badly and DVC's answer is to regenerate it; that works only for state that can be regenerated. One record per line does **not** make a tracked file union-merge on its own: `cat_sort_uniq` applies to `git notes merge`, and a tracked file needs `merge=union` or a custom driver in `.gitattributes` (§1.3), which every adopter's clone and the Actions runner would have to carry. Without a driver, line form only makes conflicts small and easy to resolve by hand or by a script, not automatic. With one writer per branch, conflicts arise only on rebase or when two rounds meet.

**Carrying state across rounds.** Temporal's Continue-As-New carries only what the author passes as arguments into a new history. **Inference:** a user-review round is the same act; a separate record makes "what carries over" an explicit, testable list instead of a rule about which ledger lines a re-seed copies.

**Migrating a record in flight.** Gerrit ran a read-old, write-both window (trial mode, dual writes) and gated upgrades through one release (2.16) that carried the migration; Pulumi offers a one-shot `stack migrate` that copies the latest checkpoint and leaves the source unchanged. **Inference, and not applicable to DevScene now.** The brief settles that there is no backward compatibility for records already on a branch, because the run-phases graph work is unreleased (`_brief.md:21`). So no converter and no dual-read window is needed; the two precedents above are kept as prior art for a later change made after release, when Pulumi's one-shot conversion at a checkpoint would be the cheaper fit.

**When a database became worth it.** For Terraform and Pulumi: shared environments, many appliers, locking on stores without compare-and-swap, and secrets in state. For LangGraph and Temporal: a multi-tenant service writing per step. Gerrit moved the other way, from SQL to git, for atomicity with the code and replication, and kept a database only as a **secondary index rebuilt from git**; git-bug does the same with a local SQLite index. The Claude Agent SDK's `SessionStore` shows the remaining shape: files by default, a backend as an optional mirror behind an adapter. **Inference:** none of the conditions that pushed the others to a database holds for one writer per branch with no secrets; what transfers is git as the store of record, a rebuildable index as the read model, and — if a backend is ever offered — an adapter that mirrors the files rather than a mode that replaces them. All of that needs the record to be machine-parseable without the agent prose around it.

**After merge.** Gerrit keeps meta refs as the permanent record; Changesets consumes its per-change files at `version`, and closes its mode file with `pre exit` before the branch merges. **Inference:** a per-branch record needs a stated final state and a stated fate on `dev` (kept as audit trail, pruned, or archived), decided once, whichever shape is chosen.

## Open questions

- Is the screening record regenerable at acceptable cost (one re-screen dispatch per file)? If yes, DVC's "delete and regenerate on conflict" applies; if not, it needs a line form whose conflicts a script can resolve, or a `.gitattributes` merge driver shipped to adopters.
- Does any human ever need to edit the run record by hand (as Changesets users edit `pre.json`'s tag)? If not, a do-not-edit structured file is the norm; if yes, it must stay legible.
- Is the record reviewed in the PR diff, or only read by scripts? Gerrit's footers and Changesets' Markdown are for people; `dvc.lock` and `terraform.tfstate` are not.
- What happens to the record on `dev` after merge: kept as an audit trail (as Gerrit keeps meta refs) or removed (as Changesets consumes its files)?
- Should a run job and a review job on the same branch share one Actions concurrency group, or is non-fast-forward rejection the intended serialiser (§5)?

## Fork verdict

No tool checked keeps a per-branch run record committed on the branch the way DevScene does; the precedents are partial. The strongest are Gerrit NoteDb, which left a SQL database for git to make review metadata atomic with code and kept only a rebuildable index, and DVC and Changesets, which commit tool-owned structured state (`dvc.lock`, `pre.json`) beside human-owned files without a reported failure from the split. Across them the split that recurs is by writer and write pattern — human versus tool, append versus overwrite — which supports a second, structured, tool-owned file beside a human-readable checklist, so long as both land in one commit. The recurring cost is merging a structured file: DVC regenerates a conflicted lock, and union merging of line records needs a `.gitattributes` driver that DevScene does not ship today, so a record that cannot be regenerated needs a line form whose conflicts a script can resolve. Databases entered these tools only at multi-writer, shared-environment or service scale, or to hold secrets, none of which applies here; where a backend is offered without those drivers (the Agent SDK's `SessionStore`), it mirrors files rather than replacing them. I am confident in the documented facts; the transfers are inferences, and the strongest — split by writer, keep git as the log, make the record regenerable or script-mergeable — rest on several independent tools agreeing.

## Review response

- MF1 — applied: §1.3 now says `cat_sort_uniq` is a notes-merge strategy, that a tracked file needs `merge=union` or a custom driver in `.gitattributes`, that this repository declares none, and what shipping one costs; `## What transfers` → Append-only, Open question 1 and the verdict are corrected to "regenerable or script-mergeable".
- MF2 — applied: §3.1 re-quotes both passages in context (`cs/prereleases.md:4`, `:122-130`): the revert covers `baseBranch` and CI config, and `pre.json` is merged after `pre exit`; Changesets is dropped as evidence for a split cost or for state leaking after merge; the verdict and `After merge` are reworded.
- SF1 — applied: §5 records the current groups (`devscene-run.yml:612-613`, `:1226-1227`, `devscene-control.yml:275-276`, `devscene-resume.yml:123-124`), notes run and review jobs are not serialised by Actions, the default pending-cancel and `queue: max`; added as an open question.
- SF2 — applied: §7 row and bullet add the `SessionStore` route; `When a database became worth it` uses it as the adapter-mirror precedent.
- SF3 — applied: Pulumi sentence now quoted verbatim from state-and-backends; jj quoted verbatim, with the bookmark-pointer loss across computers.
- SF4 — applied: the online-migration quote is now cited to note-db.html → Migration, with its full text.
- SF5 — applied: new `Migrating a record in flight` paragraph in `## What transfers` (Gerrit dual-write window versus Pulumi's one-shot migrate; Inference: convert once at resume).
- SF5 (follow-up) — applied: under the maintainer's new settled framing (no backward compatibility for records on a branch; `_brief.md:21`), the in-flight migration paragraph now says it does not apply to DevScene now, keeps the Gerrit and Pulumi facts, and the verdict no longer names it.
- SF6 — applied: the backup claim now quotes the state page ("a backup of the previous state in `terraform.tfstate.backup`"); "rewritten snapshot" is marked Inference.
- NtH1 — applied: advantages named as the page names them, with "New features" quoted.
- NtH2 — applied: the page's example `refs/changes/70/98070/meta` replaces the placeholder.
- NtH3 — applied: quote corrected to "We store this pack in git as a git `Blob`".
- NtH4 — applied in part: §8 is removed, since it repeated §§1–7. The fixes for MF1–SF6 added text, so the file is still about 5 000 words with the review response, above the 2 000–4 000 range. The source list stays because the brief requires URLs.
- NtH5 — applied: the Copilot item is removed from `## Open questions`; it stays in the method section's searches that found nothing.
