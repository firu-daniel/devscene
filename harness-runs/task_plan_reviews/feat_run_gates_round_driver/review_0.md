# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **Story index (`feat_run_gates_round_driver_story_plan.md`) — Scope register: the D6 re-walk reaches ledger rules that are not rows.** I re-walked derivation entry D6 (artifact `harness-runs/lessons.md`, its `##` headings in order, then each rule, under the stated surface list). It reaches these rules, and none of them is a register row:
   - *"A script that edits a file before an operation it can be interrupted in restores the edit on INT, TERM and HUP …"* (`## Unattended control loops`). It is reached through Task 1's sweep of the supervisor's placeholders on `TERM`, which is a sandbox or protection route and a drive's stop. Task 1 traps `TERM` only. That is sound, because the supervisor runs with `HUP` ignored and as a background job that ignores `INT`. The row should record that reason.
   - *"An answered park is archived only once the unit it rules on has landed …"* (`## Unattended control loops`). It is reached through Task 12's `consumed` rule, which covers a park and its answer.
   - *"A shim that makes one engine read a shared contract as another engine does lists the constructs it supports and refuses every other one …"* (`## Ports and parallel implementations`). It is reached through Task 6's lane reader, which ports `run-test-suite.sh --wait`.
   - *"Before code consumes a field of another component's type, read how that type's existing consumers use it, and test with the values its producer actually emits …"* (`## Ports and parallel implementations`). It is reached through Task 6 and Task 9 reading the worker's `.running` and `.verdict`, which is a field another producer writes.
   - *"A feature that ships as 'not yet measured' ships the seam that will measure it …"* (`## Evidence and measurement`). It is reached through the gate-round exemption, which concerns a time estimate or a measured figure.

   Each site would take `no-change`, with its applied-by or reason cell. The plan already satisfies or decides each one, so no site must change for the work to function. Add the five rows. The D6 entry itself needs no widening: its decision rule reaches these sites as written.

2. **Story index (`feat_run_gates_round_driver_story_plan.md`) — `## Context` carries per-task contracts, sits at the word cap, and its `Top risks:` runs past 2–3 sentences.** The command in `task-plan-writer.md` counts exactly 500 words, which is the cap. Some text belongs in the owning per-task files rather than in story-level background:
   - *"through the launcher's new `--stop` form"* — Task 1's flag, which Task 9 consumes.
   - *"Every function node routes `error` and `landed_wrong` to `<ask>`, resuming at itself"* — Task 2's graph contract, which Task 2's file already restates.
   - *"a property of its registration in the row's function table"* — the Task 8 / Task 10 contract.

   Each per-task file already restates these, so no implementer is misled, but the Context has no headroom left. The `Top risks:` paragraph runs to seven sentences; the bullet asks for 2–3. Trim the per-task specifics and tighten `Top risks:`.

3. **`task_9_plan.md` (with `task_12_plan.md`, `task_13_plan.md`) — no channel is stated for the fake launcher to count "the driver's polls".** Task 9 defines `LauncherStep` `pending` as one that writes `.verdict` "after a given number of the driver's polls". Task 13 route 8 plants PAUSE "after the first poll".
   - The planted launcher is a one-shot shell script, and the driver writes nothing per poll, so the script cannot observe a poll count.
   - `run_gate_round`'s `clock` hook is not reachable from `RunGatesFunctions` or `run_gates_row`, so Tasks 12 and 13 cannot use it either.
   - The exact constructor of the `pending` step (its line and count parameters) is stated on neither side, and Tasks 10, 12 and 13 consume it.

   Fix: state the mechanism and the step's signature in Task 9, and restate the signature in Tasks 12 and 13. For example: an immediate verdict when the count is 0; a background writer; or PAUSE planted by the launcher step itself, so that the first poll sees it.

4. **`task_9_plan.md` — a `RecordError` from `read_gate_lane` is not mapped.** Task 6 raises `RecordError` for a `.verdict` that holds no verdict line, and lets an unreadable heartbeat's `OSError` propagate. Task 9 maps only `GateRoundError` to a raise, and Task 10 maps only `GateRoundError` to `Failed("agent", …)`. Where the session's wait form would refuse, which leads to the no-verdict-line `<escalate>`, the driver would end with a fault instead of a function-failure park at `gates`. State that `run_gate_round` turns a `RecordError` (and an unreadable heartbeat) from the lane into a `GateRoundError` naming the file. Add one case for it to `tests/test_gate_round.py`.

## Nice to Have

1. **`task_7_plan.md` / `task_9_plan.md` / `task_10_plan.md` — near-identical names.** The new modules `host/gate_rounds.py` (G.0) and `host/gate_round.py` (G.1) differ by one letter. Their functions `resolve_gate_round` and `run_gate_round` share their names with two of the graph's function names, which `host/run_gates.py` dispatches. Distinct module names, such as `gate_round_resolve.py` and `gate_round_wait.py`, would make imports and review easier to read.
2. **`task_14_plan.md` — the flow name is a literal.** `RUN_GATES_PHASE` spells `"task_run_gates"` as a literal, while every sibling row takes its flow from a `Final` constant (`host/loop_rows.py` → `SKEPTIC_REVIEW_FLOW` and siblings). Consider a `RUN_GATES_FLOW` constant that `host/run_gates_run.py`'s park text and the phase row both import.
