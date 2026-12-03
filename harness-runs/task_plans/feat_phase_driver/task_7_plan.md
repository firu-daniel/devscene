### Task 7 — Add the graph-change gate: record, compare, park and answer

**Goal:** At every drive start, compare the digest of the run's graph files with the one the ledger recorded. Then record it, accept an unchanged one, or park the run, so a run's graph and its ledger stay in step. A changed graph never silently drops a run's reviews or gates. The gate's own commit is a deterministic step: when it fails, the run parks, and answering that park re-runs the record-and-commit step alone. It never fails the run (`harness-runs/lessons.md` → `## Unattended control loops`).

**Depends on:**
- **Task 2:** the commit kind `commit-on-branch.sh --artifact graph-hash`. It stages exactly `<stateDir>/flow_progress/<branch>_progress.md` under `chore: Record graph hash for <branch>`, takes no `--flip`, and exits `0` committed or `3` nothing to commit.
- **Task 5:**
  - `records/graph_hash.py` → `read_graph_hash(graphs: Sequence[tuple[str, Path]]) -> str`, returning `sha256:<64 hex>`;
  - `records/ledger.py` → `GRAPH_HASH_PREFIX` (`"- graph-hash: "`) and `read_recorded_graph_hash(repo_root, state_dir, branch) -> str | None`.

The ledger line's meaning is stated in `plugin/instructions/autonomous_pause_and_ledger.md` → **The `## Run mode` block** (Task 3): the driver alone writes it, and a ledger without it has not been driven.

**The contract this task produces.** Task 9 consumes it, and Task 8 reads the raiser constant.

- **Constants in `host/graph_change.py` (new):**
  - `GRAPH_CHANGE_RAISER: Final = "graph-hash"`. It is the `Raised by:` origin of **both** parks this gate writes, so each park line reads `Raised by: graph-hash (script-driven planning)`, through `host/run_records.py` → `write_park`;
  - `GRAPH_HASH_ARTIFACT: Final = "graph-hash"`;
  - `CONTINUE_ANSWER: Final = "continue"` and `STOP_ANSWER: Final = "stop"`;
  - `CHANGE_TITLE: Final = "The run's graphs changed since this run recorded them"` and `COMMIT_TITLE: Final = "The graph hash could not be committed"`.

  The retry bound and its backoff are **not** declared here. They are imported from their existing home, `host/run_control.py` → `MAX_ATTEMPTS` (`3`) and `backoff_seconds()`. The latter reads the test-only `PD_BACKOFF_SECS` override, capped at the production `60`, as `harness-runs/lessons.md` → `## Tests and tree guards` requires of a retry backoff a suite would otherwise wait out.
- **Telling the two parks apart.** Both parks have the same raiser, so the gate tells them apart by title. A `graph-hash` pair is either a **change pair** or a **commit pair**: the first line of its question text, read through `records/clarifications.py` → `read_pair_text`, is `# ` + `CHANGE_TITLE` for a change pair, or `# ` + `COMMIT_TITLE` for a commit pair. `write_park` writes that line first. Only change pairs carry `continue` / `stop` answers. Any answer to a commit pair means "re-run the commit", so its text is never parsed.
- **`GraphGate`**, a frozen dataclass: `kind: Literal["unchanged", "recorded", "accepted", "parked", "stop"]`, `digest: str`, `consumed: tuple[int, ...]`, `detail: str | None`.
- **The record-and-commit step**, a private `_record(…)`:
  1. Write the line (`write_graph_hash` below).
  2. Call `commit_points.commit_artifact(wrapper, worktree, GRAPH_HASH_ARTIFACT, push=False)`. A `CommitRefLockError` (wrapper exit `4`, a ref lock, no commit made) is an infrastructure-class failure. It is retried alone, up to `MAX_ATTEMPTS` attempts in all, with `asyncio.sleep(backoff_seconds())` between attempts.
  3. The step **fails** in any of these cases: the last attempt still raises `CommitRefLockError`; any other `CommitPointError` is raised (for example wrapper exit `2`); or `landed_wrong_reason(result, flip=None)` is not `None`. Its cause is the error's message or that reason.
  - A landed commit is never reverted. An `OSError` launching the wrapper still propagates.
  - The drive start's publish, or the engine session's next push, sends the commit.
- **On a failed step**, the gate writes one **commit park** and narrates `graph: the graph-hash commit failed (<cause>); parked`. The park:
  - has the title `COMMIT_TITLE`;
  - has a body that quotes the digest and the cause, says the line is written in the worktree but not committed, and that no phase has run;
  - ends with one `## Q1` asking the person to answer once the cause is cleared. Any answer re-runs the record-and-commit step alone.

  The gate then returns `parked`, and `consumed` holds **only** the commit pair it answered, if there was one. A change pair's `continue` is never consumed on this path, so it stays at the top level and the re-run applies it again. Nothing is fed to a writer: Task 8 drops every `graph-hash` pair from writer prompts.
