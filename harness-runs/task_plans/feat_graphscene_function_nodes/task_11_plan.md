### Task 11 — Pass planning calls through in step mode with byte-identical output

**Goal:** Keep every session-driven planning flow working unchanged. These flows are supervised, semi-autonomous, and autonomous with `execution.scriptDrivenPlanning` off, and they walk the same graph through `flow-walker.sh` → `devscene-flow-walker`. When the step-mode walk reaches a pending `Call`, the host records that function's step-mode outcome from `FUNCTIONS`, `done`, without running it, and keeps walking. It carries every passage each passed call held into the next printed block. So `start`, `next` and `current` print exactly the bytes they printed for the format-5 graph, and the plugin cores need no edit. This is the maintainer's chosen option, recorded in the story index's `## Context`.

**Depends on:**

- **Task 4.** A pending `Call(node, function, args, counters, closed_round, passed)` is saved with `awaiting: "call"`, recorded by `Walker.next(outcome)`. The route passes its `closed_round` on to the next node.
- **Task 7's graph.** Calls sit after `plan_round`, `ui_review` `PASS`, `ui_writer` `no_ui` and `ui_writer`'s skips.
- **Task 8.** `devscene_flow_host.host.planning_functions.FUNCTIONS: Mapping[str, str]` maps each function name to its step-mode outcome.

