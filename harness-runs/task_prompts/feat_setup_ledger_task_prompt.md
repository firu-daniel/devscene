`feat_setup_ledger` moves the task engine's flow-progress ledger creation out of the setup session and into the run driver's setup graph, `task_setup`. What moves:

- the ledger written from `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`;
- its top block (`phases:`, `remote-skipped:`, `- graph-hash:`);
- the `[-]` entries seeded from config or from the remote job;
- `P0`.

It also puts the ledger node ahead of the screen.

It is the last of the three setup items in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*): **Launch preflight** (done), **Prompt-injection screen** (done), **Ledger creation**. Once it lands, the setup session has nothing left that only it does, so the watcher stops launching it.

It depends on `chore_remove_run_mode`. With the run mode gone, writing the ledger reads nothing from the task prompt.

## Decided

- **Both levels; the ledger picks the next phase; a graph change parks the run; loop budgets come from the round files; a landed commit or push is never reverted; GraphScene stays provider-neutral and flow-neutral** (the run-phases plan → **Driver shape**; built by `feat_phase_driver`, merged as *feat: phase driver*).
- **Function nodes:** a single effect, idempotent, and a check of whether the effect already happened before acting. A step with two effects is two nodes. _Exception (decided 2026-12-04):_ related effects stay one node when a failure partway would leave a state that can be neither reverted nor re-run without duplicating the effect or misbehaving. The node is then one action with ordered sub-steps that converge on a re-run. Example: the screen's `park` (write the park, archive the questions, remove the answers). It does not cover effects that can be checked one by one: a commit and its push stay two nodes.
- **One agent dispatch per node** (decided 2026-12-01).
- **Setup is one graph, `task_setup`**, which this item extends rather than chaining a second graph (`host/phases.py` → `SETUP_TABLES`).
- **The ledger node writes the `- graph-hash:` line**, replacing the run driver's first-drive write. The hash must be the gate's digest, which covers the setup graphs together with the phase table's (`table_graph_files(setup + table)`). Otherwise every first drive parks on a false graph change.
- **Ledger first** (decided 2026-12-04). The ledger node runs before the screen. Once the run mode is removed, the ledger is written from the `§1.3` template and config only, so nothing taken from the task prompt is written before the screen. The screen's nodes stay as merged, and `record_screened` finds its ledger. Screen first was set aside: it would need a record `plan` can read before the ledger exists, and a node writing the results in afterwards.
- **The setup session goes on this branch.** The watcher's launch shrinks to the driver, then the engine session.

## Done by `feat_setup_screen` (merged as *feat: setup screen*)

- **The screen's nodes in `task_setup`**, after `check_task_prompt`: `screen_plan` → `screen_review` (one `prompt-injection-reviewer` dispatch per file) → `screen_verdict` → `record_screened` → `commit_screened` → back to `screen_plan`. A `plan: unsafe` goes to `screen_park`, and a `plan: clear` goes to `commit_rescreened`, then `setup_done`.
- **The screened record lives in the ledger.** `record_screened` (`host/screen_record.py` → `append_screened_line`) appends each `SAFE` pair as a `  - screened:` line under `P0`, and `prompt-injection-screen.sh plan` reads what is already screened back from those lines. With no ledger, `append_screened_line` raises a `RecordError`, which parks. If the ledger has no `P0` line, it inserts `- [x] P0.` first. It never changes the mark of a `P0` line already there. `commit_screened` commits it as `ledger-flip --entry P0`.
- **Check 15 is unchanged.** The setup row owns no ledger id and its graph routes no ledger edge. Writing `P0` is a node's effect, not a ledger tick.
- **`run_setup` dispatches** and creates `<stateDir>/.dispatch_counter` when it is absent.
- **The gate stays after the setup rows.** The drive order is: setup rows, then `require_ledger`, then the graph-change gate, then the phase rows (`host/engine_run.py` → `run_engine`).
- **The setup session kept its own screen**, so a launch screens up to three times: the setup session, the driver, then the engine session (step 4 of `/devscene:branch-start-plan-autonomous`, which the engine session runs again).
- **Pins and the watcher reset stay deferred** to the first phase row whose graph commits (`docs/flow-graph-walker.md` → **Changed 2026-12-03 (`feat_setup_screen`)**).

## Leads

_Starting points from the research, not requirements. The planning session decides what holds._