- **`async def check_graphs(*, worktree: Path, state_dir: str, branch: str, graphs: Sequence[tuple[str, Path]], wrapper: Path, narrate: Callable[[str], None]) -> GraphGate`**, in this order:
  1. Compute `digest = read_graph_hash(graphs)`, and read `recorded`. Collect the answered `graph-hash` pairs, split into change pairs and commit pairs.
  2. **An answered commit pair (the re-run).** Take the latest one, and add its index to `consumed` whatever follows.
     - If `recorded == digest`, the line survived in this worktree. Re-run `_record` alone; the write is idempotent.
       - On success, narrate `graph: recorded <digest>`. If an answered change pair is still at the top level, add its index and return `accepted`; otherwise return `recorded`. A `continue` already discarded the walk before it committed.
       - On failure, write a new commit park as above.
     - Otherwise, the written line did not survive (a new checkout) or the graphs changed since. Go on to step 3, keeping this index in `consumed`.
  3. **No line recorded:** run `_record`, narrate `graph: recorded <digest>`, and return `recorded`. A failed step parks as above.
  4. **Equal:** return `unchanged`. If an answered change park is still at the top level, for example after the person restored the old graph, return its index in `consumed`.
  5. **Different, with no answered change pair:** write one park and narrate `graph: changed from <recorded> to <digest>; parked`. Return `parked`. The park's title is `CHANGE_TITLE`. Its body:
     - quotes both digests and the graph files' repo-relative paths;
     - says nothing has run;
     - ends with one `## Q1` asking the person to answer `continue` (accept the new graphs, rebuild the walk from the ledger) or `stop` (end the run).
  6. **Different, answered:** take the latest answered change pair. The answer word is the first whitespace-delimited token of the answer text's first non-blank line, lower-cased, with one trailing `.` removed. The text is read through `read_pair_text`.
     - **`continue`:**
       - Discard the saved walk and the records the host keeps beside it, under both locks in the order `host/re_entry.py` → `start_walk` takes them:
         1. take `RefusalStore(worktree, state_dir, branch).lock()` (`host/refusals.py`);
         2. while holding it, clear each host-kept record through its own store: `RefusalStore.clear()`, `host/revision_findings.py` → `RevisionFindingsStore(worktree, state_dir, branch).clear()` and `host/printed_reads.py` → `PrintedReadsStore(worktree, state_dir, branch).clear()`. Each of these modules states that its writes and clears happen while the caller holds `RefusalStore`'s lock;
         3. then take the walk store's lock, `host/store.py` → `walk_store(worktree, state_dir, branch).lock()`, and remove `walk_state_path(worktree, state_dir, branch)` as one file with `missing_ok=True`, never recursively;
         4. release the walk store's lock, then `RefusalStore`'s.

         No record file is unlinked by path outside its store or outside these locks.
       - Then run `_record`. Discarding first makes a re-run's commit alone enough, and the discard is idempotent if step 2 falls through to here again.
       - Narrate `graph: changed; continuing on the new graphs, the saved walk discarded`, and return `accepted` with the change pair's index added to `consumed`.
       - If the step fails, it parks as above, and the change pair's index is **not** added.
     - **`stop`:** return `stop` with the change pair's index in `consumed` and `detail = f"the run's graphs changed ({recorded} to {digest}) and the park was answered '{STOP_ANSWER}'"`. Nothing is written.
     - **Any other word:** write a new change park, titled `CHANGE_TITLE`, whose body quotes the unrecognised answer and asks again. Return `parked` with the change pair's index in `consumed`.
- **Writing the line:** `write_graph_hash(repo_root, state_dir, branch, digest) -> None`.
  - It replaces the last `GRAPH_HASH_PREFIX` line inside `## Run mode`, or inserts `GRAPH_HASH_PREFIX + digest` after the block's last non-blank line, before the next `## ` heading.
  - It replaces the file atomically, through a temporary file in the same directory, `os.replace` and mode `0o644`, as `host/commit_points.py` → `_replace` does.
  - A ledger with no `## Run mode` heading is `RecordError` naming the ledger.