**Where this task stops.** Step mode never runs a function: the session makes those commits itself, by the autonomous fork's Overrides 3–6, or not at all, in the supervised flow. The walker's wire grammar, its keys, their order and its actions are unchanged, so nothing is added to `devscene-flow-host/README.md` → `## Differences from flow-walker.sh` for output. The README's description of the pass-through is Task 12's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/calls.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/round_gates.py`, `devscene-flow-host/src/devscene_flow_host/host/re_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/printed_reads.py`
- `devscene-flow-host/src/devscene_flow_host/commands/render.py`, `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_calls.py` (new), `devscene-flow-host/tests/test_flow_walker.py`, `devscene-flow-host/tests/test_printed_reads.py`, `devscene-flow-host/tests/test_render.py`
- `devscene-flow-host/tests/test_round_gates.py`, `devscene-flow-host/tests/test_walking.py`, `devscene-flow-host/tests/test_re_entry.py`, `devscene-flow-host/tests/test_agent_prompts.py` — existing suites that walk the shipped graph past a node the format-6 graph now follows with a function node, or whose expectations the step-mode pass-through changes; their expected values are rewritten by hand.

**Work:**

- [ ] `host/calls.py`:
  - `step_mode_outcome(call: Call) -> str` returns `FUNCTIONS[call.function]`. A function `FUNCTIONS` lacks raises `LookupError("the walk is at function '<function>' at node '<node>', which the flow host's function table does not hold")`. The command already turns that into exit `2`.
  - `pass_calls(walker: Walker, step: Step) -> tuple[Step, tuple[Passage, ...]]`. While `step` is a `Call`, it appends `step.passed` to the carried passages, then sets `step = walker.next(step_mode_outcome(step))`. A `Refused` from `next` is returned as it is.
  - The module imports neither `round_gates` nor `re_entry`, so no import cycle forms: `round_gates` imports `pass_calls` from here, and the command imports `step_mode_outcome`.
  - The docstring carries *"The rule:"* and *"Deliberately not covered"*, which names running a function.
- [ ] `HostStep` and its producers:
  - **The new field.** `HostStep` gains `carried: tuple[Passage, ...] = ()`, the passages of the calls passed on the way to `action`.
  - **`start` and `next`.** `re_entry.start_walk` and `round_gates.record_outcome` run `pass_calls` on the step the walker returned, under the locks they already hold: the `RefusalStore` lock, then the walk's. They read printed reads for the final action.
  - **A carried-in prefix.** `record_outcome` gains a keyword `carried_in: tuple[Passage, ...] = ()`, placed ahead of the passages `pass_calls` carries in the result's `carried` and in the kept printed record. Every existing caller passes none.
  - **The `RoundPassage` clearing.** The revision-findings clearing `round_gates` applies when a result's `passed` carries a `RoundPassage` (`_closed_a_round`) also looks at `carried`, `carried_in` included.
  - **`current_step` is unchanged in kind.** `re_entry.current_step` stays lock-free and writes nothing. It returns the saved action as saved, a pending `Call` included, with the kept `carried` from `PrintedReadsStore`. Its docstring rule *"`current_step` takes no lock and changes nothing"* stays true and is kept. `planning_entry.decide_planning_entry` calls it, and the run-mode driver must see a saved `Call` as a `Call` (Task 10), never as the step after it.
  - **The command's own `current`.** `commands/flow_walker.py` → `_step`, the `current` verb only, calls `current_step` as today. When the returned action is a `Call`, the walk was left there by a run-mode drive, and the command returns `record_outcome(walker, repo_root, branch, step_mode_outcome(call), node=call.node, carried_in=call.passed)`, so the call is passed through under `record_outcome`'s locks, as `next` passes one. Any other action is returned as `current_step` gave it. This is the only place a step-mode `current` writes the walk. The module docstring's list of host entry points stays `open_walker` with `start_walk`, `record_outcome` and `current_step`, and *"The rule:"* gains that `current` over a saved pending `Call` records its step-mode outcome through `record_outcome`, on the command's own path, never `current_step`'s.
- [ ] `printed_reads.py`. The kept printed record, `PrintedReadsStore`, also holds the carried passages, written in the same call and under the same lock as the reads, so `current` re-prints a carried `round:` / `ledger:` / `skip:` line.
  - **The encoding is the host record's own format**, in the style the record already uses for `review_iterations` and `round_counts` (JSON arrays, not objects). A new top-level key `carried` holds a list with one tagged array per passage, in order:
    - a `SkipPassage` is `["skip", <node>, <status>]`;
    - a `RoundPassage` is `["round", <round>, <number>, <verdict>]`;
    - a `LedgerPassage` is `["ledger", <entry>]`.
  - The module docstring states this as the record's own format and makes no claim to match GraphScene's walk-state document. The module imports `SkipPassage`, `RoundPassage`, `LedgerPassage` and `Passage` `from graphscene` only — names already in `graphscene.__all__` — never a `graphscene` submodule, and restates no `graphscene.adapters.walk_json` encoder.
  - A record written before this task, with no `carried` key, decodes as `()`; `_VERSION` stays `1`, and the key check accepts the document keys with or without `carried`. An unknown tag, a wrong arity or a wrong element type is refused through the decoder's existing refusal path; update its refusal list.
- [ ] `commands/render.py`. Wherever a block prints the action's own `passed`, it prints `step.carried` first, then `passed`, through the same `_passed` lines:
  - on a dispatch block;
  - on a set's first block only;
  - on an interrupt;
  - on a stop;
  - on an end.

  A `Call` reaching `render` raises `ValueError`, as any unknown action does. Update the docstring rule.
- [ ] Tests. `test_calls.py` covers `pass_calls` over a planted function graph: one call, two chained calls, a refusal, and an unknown function with its exact text. `test_flow_walker.py` drives the command over the shipped graph and compares stdout with literal blocks hand-written from the format-5 grammar:
  - a `FAIL` round prints the `plan_writer` `revision` block with its `round: 1 FAIL` and `arg.findings_file:` lines;
  - a `PASS` round prints the `ui_writer` block with `round: 1 PASS` and `ledger: P1`;
  - `ui_review` `PASS` prints the `convergence` end block with `report: ui_test passed` and `ledger: P2`;
  - `current` after each re-prints the same bytes;
  - a walk left at a pending `Call` at `commit_round_fail` (planted by walking the raw `Walker` from `open_walker` to it, as a run-mode drive halted by STOP leaves it): `current` prints the same `plan_writer` `revision` block, with its `round: 1 FAIL` line, as the `FAIL`-round case, and a second `current` re-prints the same bytes. The planted checkout's `git rev-parse HEAD` is the same before and after: step mode runs no function.

  `test_re_entry.py`:
  - a new case: `current_step` over the same walk saved at a pending `Call` at `commit_round_fail` returns a `HostStep` whose `action` is that `Call`, and leaves the walk state file and the refusal file byte-identical, as `test_current_during_a_refusal_wait_leaves_the_refused_gate_out` asserts them;
  - `test_a_lost_walk_opens_only_the_missing_gate_at_counter_0`: `walker.next("PASS", "architecture_review", "x")` is now a `Call` at `commit_round_fail` with `counters == {"iteration": 1}`; the case then records `walker.next("done", "commit_round_fail")` and asserts the `Dispatch` at `plan_writer` with `counters == {"iteration": 1}`, as before.

  `test_agent_prompts.py`, where the raw `Walker` never runs `pass_calls`, so each case walks the `Call` steps itself, recording `done` at each:
  - `_walk_to_revision`: `walker.next("FAIL", node="plan_review", detail=_PLAN_FINDINGS)` is a `Call` at `commit_round_fail`; `walker.next("done", node="commit_round_fail")` is the `revision` `Dispatch` it returns. The expected `_WRITER_REVISION` is unchanged, since the call passes the closed round on.
  - `test_a_reviewer_outside_a_round_takes_its_next_review_index`: `walker.next("PASS", node="plan_review")` is a `Call` at `commit_round_pass`, then `done` gives a `Call` at `flip_p1`, then `done` gives the `ui_writer` `Dispatch`. `walker.next("returned")` is still the `ui_review` `Dispatch`, and both expected prompts are unchanged.

  `test_printed_reads.py` covers the carried round trip with one passage of each kind, the old record decoding to `()`, and an unknown tag refused. `test_render.py` covers carried lines ahead of the action's own.

  The existing suites, every expected value hand-written from Task 7's graph file, never from the walker's output:
  - `test_round_gates.py`, lines 209 and 467 (`step.action.passed == (RoundPassage("plan_round", 0, "fail"),)`): `step.carried == (RoundPassage("plan_round", 0, "fail"),)` and `step.action.passed == ()`, since `commit_round_fail` → `plan_writer` carries no passage. Line 388: the join's `HostStep` has `carried == (RoundPassage("plan_round", 0, "pass"), LedgerPassage("P1"))` and its action's `passed == ()`; collect the joining `HostStep`, not only its action, to assert it.
  - `test_walking.py`, `test_phases_off_skip_parity_and_qa` and `test_the_ledgers_run_mode_wins_over_phases_on_and_the_argument`: the raw `Walker` from `open_walker` never runs `pass_calls`, so each case walks the `Call` steps itself, recording `done` at each: `walker.next("PASS", node="plan_review")` is `Call` at `commit_round_pass` with `passed == (RoundPassage("plan_round", 0, "pass"), LedgerPassage("P1"))`; then `flip_p1` with `passed == ()`; then, `ui_writer` skipped, `commit_task_plan` with `passed == (SkipPassage("ui_writer", <the case's status>),)`; then `flip_p3` with `passed == ()`; then the `End` at `convergence` with `passed == ()` and the case's `reports` unchanged. The module docstring's "format-5 graph" becomes "format-6 graph".

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_calls.py`, and the same for `tests/test_flow_walker.py`, `tests/test_printed_reads.py`, `tests/test_render.py`, `tests/test_round_gates.py`, `tests/test_walking.py`, `tests/test_re_entry.py` and `tests/test_agent_prompts.py`, each passes.
- Closure over the suites that walk the shipped graph with the raw `Walker`: `git grep -l -E 'walker\.next\(' -- devscene-flow-host/tests` intersected with `git grep -l task_plan_writing.graph.json -- devscene-flow-host/tests` lists only suites that are a target of this task, `tests/test_planning_entry.py` (Task 10's), `tests/test_predicates.py` (whose one raw `next` is refused before any join).
- `git grep -n 'with_locks\|\.lock()' -- devscene-flow-host/src/devscene_flow_host/host/re_entry.py` lists only `start_walk`'s lines: `current_step` takes none.
- `git grep -n 'graphscene\.adapters\|from graphscene\.' -- devscene-flow-host/src/devscene_flow_host/host/printed_reads.py` lists nothing.
- `git diff --name-only` for this task lists nothing under `plugin/`. The cores' step-mode reading is untouched, which is the point of the chosen option.

**Deviations from plan:**

- The plan's `test_flow_walker.py` cases name `round: 1 FAIL` and `round: 1 PASS`. Under the format-5 grammar the suite already pins, a walk started fresh closes round `0` first and prints `round: 0 FAIL` / `round: 0 PASS` (`test_a_fail_round_reaches_the_writers_revision_with_its_files`, `test_the_repro_walk_end_to_end`). Implemented with `round: 0 …`, which is what "byte-identical" requires.
- `PrintedReadsStore` keeps `PrintedReads` unchanged. It gains `write(reads, carried=())` and `read_record() -> (PrintedReads, carried) | None`, and `read()` returns only the reads, so `current_step` gets both from one file read without taking a lock. The writer always emits `"carried": []`, so the exact-bytes case `test_the_written_document_has_the_stated_shape` now ends `, "carried": []}`; a record with no `carried` key still decodes as `()`.
- If `pass_calls` gets a `Refused` partway through the calls, `record_outcome` returns `HostStep(Refused)`. The walk stays saved at that call, and the refusal record has already been settled by `_record`. `start_walk` has already cleared the refusal and findings records by that point, and its printed reads stay as they were (`re_entry.py` → *"Deliberately not covered"*). The plan did not say what happens here. Every function on the shipped graph declares `done`, so the case is reached only by a graph that leaves a function out of `FUNCTIONS`, which raises `LookupError` first.
- An unknown function's `LookupError` reaches `flow_walker.failure` as `internal error: LookupError: …`, still exit `2`, as the plan says.
