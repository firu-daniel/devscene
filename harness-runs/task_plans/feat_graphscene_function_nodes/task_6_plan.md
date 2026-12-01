### Task 6 — Publish the function-node names and document the node contract

**Goal:** Make the function node reachable through GraphScene's public surface, which is the only way `devscene-flow-host` may import it. Prove it end to end as a caller would, importing only from `graphscene`. Write the generic node contract and the format-6 / walk-state-3 shape into `graphscene/README.md`.

**Depends on:** Task 5, which made `start_run` / `continue_run` take `functions: FunctionHost | None` and `call_sink: CallSink | None`, run a `Call` through `FunctionHost.run`, and write `CallRun` rows. Task 5 rests on Tasks 1–4, which declared `FunctionNode`, `FunctionDeclaration`, `Call`, `FunctionHost`, `CallRun`, `CallSink` and `BeforeCall`.

**Where this task stops.** It changes no behaviour. The flow host's use of these names starts at Task 8.

### Targets

- `graphscene/src/graphscene/__init__.py`, `graphscene/src/graphscene/facade/__init__.py`
- `graphscene/tests/test_public_surface.py`
- `graphscene/tests/facade/test_run_mode.py`
- `graphscene/README.md`

**Work:**

- [ ] `__init__.py` in the package root and in `facade/`: import and add to `__all__`, in the same order in both, `BeforeCall`, `Call`, `CallRun`, `CallSink`, `FunctionDeclaration`, `FunctionHost` and `FunctionNode`. Each goes beside the names of its defining module.
- [ ] `test_public_surface.py`: add the seven names to `_EXPECTED` in that order, and to `_DEFINED_IN` against their defining modules (`graphscene.model.hooks`, `graphscene.model.walk_actions`, `graphscene.model.run_control`, `graphscene.model.flow_graph`, `graphscene.model.execution`).
- [ ] `test_run_mode.py`: one case that loads `tests/fixtures/flow_graph/valid_function.json` (Task 3's fixture) through `load_graph_file`. It drives it with `start_run`, an in-test `FunctionHost` and `CallSink`, and the existing in-test executor, importing only from `graphscene`. It asserts:
  - the run reaches the fixture's terminal;
  - the host saw one `Call` with the fixture's `args`;
  - one `CallRun` row was written;
  - the dispatch counter counted only the dispatches.

  The expected values are read off the fixture by hand.
- [ ] `graphscene/README.md`:
  - `## What it is`: the schema row says format 6; the `model/` and `engine/` rows name `FunctionNode`, `Call`, `FunctionHost`, `CallRun` / `CallSink` and `BeforeCall`.
  - The hooks paragraph and the host bullet list gain the function host. Before any walk, `provides` is asked for every hook, then for every declared function. A function node takes `before` / `after` hooks.
  - A new section on the function node states:
    - the declaration;
    - that a call spends no dispatch counter or cap and writes a `CallRun` row;
    - that STOP is always asked and PAUSE is skipped for an `atomicWithPredecessor` node;
    - the closed-round transparency;
    - the failure classes (`infra` only when a retry is safe, `agent` for the step's own failure, `undelivered` a defect);
    - the contract as Task 1's `FunctionHost` docstring states it, cited rather than reworded twice.
  - The walk-state document is version 3.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/test_public_surface.py` and `bash scripts/python-service.sh --package graphscene test tests/facade/test_run_mode.py` each pass.
- `graphscene/README.md` names no DevScene meaning in the new section: no ledger, wrapper, commit, run mode or agent name.

**Deviations from plan:**

- The seven names are not contiguous in `__all__` / `_EXPECTED`: "each goes beside the names of its defining module" was taken to govern placement, so `FunctionDeclaration` follows `HookDeclaration`, `FunctionNode` follows `TerminalNode`, `Call` follows `End`, `FunctionHost` follows `Executor`, `CallRun` / `CallSink` follow `LaunchSink`, and `BeforeCall` follows `AfterRound`, identically in both `__init__.py` files and in `_EXPECTED`. `_DEFINED_IN`'s `flow_graph` slice widened from `_EXPECTED[7:29]` to `_EXPECTED[7:31]`.
- Two in-file edits beyond the listed bullets, both to keep the targets accurate: the package-root docstring names the function-node surface, and `graphscene/README.md` → `## The layers` counts nine model protocols, adding `FunctionHost` and `CallSink`.