**What this task does not do.** It decides nothing about phases or the walk's entry: Task 9 calls this gate before any row, and Task 8 keeps every `graph-hash` pair out of writer prompts. It writes no pause and acts on no exit. Both parks reach Task 9 as `parked` and Task 10's command as exit `3` `stopped: park`, so neither of those contracts changes. An unanswered `graph-hash` park is never re-raised by a drive: the watcher does not run the driver while a top-level question is unanswered. So this module does not look for one, and says so under *"Deliberately not covered"*.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` (new).
- `devscene-flow-host/tests/test_graph_change.py` (new).

**Work:**

- [ ] `graph_change.py`: implement the gate, `_record`, the line writer and the constants above in the `host` layer. It imports `records`, `host.commit_points` (`commit_artifact`, `landed_wrong_reason`, `CommitPointError`, `CommitRefLockError`), `host.run_control` (`MAX_ATTEMPTS`, `backoff_seconds`), `host.run_records`, `host.store` (`walk_store`, `walk_state_path`), `host.refusals` (`RefusalStore`), `host.revision_findings` (`RevisionFindingsStore`) and `host.printed_reads` (`PrintedReadsStore`). The `continue` arm clears the host-kept records through those stores' own `clear()` under `RefusalStore.lock()`, then removes the walk-state file under the walk store's lock, exactly as the contract above orders it. It never unlinks a record file by its path function.
  - **Docstring:** *"The rule:"* gives the six steps in order and the commit-failure park. It cites the two `## Unattended control loops` lessons: the bounded ref-lock retry, and the park answered by re-running the step alone. *"Deliberately not covered"*: the unanswered park above, the run-mode skips (every graph of the table is hashed, whichever the run mode skips), and an `OSError` launching the wrapper.
- [ ] Park texts: module-level `Final` constants for both titles and the three bodies (change, re-ask, commit failure). Every body ends in exactly one `## Q1 — …` section, so `write_park` adds no second one.
- [ ] `test_graph_change.py`: open with *"The rule this file exists to enforce"*. Plant a ledger carrying the task-engine `## Run mode` block, and graph files, under `tmp_path`. Use a planted fake commit wrapper: a bash script under `tmp_path` that records its argv, exits with a planted code per call, and prints a return block. Drive with `asyncio.run(…)`, with `PD_BACKOFF_SECS` set to `0` through `monkeypatch.setenv`. Cover each arm:
  - no line, then the line inserted as the block's last line and the wrapper called with `--artifact graph-hash` and no `--push`;
  - equal;
  - different with no answer, then a `question_<n>.md` whose first line is `# The run's graphs changed since this run recorded them`, whose `Raised by:` line is `Raised by: graph-hash (script-driven planning)`, and no commit;
  - `continue`, with a saved walk, a refusals file and a revision-findings file planted at their path functions' paths: the line rewritten, the saved walk file gone, no refusals file and no revision-findings file left, and `consumed` the index;
  - `Stop.`, then `stop` and the exact `detail`;
  - `maybe`, then a new park and `consumed` the old index.

  Every expected text is a literal written from the contract above.
- [ ] Commit-failure cases in the same file. Each asserts that no exception escapes:
  - **wrapper exit `2`** on the no-line arm: `parked`, one park whose first line is `# The graph hash could not be committed`, with `Raised by: graph-hash (script-driven planning)`, and `consumed` `()`;
  - **exit `4` twice, then `0`:** `recorded` after three wrapper calls;
  - **exit `4` on all three attempts:** `parked` with the commit park;
  - **landed wrong** (exit `0` with `files_committed: 0`): `parked` with the commit park;
  - **`continue`, then exit `2`:** `parked`, the saved walk gone, and `consumed` **without** the change pair's index;
  - **an answered commit park, line present and equal:** one wrapper call, then `recorded` and `consumed` that pair's index. With an answered `continue` pair also at the top level, the result is `accepted` and `consumed` holds both indexes.
- [ ] `write_graph_hash` cases in the same file: replace in place, insert before the next `## `, and a ledger with no `## Run mode` (exact `RecordError`).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_graph_change.py` passes.
- The `stop` arm writes nothing, and the change-park arms commit nothing. Assert both on the planted tree's bytes.
- No path through `check_graphs` raises `CommitPointError`: `grep -n 'raise CommitPointError' devscene-flow-host/src/devscene_flow_host/host/graph_change.py` finds nothing.

**Deviations from plan:**
- `write_graph_hash` needs the `## Run mode` heading literal, which `records/ledger.py` held only as the private `_RUN_MODE_HEADING`. The layer's conventions document (`## Shared code and constants`) requires importing a record's fixed literal from the module that owns it, never restating it. So `records/ledger.py` gained a public `RUN_MODE_HEADING`, and `_RUN_MODE_HEADING` became an alias of it. The alias stays because `.claude/context/devscene-flow-host.md` cites `_RUN_MODE_HEADING` by name. This is a third file beside the two targets, inside the same layer path.
- The plan says the change park quotes "the graph files' repo-relative paths" but does not say what they are relative to when a graph lies outside the worktree. Task 9 passes `table_graph_files(flows, …)`, whose directory may be the main checkout. So a path is quoted relative to the worktree when it lies inside it, and as given otherwise. The module docstring states this.
- Narration on the re-ask (any other word) arm is not specified by the plan. It narrates the change park's line, `graph: changed from <recorded> to <digest>; parked`.
