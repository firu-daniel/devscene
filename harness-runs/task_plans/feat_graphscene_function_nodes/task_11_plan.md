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
- [ ] `printed_reads.py`. The kept printed record, `PrintedReadsStore`, also holds the carried passages, written in the same call and under the same lock as the reads. Each passage is encoded as GraphScene's walk-state document encodes one (`kind` first), so `current` re-prints a carried `round:` / `ledger:` / `skip:` line. A record written before this task, with no carried key, decodes as `()`. Update the decoder's refusal list.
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

  `test_printed_reads.py` covers the carried round trip and the old record decoding to `()`. `test_render.py` covers carried lines ahead of the action's own.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_calls.py`, and the same for `tests/test_flow_walker.py`, `tests/test_printed_reads.py` and `tests/test_render.py`, each passes.
- `git diff --name-only` for this task lists nothing under `plugin/`. The cores' step-mode reading is untouched, which is the point of the chosen option.
