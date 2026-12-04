### Task 9 — Record the change in the developer documents and re-copy the self-adopted scripts

**Goal:** Record the decisions this branch took, in `docs/`, the only place a decision of record goes (`.claude/context/conventions.md` → `### Where a new responsibility goes`). Bring every developer document that describes the three-session launch in line with the two-step one. Then re-copy the two changed outer-loop files into this repository's self-adopted `scripts/`, byte for byte.

**Depends on:** Tasks 1–8. What this task records, as built:
- **Ledger first.** The `task_setup` graph walks `check_task_prompt → write_ledger → commit_ledger → screen … → commit_rescreened → mark_screened → commit_marked → setup_done`.
- **What `write_ledger` writes.** The §1.3 task template, its `## Run mode` block, the `- graph-hash:` line over `table_graph_files(setup + table)`, the seeded `[-]` entries, and `P0` `[ ]`, in one write. `commit_ledger` commits it as `chore: Add flow-progress ledger for <branch>` (`--artifact ledger`, with no `--push`), so a fresh run commits once. A commit and its push stay two effects, so the planning row's drive-start publish pushes it.
- **`P0`.** `mark_screened` flips `P0` to `[x]` after a clear screen, committed as `chore: Flow progress P0 for <branch>`.
- **The gate's place.** On a drive whose ledger exists, the graph-change gate runs before the setup row; on a fresh drive, after it.
- **What stays.** The gate's "no line recorded" path stays for a ledger an engine session wrote with the pilot off.
- **The watcher.** It launches the driver first, with `--remote-skipped qa` in a job whose `phases.qa` is `true`, then on a hand-off the engine session. There is no setup session and no `PLANNING IS SCRIPT-DRIVEN ON THIS LAUNCH` clause.
- **Deliberately not changed.** The `## Run mode` heading, the pre-removal compatibility code (`ledger_<p>_skipped`, the `seeded-skipped` hand-off, the readers' tolerance of `Source:` / `- skipped:` / `- ignored:`), and the engine session's own screen.

**How this task's implementer reads the conventions.** This is the catch-all `general` task, so read every configured layer's `layers[].conventions` document. The documents describe a change spanning the flow host, the CLI's templates and the plugin.

### Targets

- `docs/watcher.md`
- `docs/flow-graph-walker.md`
- `docs/config.md`
- `docs/remote-execution.md`
- `scripts/autonomous-watcher.sh`
- `scripts/flows/task_setup.graph.json`

**Work:**

- [ ] `docs/watcher.md` → `### Script-driven planning (opt-in pilot)`:
  - Rewrite **The sequence: three sessions in one launch subshell.** as a two-step sequence, retitling the bold lead to match: the driver, then on its hand-off the engine session. Keep every citation that still resolves.
  - State that the driver's setup row writes and commits the ledger before its screen, and that the driver takes `--remote-skipped qa` in a job.
  - Drop the sentences that bound the driver's missing-prompt and screen parks to *"after the setup session"*.
  - Re-read **What parks or pauses the driver, and what it retries.** for any setup-session wording.
- [ ] `docs/flow-graph-walker.md`:
  - Update **The graph hash.** so that a fresh ledger's line is written by the setup graph's ledger node in its creation write, and the gate writes it only on a ledger that has none, or on `continue`.
  - Under `### The setup row runs first`, add a dated entry in the file's existing style, `**Changed 2026-12-04 (`feat_setup_ledger`).**`. It records every decision listed under **Depends on** with its reason, and says that **The setup session stays.** and **The setup session keeps its own screen** are superseded rather than rewriting those dated bullets.
  - Update *"A setup session per launch."* to the two-step launch.
- [ ] `docs/config.md` and `docs/remote-execution.md`:
  - `docs/config.md`: in the `execution.scriptDrivenPlanning` row, *"a setup session, then one headless session per planning node, then the engine session"* becomes the driver, with one headless session per node, then the engine session.
  - `docs/remote-execution.md`: in the script-driven-planning paragraph, *"runs the setup session, then the planning driver, then the engine session"* becomes the driver then the engine session. *"The setup session's prompt carries the job's interactive-test clause"* is replaced by the driver taking `--remote-skipped qa`, which its ledger node records on the `remote-skipped:` line.
- [ ] `scripts/autonomous-watcher.sh` and `scripts/flows/task_setup.graph.json`: copy `cli/templates/scripts/autonomous-watcher.sh` and `cli/templates/scripts/flows/task_setup.graph.json` over them byte for byte. Every other self-adopted file is untouched; the task prompt's lead is that self-adopted copies stay byte-identical to `cli/templates/scripts/`.

**Verification:**

- `cmp cli/templates/scripts/autonomous-watcher.sh scripts/autonomous-watcher.sh` and `cmp cli/templates/scripts/flows/task_setup.graph.json scripts/flows/task_setup.graph.json` each exit `0`.
- Re-run the story index's `## Scope register` command entry verbatim. Every file it prints is a register row, and every `change` row is either edited by Task 6, 8 or this task, or no longer matches a setup-session statement.
- The new dated entry in `docs/flow-graph-walker.md` names the owed real-run checks the task prompt lists as not yet run by this branch:
  - a fresh launch with no setup session;
  - a resume that re-screens nothing unchanged;
  - a flagged prompt that parks once;
  - a pre-branch paused run that parks once on the graph-change question.

  Per `.claude/context/conventions.md` → `## Documents of record`, an unmeasured outcome is never recorded as measured.

**Deviations from plan:**
- `docs/watcher.md` → the `flows/task_setup.graph.json` row of the shipped-scripts table also changed: it listed the graph's nodes without `write_ledger`, `commit_ledger`, `mark_screened` and `commit_marked`, which Task 4 added. The derivation command does not match that row, so the register missed it.
- `docs/flow-graph-walker.md` → `## 5. The two drivers` → **The loop.** also changed: it put the graph-change gate after the setup rows on every drive, which Task 5 changed. It is an undated description of the current loop, not a dated record.
- The new `feat_setup_ledger` entry also states that it supersedes **The gate stays after the setup rows.** (the `feat_setup_screen` entry) for a drive whose ledger exists, and that the two older **Cost.** paragraphs' citation of the renamed `docs/watcher.md` lead reads as the new lead. Those dated paragraphs keep their text.
- The two self-adopted copies were brought in line with the file tools (`Edit` on `scripts/autonomous-watcher.sh`, `Write` on `scripts/flows/task_setup.graph.json`) rather than `cp`, because the `cp` command was refused in this session. The byte-for-byte claim rests on running both `cmp` commands from the **Verification:** list, and each exited `0`.
