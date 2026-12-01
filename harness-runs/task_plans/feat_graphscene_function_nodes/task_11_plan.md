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
- `devscene-flow-host/src/devscene_flow_host/commands/render.py`
- `devscene-flow-host/tests/test_calls.py` (new), `devscene-flow-host/tests/test_flow_walker.py`, `devscene-flow-host/tests/test_printed_reads.py`, `devscene-flow-host/tests/test_render.py`
- `devscene-flow-host/tests/test_round_gates.py`, `devscene-flow-host/tests/test_walking.py` — existing suites whose expectations the format-6 graph and the step-mode pass-through change; their expected values are rewritten by hand.

**Work:**

- [ ] `host/calls.py`: `pass_calls(walker: Walker, step: Step) -> tuple[Step, tuple[Passage, ...]]`.
  - While `step` is a `Call`, it appends `step.passed` to the carried passages, then sets `step = walker.next(FUNCTIONS[step.function])`.
  - A function `FUNCTIONS` lacks raises `LookupError("the walk is at function '<function>' at node '<node>', which the flow host's function table does not hold")`. The command already turns that into exit `2`.
  - A `Refused` from `next` is returned as it is.
  - The docstring carries *"The rule:"* and *"Deliberately not covered"*, which names running a function.
- [ ] `HostStep` and its producers:
  - **The new field.** `HostStep` gains `carried: tuple[Passage, ...] = ()`, the passages of the calls passed on the way to `action`.
  - **`start` and `next`.** `re_entry.start_walk` and `round_gates.record_outcome` run `pass_calls` on the step the walker returned, under the locks they already hold: the `RefusalStore` lock, then the walk's. They read printed reads for the final action.
  - **The `RoundPassage` clearing.** The revision-findings clearing `round_gates` applies when a result's `passed` carries a `RoundPassage` (`_closed_a_round`) also looks at `carried`.
  - **`current`.** `re_entry.current_step` returns the saved `carried` with the saved action. A saved pending `Call`, left by a run-mode drive, is passed through as `next` would pass it, under the same locks.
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
  - `current` after each re-prints the same bytes.

  `test_printed_reads.py` covers the carried round trip with one passage of each kind, the old record decoding to `()`, and an unknown tag refused. `test_render.py` covers carried lines ahead of the action's own.

  The existing suites, every expected value hand-written from Task 7's graph file, never from the walker's output:
  - `test_round_gates.py`, lines 209 and 467 (`step.action.passed == (RoundPassage("plan_round", 0, "fail"),)`): `step.carried == (RoundPassage("plan_round", 0, "fail"),)` and `step.action.passed == ()`, since `commit_round_fail` → `plan_writer` carries no passage. Line 388: the join's `HostStep` has `carried == (RoundPassage("plan_round", 0, "pass"), LedgerPassage("P1"))` and its action's `passed == ()`; collect the joining `HostStep`, not only its action, to assert it.
  - `test_walking.py`, `test_phases_off_skip_parity_and_qa` and `test_the_ledgers_run_mode_wins_over_phases_on_and_the_argument`: the raw `Walker` from `open_walker` never runs `pass_calls`, so each case walks the `Call` steps itself, recording `done` at each: `walker.next("PASS", node="plan_review")` is `Call` at `commit_round_pass` with `passed == (RoundPassage("plan_round", 0, "pass"), LedgerPassage("P1"))`; then `flip_p1` with `passed == ()`; then, `ui_writer` skipped, `commit_task_plan` with `passed == (SkipPassage("ui_writer", <the case's status>),)`; then `flip_p3` with `passed == ()`; then the `End` at `convergence` with `passed == ()` and the case's `reports` unchanged. The module docstring's "format-5 graph" becomes "format-6 graph".

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_calls.py`, and the same for `tests/test_flow_walker.py`, `tests/test_printed_reads.py`, `tests/test_render.py`, `tests/test_round_gates.py` and `tests/test_walking.py`, each passes.
- `git grep -n 'graphscene\.adapters\|from graphscene\.' -- devscene-flow-host/src/devscene_flow_host/host/printed_reads.py` lists nothing.
- `git diff --name-only` for this task lists nothing under `plugin/`. The cores' step-mode reading is untouched, which is the point of the chosen option.
