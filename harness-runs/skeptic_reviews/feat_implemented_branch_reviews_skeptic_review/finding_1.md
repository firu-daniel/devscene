### 1. A `generate` escalation names a fix-loop unit whenever a review index is on disk, so its answer never reaches the reviewer

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` (`_Actor._escalate`) — "generator = self._unwritten_generator()" (around line 366, a navigation hint only)
**Class:** Wrong behaviour
**Failure:** If `architecture-reviewer` (or `business-parity-reviewer`) returns `PASS` and leaves its index on disk, then `act_on_loop_exit` writes a `generate` park "on Item 1" instead of "on the architecture review", so the answer is never appended to the reviewer's re-dispatched prompt. If that file has no readiness section, the exit raises a `RecordError` and writes no park at all.

**What happens.** `_escalate` decides which unit a `Stop` names by checking whether the index file exists, not by checking which node stopped:

- `_unwritten_generator()` returns the generator only while `(self._repo_root / self._index).is_file()` is false.
- When the file exists, `_escalate` falls through to `entry_loop.open_unit(...)`. With the index present, that is `first_open_unit(read_readiness(index))`, and the unit becomes the first open entry's `unit_label`, which is `Item {n}` on `PARITY_ROW` and `ARCHITECTURE_ROW`.

The commit that fixed code-review finding 3 (`e1398587`) made this branch reachable. `EntryLoopExecutor._generate` now turns a reviewer `PASS` that leaves the index on disk into `Failed("agent", "<agent> PASS left <index> on disk")`. That result routes `generate`'s `error` to `<escalate>`, so this is exactly the stop that happens while the index exists. Any other `generate` stop has the same problem while an earlier dispatch's uncommitted index is still on disk:

- a `FAIL` that names a different path;
- an infrastructure failure after the session wrote the file;
- a `blocker`.

**Why the index is still there on the next drive.** On the next drive, `host/drive_start.py` → `prepare_drive` runs `restore-run-copy.sh`. That script never touches `<stateDir>/`. Its header says *"WHY `<stateDir>/` IS LEFT ALONE, tracked or not … Nothing under `<stateDir>/` is read or written here; every listing excludes it by a literal pathspec"*, and the untracked listing is `ls-files --others --exclude-standard "${outside[@]}"` with `outside=(-- . ":(top,exclude,literal)$state_dir")`. The review index lives under `<stateDir>/architecture_branch_reviews/` (or `business_parity_branch_reviews/`), so it survives every drive start.

**The consequences, in order.**

1. The park's first line reads `… on Item 1.`, so `loop_answers.escalation_unit(text, "A2")` gives `Item 1`.
2. On the answered drive, `decide_loop_entry` sees `A2g` still open and returns `StartLoop(GENERATE_NODE)`. But `LoopPromptBuilder._generate_prompt` asks `notes_for("the architecture review")`, which is empty. The reviewer is re-dispatched without the answer, even though the core says otherwise (`plan_orchestration_instructions_core.md` → `### A2.3 Fix loop`, last paragraph: *"its answer reaches the reviewer's re-dispatch on a `context_notes:` line"*).
3. The pair is never consumed, because `commit_review` and `flip_review_entry` call `on_committed("the architecture review")`. So it stays `held:` on every later park.
4. If a later index has an open `Item 1`, the answer — a ruling about the reviewer's contract breach — is delivered as authoritative `context_notes:` to that fix unit's `layer-implementer`.
5. If the leftover file has no `## Phase 2 Readiness — Ordered Fix List` section, `read_readiness` raises a `RecordError` out of `act_on_loop_exit`. The driver faults and writes no park.

`generate` runs only while the generating entry is open (`decide_loop_entry` reads `[x]` on and never returns to `generate`). So a stop at `generate` always concerns the review, never a fix unit.

**Proof (probe, run).** The probe was `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_generate_left_index.py <repo_root>`. It reuses `devscene-flow-host/tests/test_loop_exits.py` → `_Run(generator_row=True)`, plants an architecture index with one `[ ] **Finding 1**` entry, records a `generate` session `Failed("agent", "architecture-reviewer PASS left … on disk")`, and acts on `Stop` at `generate` with reason `error`. It printed:

- `The A2 loop escalated at `generate`, reason `error`, on Finding 1.` The test row's `unit_label` is `Finding {k}`; the shipped rows' is `Item {n}`.
- `escalation_unit: Finding 1` and `matches generator label: False`.
- With an index that has no readiness section, it printed `second case raised: RecordError …feat_x_arch_review.md: no '## Phase 2 Readiness — Ordered Fix List' section`.

The re-dispatch without notes (point 2) was confirmed by reading `LoopPromptBuilder._generate_prompt` and `UnitAnswers.notes_for`, not executed.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` → `_Actor._escalate`, replace

   ```python
   generator = self._unwritten_generator()
   if generator is not None:
       unit = generator.label
   ```

   with

   ```python
   generator = self._row.generator if stop.node == GENERATE_NODE else None
   if generator is not None:
       unit = generator.label
   ```

   Leave the `else` branch, which calls `open_unit`, unchanged. Leave `_done`'s use of `_unwritten_generator()` unchanged.
2. In the same module's docstring, in the `A Stop parks raised by stop.node` bullet, replace "`generator.label` for a row with a `generator` whose rendered index is not a file" with "`generator.label` for a stop at `GENERATE_NODE` on a row with a `generator`, whether or not its rendered index is a file".
3. In `devscene-flow-host/tests/test_loop_exits.py`, under `# --- A review row before its index exists`, add `test_a_reviewer_error_names_the_review_while_its_index_is_on_disk`. It does the following:
   - builds `_Run(tmp_path, generator_row=True)`;
   - writes `state/architecture_branch_reviews/feat_x_arch_review.md` under `run.root` with the text `"## Phase 2 Readiness — Ordered Fix List\n\n1. [ ] **Finding 1** — Move x _(layer: cli)_\n"`;
   - records `run.session("generate", Failed("agent", "architecture-reviewer PASS left state/architecture_branch_reviews/feat_x_arch_review.md on disk"), {"outcome": "PASS"})`;
   - asserts `run.act(_stop("generate", "error")) == "park"`;
   - asserts `"The A2 loop escalated at `generate`, reason `error`, on the architecture review.\n"` is in `run.question(1)`;
   - asserts `escalation_unit(run.question(1), "A2") == "the architecture review"`.

   Add a second case with the same plant, except that the index text has no readiness heading (`"# Architecture review\n"`), asserting the same park line. That case covers the `RecordError` path. Name both cases in the file's header rule.

Verify with the one test file this fix edits, from the repository root: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py`.

This fix makes the answer reach the reviewer. It does not stop a re-dispatched `PASS` from meeting the same leftover index and parking again. The decision owed there is in this review's return `questions`.
