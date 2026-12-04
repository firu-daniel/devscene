`chore_remove_run_mode` removes the task prompt's `### Run mode` section from every flow. That covers the `grep` that finds it, `plugin/instructions/run_mode_instructions.md`, the `📌 Run mode:` disclosure line and every `[-]` a phase gets because a prompt asked for it. After this branch, what a run skips comes only from sources the person launching it controls: `devscene.config.json` → `phases.*`, and the remote job's `remote-skipped:`, which comes from the launch prompt's remote-job clause, not from the task prompt.

It is the next item in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*). It goes ahead of **Ledger creation**, which then writes the ledger with nothing read from the task prompt.

## Why

The task prompt is the input the harness treats as untrusted: the prompt-injection screen exists for it. The run mode is the one place where that input decides which reviewers run. Its directive set is closed and only switches phases off (`parity`, `architecture`, `qa`, `docs`). A safety floor bars everything else, and every skip is recorded and disclosed, so it cannot do silent damage. But a line that switches off the architecture review is a legitimate-looking directive, not an injection pattern, so the screen has no reason to flag it. Three of the four ids already have a config switch (`phases.parity`, `phases.qa`, `phases.docs`). `architecture` has none, so the review that only a prompt can switch off is the layering review.

The run mode was added for one case: skipping the parity reviewer while the harness was being extracted from the project it started in, where there was nothing to compare against. Config covers that case.

Removing it also removes the last judgement call in setup. The run-phases plan had decided a fixed run-mode format for a script to parse, with a pre-launch warning, because the one real run mode on record is prose that a strict format would not parse. None of that is needed once the section is gone.

## Decided

- **The run mode is removed, not given a fixed format** (decided 2026-12-04). The run-phases plan's fixed-format parse and its pre-launch warning go with it.
- **A run's skips come only from what the launcher controls:** `phases.*` in `devscene.config.json`, and `remote-skipped:` for a remote job.
- **The architecture review stays always on** (decided 2026-12-04): no `phases.architecture` switch is added, so nothing can skip it once the run mode is gone.

## Leads

_Starting points, not requirements. The planning session decides what holds._

- **The footprint.** Run-mode mentions are spread across:
  - **plugin:** `run_mode_instructions.md`; every engine command, autonomous and semi-autonomous; `autonomous_pause_and_ledger.md` (the `## Run mode` block in `### 1.3 Templates`, the `[-]` seeding in `### 1.4 Creation`, and a `[-]`'s provenance); the planning and orchestration cores and forks; `untrusted_input.md`, which carves the run mode's authority out of task data; `mode_contract.md`; `prompt_injection_screen.md`; `improvement_observations_instructions.md`; `docs/AUTONOMOUS_FLOW.md`.
  - **cli templates:** the walker's `fw_run_mode_skipped` (`lib/flow-walker-gates.sh`), `flows/task_plan_writing.graph.json`, the state-dir `flow_progress/README.md`, and their tests.
  - **devscene-flow-host:** `records/ledger.py` (`read_run_mode`, `RunModeUnresolved`), `host/predicates.py`, `host/phases.py`, `host/graph_change.py`, `host/run_exits.py` and others.
  - `graphscene/` also uses the term "run mode", for GraphScene's own execution mode. That is a different thing; leave it alone.
- **The ledger's `## Run mode` block.** Possibly it keeps `phases:`, `remote-skipped:` and `- graph-hash:` and loses `skipped:`. The heading may want a new name, since it no longer records a run mode, but the graph-change gate and the walker's gates read it, so a rename changes every reader. A ledger written before this branch and resumed after it may carry `skipped: <ids>`. Its `[-]` entries are already on disk, so possibly it keeps them rather than faulting.
- **Disclosure.** The Done summary and the branch statistics carry a `📌 Run mode:` line. A skipped phase still needs its reason shown: `phases.*` or the remote job.
- **A prompt that still has a `### Run mode` section** is ordinary task text after this branch. Possibly a check warns that it is ignored, so an author does not believe a phase was skipped.
- **The run-phases plan's `- entry: supervised` run-mode key** (decided 2026-12-01, not built) goes with the run mode. A prompt that must run from a terminal could later come back as a launch option outside the prompt; that is not this branch's work.
- **Every engine.** The user-review engine has a run-mode preflight (its task prompt may be absent), and the docs engine and the semi-autonomous and supervised flows read the section too.
- **Self-adopted copies** under `scripts/` stay byte-identical to `cli/templates/scripts/`.
- **Owed real-run checks:**
  - With config phases off, a fresh launch seeds the same `[-]` entries as before.
  - A prompt with a `### Run mode` section runs every phase that config allows.
  - A run paused before this branch resumes after it with its skips intact.
- **Not this branch's work:** moving ledger creation into the run driver (**Ledger creation**), and removing the setup session.