- **`P0`'s mark.** The ledger is written before the screen, with `P0` seeded `[ ]`. `record_screened` keeps an existing mark, so `P0` needs flipping to `[x]` once the screen passes. Possibly the template seeds `P0` with no mark, or the flip is its own node.
- **The gate's place.** The gate needs a ledger, and on a fresh launch there is no recorded hash to compare against, so it only matters on a resume. With a paid dispatch now in the setup graph, a changed setup graph runs its screen before the run parks on the graph-change question. Possibly the gate moves to just after the ledger node, before the screen. Today's "no line recorded: record and commit" path (`host/graph_change.py`) may then go, since the ledger node always writes the line.
- **What the setup session does today** (`/devscene:branch-start-plan-autonomous` steps 1–4 and 4a), so that nothing is lost when the watcher stops launching it:

  | Setup session | In the driver |
  |---|---|
  | Global kill switch, branch | `run_engine`'s kill-switch, STOP and branch checks |
  | Task prompt present | `check_task_prompt` |
  | Prompt-injection screen | the `screen_*` nodes |
  | Ledger, its top block, seeded `[-]`, `P0` | this item |
  | `.dispatch_counter` as a side effect | `run_setup` |

  Check whether the session does anything else that a later reader relies on (the watcher's exit classification, `PAUSE_ACK`, the heartbeat).
- **The watcher's launch.** Today the driver runs only after a zero setup-session exit with no `PAUSE_ACK`, no unanswered top-level question and a ledger on disk; otherwise the setup session's own exit is classified (`docs/watcher.md` → **The sequence: three sessions in one launch subshell.**; `autonomous-watcher.sh` → `planning_driver_run`). Once the session goes, those conditions and the `PLANNING IS SCRIPT-DRIVEN ON THIS LAUNCH` clause (step 4a) change with it, along with the tests that plant a setup session (`cli/test/watcher-planning-driver.test.mjs`).
- **The ledger's `## Run mode` heading can be renamed.** `chore_remove_run_mode` (merged as *chore: remove run mode*) kept it only so ledgers written before that branch kept working: the graph-change gate (`host/graph_change.py` → `write_graph_hash`) and the hash reader (`records/ledger.py` → `read_recorded_graph_hash`) both look for it. The run-phases work is unreleased, so old ledgers are not a case to design for. Possibly the ledger node writes the block under a heading that fits what it now holds, and its readers change with it.
- **The compatibility code for pre-removal ledgers can go.** With the ledger node as the only writer, these exist only for ledgers written before the run mode was removed: the predicate `ledger_<p1|p2|p3>_skipped` (`host/predicates.py`) and the `ui_writer` skip in `flows/task_plan_writing.graph.json` that routes an old `[-] P2` to `commit_task_plan`; the `seeded-skipped` hand-off line and the generic "skipped — seeded `[-]` at ledger creation" disclosure arm in the cores; the readers' tolerance of leftover `Source:`, `- skipped:` and `- ignored:` lines; and the tests that pin them. The same goes for the gate's "no line recorded: record and commit" path once the ledger node always writes the hash.
- **The ledger commit.** The session commits the new ledger as `chore: Add flow-progress ledger for <branch>`. As a node, that is a write and then a commit, each checked before it acts, and the commit can be checked on its own, so it is two nodes. Possibly the graph-hash line goes in that same first write, so a fresh run commits once.
- **The engine session's screen.** It runs step 4 again, screen included. It normally finds every file already recorded, so it costs a script call and no dispatch. Possibly it is skipped when the driver launched the session, or it stays until Phase A moves to the driver.
- **Reuse across engines.** The user-review engine re-seeds its ledger every round, and the docs engine has its own. Build the ledger node so that the engine is a parameter; their own setup rows are not this branch's.
- **Self-adopted copies** under `scripts/` stay byte-identical to `cli/templates/scripts/`.
- **Owed real-run checks:**
  - A fresh launch, with no setup session, writes and commits the ledger and its hash, screens, and plans.
  - A resume finds the ledger and re-screens nothing unchanged.
  - A flagged prompt on a fresh launch parks once and resumes after an edit and an answer.
  - A run paused before this branch parks once on the graph-change question.
- **Not this branch's work:** the run mode (`chore_remove_run_mode`), the user-review and docs engines' setup rows, the terminal path.



