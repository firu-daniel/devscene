# Story: Ledger creation moves into the run driver's setup graph

## Context

This branch moves the task engine's flow-progress ledger creation out of the setup session and into the run driver's setup graph, `task_setup`, ahead of the prompt-injection screen. It is the last of the three setup items. Today, under `execution.scriptDrivenPlanning`, one launch runs a setup session (the engine command's steps 1–4 and step 4a), then `devscene-run-driver`, then the engine session. Once the graph writes the ledger, the setup session has nothing left that only it does, so the watcher launches the driver first and the engine session after it. The non-pilot path is unchanged: with the key off, the engine session still creates the ledger through `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 5 — pause/resume + flow-progress ledger (planning half)`.

**What the graph does after this branch.** `check_task_prompt` → `write_ledger` → `commit_ledger` → the screen as merged (`screen_plan` … `commit_rescreened`) → `mark_screened` → `commit_marked` → `setup_done`.
- `write_ledger` writes nothing when the ledger exists. Otherwise it writes, in one file write, the `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` task-engine block:
  - its `## Run mode` block, with the `phases:` line from the worktree's `devscene.config.json` and the `remote-skipped:` line from the driver's new `--remote-skipped` flag;
  - the `- graph-hash:` line, the gate's digest over `table_graph_files(setup + table)`;
  - the `[-]` entries those two lines seed;
  - `P0` left `[ ]`.
- `commit_ledger` commits it as `chore: Add flow-progress ledger for <branch>` (`--artifact ledger`, with no `--push`), so a fresh run commits once. A commit and its push stay two effects (the task prompt's `## Decided` → **Function nodes**). The push is the planning row's existing drive-start publish (`[plan-drive] publish: pushed`), as it already is for the screen's `ledger-flip --entry P0` commits.
- Once the screen is clear, `mark_screened` flips `P0` to `[x]`, and `commit_marked` commits it as `ledger-flip --entry P0`.

Every new node has one effect, is checked before it acts, and routes `error` to `<ask>` resuming at itself.

**Where the code lives, and in what order it lands.**
- The ledger template and its writer are a new module, `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` (Task 1).
- The `P0` mark is the screen's own module pair, `host/screen_record.py` and `host/screen_functions.py` (Task 2). The engine is a parameter in both, so the user-review and docs engines can get their own rows later; neither engine's setup row is this branch's.
- The setup function table gains the two ledger functions (Task 3), and the shipped graph gains the four nodes (Task 4).
- The drive's plumbing and the gate's new place come next (Task 5), then the driver's command line and its end-to-end suites (Task 6), then the watcher's launch (Task 7).
- The plugin contracts (Task 8) and the developer documents with the self-adopted copies (Task 9) come last.

The ship order follows the dependency direction, not the order `layers[]` lists:
- The shipped graph under `cli/templates/` binds functions the flow host's table must already provide.
- The flow host's suites load that real graph.
- The watcher passes a flag the driver must already accept.

This is `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` (*"Contract before consumer, always"*). The catch-all `general` task stays last.

**The gate's new place.** On a drive whose ledger already exists (a resume), the graph-change gate (`host/graph_change.py` → `check_graphs`) runs **before** the setup row. A changed setup graph therefore parks on the graph-change question before the screen dispatches anything. On a fresh drive the gate still runs after the setup row, and finds the digest `write_ledger` just recorded.

The gate's "no line recorded: record and commit" path **stays**, even though the lead says it might go. A ledger the engine session wrote with the pilot off carries no hash. If that branch is later driven with the pilot on, that path is what records it.

**Deliberately not this branch's.**
- The `## Run mode` heading keeps its name, and the pre-removal compatibility code stays: `ledger_<p>_skipped`, the `seeded-skipped` hand-off, and the readers' tolerance of `Source:` / `- skipped:` / `- ignored:` lines. Both leads say "possibly". Renaming a heading that the plugin, a shell reader and the Python readers all key on is a separate wire change.
- The engine session's own screen stays. On a driver hand-off it costs one script call and no dispatch.

**Top risks:**
- A ledger the driver writes that drifts from the `§1.3` template the engine session writes. Task 1 guards it with a test holding its template byte-equal to the fenced block in `§1.3`.
- A first drive that parks on a false graph change because the node hashed a different file set than the gate. Task 3 hashes the very `graph_files` the gate hashes, and Task 5's fresh-launch case asserts the gate reads `unchanged` with no graph-hash commit.
- A watcher launch that loses a remote job's `qa` exclusion once the session that read the job clause is gone. Task 6 adds the flag, Task 7 passes it in job mode, and Task 7's job case asserts it.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker:**
- the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop;
- the orchestrator itself in the supervised flow, which runs none.

No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else (sub-step bullets inside the per-task files) are informational progress markers only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_setup_ledger/task_<K>_plan.md`, in ship order, with the catch-all layer last.

1. [x] **Task 1** — Add `host/ledger_creation.py`, the §1.3 task-ledger template and its creating write _(layer: devscene-flow-host)_ _(points: 20)_
2. [x] **Task 2** — Add the `mark_screened` screen function that flips `P0` to `[x]` _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Add the `write_ledger` and `commit_ledger` setup functions _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Put the ledger nodes ahead of the screen and the `P0` mark after it in `task_setup.graph.json` _(layer: cli)_ _(points: 10)_
5. [ ] **Task 5** — Wire the ledger node into the drive and run the graph-change gate before the setup row on a resume _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Add `--remote-skipped` to `devscene-run-driver`, re-point the driver's end-to-end suites and update the flow host's README _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Stop launching the setup session: the watcher runs the driver first _(layer: cli)_ _(points: 20)_
8. [ ] **Task 8** — Retire step 4a and restate who creates the ledger in the plugin contracts _(layer: plugin)_ _(points: 15)_
9. [ ] **Task 9** — Record the change in the developer documents and re-copy the self-adopted scripts _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt (`harness-runs/task_prompts/feat_setup_ledger_task_prompt.md`): *"Once it lands, the setup session has nothing left that only it does, so the watcher stops launching it."* It also covers every corpus statement of who writes the ledger's `- graph-hash:` line, the prompt's *"The ledger node writes the `- graph-hash:` line, replacing the run driver's first-drive write."*

**Derivation entry — corpus files (command).** Re-run verbatim from the checkout root:

```
git grep -lE 'setup session|SCRIPT-DRIVEN ON THIS LAUNCH|step 4a|first drive of a ledger|writes nothing to the ledger|graph-hash' -- plugin docs devscene-flow-host/README.md README.md ARCHITECTURE.md .claude/context ':(exclude)docs/run-state-record-research' ':(exclude)docs/run-phases-graph-research'
```

The two excluded directories are dated research records. `.claude/context/conventions.md` → `## Documents of record` makes them documents of what was measured on their date, which a later change supersedes rather than edits. Shell and Python sources (the watcher, the flow host) are application source and are covered by Tasks 3–7, not by this register.

**No standing-artifact entry is owed.** No tracked check matrix under `harness-runs/` carries rows over these files (`ls harness-runs` lists run-artifact directories, `lessons.md` and `improvement_suggestions.md`, and none of them is a check matrix).

**Closure invariant:** every file the command entry prints appears as a row below.

| # | Site | Copy | Evidence (what the derivation matched) | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `ARCHITECTURE.md` (*"the setup session classifying and filling it section by section"*) | — | `setup session` | `no-change` | names `/devscene:analyze`'s own setup, not the watcher's setup session |
| 2 | `devscene-flow-host/README.md` → **The graph-change gate.** (*"after the ledger check and before any row"*) and the `devscene-run-driver` paragraph (*"the watcher's middle step between its setup session and its engine session"*) | — | `setup session`, `graph-hash` | `change` | Task 6 |
| 3 | `docs/cli.md` → *"Everything that runs outside the sandbox is write-protected on both sides"* | — | `graph-hash` | `no-change` | states that flows are write-protected, which still holds; names no writer of the line |
| 4 | `docs/config.md` → the `execution.scriptDrivenPlanning` row (*"a setup session, then one headless session per planning node"*) | — | `setup session` | `change` | Task 9 |
| 5 | `docs/flow-graph-walker.md` → **The graph hash.** (*"The first drive of a ledger without one writes it"*), `### The setup row runs first` (*"The setup session stays."*, *"The setup session keeps its own screen"*) and *"A setup session per launch."* | — | `setup session`, `graph-hash` | `change` | Task 9 |
| 6 | `docs/github-integration-research.md` (*"A codespace setup session costs more"*) | — | `setup session` | `no-change` | a codespace's setup, another sense; a dated research record |
| 7 | `docs/remote-execution.md` → the script-driven planning paragraph (*"runs the setup session, then the planning driver"*) | — | `setup session` | `change` | Task 9 |
| 8 | `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` → **The sequence: three sessions in one launch subshell.** and **What parks or pauses the driver, and what it retries.** | — | `setup session`, `SCRIPT-DRIVEN ON THIS LAUNCH`, `graph-hash` | `change` | Task 9 |
| 9 | `plugin/commands/branch-start-plan-autonomous.md` → step `4a.` and `## Context` (*"except on a launch that step 4a ends after setup"*) | — | `SCRIPT-DRIVEN ON THIS LAUNCH`, `step 4a` | `change` | Task 8 |
| 10 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` (*"at its first drive of a ledger that has none"*) and `### 1.4 Creation` (*"A launch whose screen parks** writes nothing to the ledger"*) | — | `first drive of a ledger`, `writes nothing to the ledger`, `graph-hash` | `change` | Task 8 |
| 11 | `plugin/instructions/prompt_injection_screen.md` → *"Under script-driven planning, the run driver's task setup graph runs it again"* (*"after the setup session's"*) | — | `setup session` | `change` | Task 8 |
