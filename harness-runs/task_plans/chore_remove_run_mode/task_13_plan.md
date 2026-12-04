### Task 13 — Remove the run-mode predicate from the predicate host and `open_walker`

**Goal:** `HarnessPredicateHost` answers two predicate patterns:
- `phase_<p>_off`, read from `devscene.config.json` → `phases`;
- `ledger_<p1|p2|p3>_skipped`, Task 19's, read from the flow-progress ledger's planning marks.

It no longer reads the ledger's `## Run mode` block. `open_walker` loses its `skipped` keyword. A name such as `run_mode_skips_parity` becomes an ordinary unknown predicate, refused with the host's existing "is not a predicate the harness answers" reason.

**Depends on:**
- Task 19, which added `LEDGER_SKIPPED_PREDICATE` and its branch of `_resolve`. This task keeps both unchanged.
- Task 1, whose planning graph asks no `run_mode_skips_*` predicate, and asks `ledger_p2_skipped` for `ui_writer`.
- Task 11, which stopped `commands/flow_walker.py` passing `skipped=`.
- Task 12, which removed `core_agreement.py`'s import of `RUN_MODE_PREDICATE` and the `skipped=` keyword from the `open_walker` calls in `test_agent_prompts.py`, `test_re_entry.py` and `test_round_gates.py`. Task 11 removed it from `test_flow_walker.py`.

The only remaining users of either are this task's own two suites.

**Where this task stops.** `records/ledger.py`'s `read_run_mode`, `RunMode`, `RunModeUnresolved` and `parse_skipped` lose their last caller here. Task 15 deletes them, and this task leaves them in place. The README's **Predicates.** paragraph is Task 16's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/predicates.py`
- `devscene-flow-host/src/devscene_flow_host/host/walking.py`
- `devscene-flow-host/tests/test_predicates.py`
- `devscene-flow-host/tests/test_walking.py`

**Work:**

- [ ] **`host/predicates.py`.**
  - Delete `RUN_MODE_PREDICATE`, the run-mode branch of `_resolve`, the `skipped` constructor keyword and `self._skipped`. From the `records.ledger` import, delete only `RunModeUnresolved` and `read_run_mode`, and keep the names Task 19's branch uses (`PLANNING_ENTRIES`, `SKIPPED_VALUE`, `ledger_path`, `read_planning_marks`).
  - Keep `LEDGER_SKIPPED_PREDICATE` and its branch of `_resolve` unchanged.
  - Rewrite the module docstring's rule:
    - a predicate is answered only by two patterns. `phase_<p>_off` is answered from `phases.<p>`, as `hr_phase_enabled` / `fw_phase_on` read it. `ledger_<entry>_skipped` is answered from the ledger's planning marks, and is false when no ledger exists;
    - every other name, and an unresolvable phase, is `None`, which the walk refuses;
    - both records are re-read on every call, so a mark written mid-walk is seen at the next arrival;
    - `last_refusal` is unchanged.
- [ ] **`host/walking.py`.** `open_walker(repo_root: Path, branch: str, graph: FlowGraph) -> Walker` builds `HarnessPredicateHost(repo_root, branch)`. Its docstring's rule stays: it asks a host that re-reads the records on every arrival, which are now the configuration and the ledger's planning marks.
- [ ] **`tests/test_predicates.py`.**
  - Delete `_RUN_MODE_PREDICATES` and the cases that drive them: the ledger-wins case, the `skipped="none"` case, the no-ledger-no-argument refusal, the run-mode refusal case, and `test_a_refused_walk_leaves_the_run_mode_reason_on_the_host`.
  - Re-point `test_the_records_are_re_read_on_every_call` at the configuration, and keep its name: `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` cites it as the case asserting that the records are re-read on every arrival. The case:
    - plants `{"qa": True}` with `_plant_config` and asserts `host.answer("phase_qa_off", "ui_writer") is False`;
    - re-plants `{"qa": False}` on the same `tmp_path`, with the same host, and asserts `host.answer("phase_qa_off", "ui_writer") is True`;
    - passes no `skipped=` keyword.
    
    Its expected values come from the rule, not from a run. A host that cached its configuration at construction fails it. Keep Task 19's ledger re-read case beside it unchanged.
  - Add one case: `run_mode_skips_parity` is answered `None`, with the reason `"'run_mode_skips_parity' is not a predicate the harness answers"`. That text is `_resolve`'s fallback string.
  - Add one case showing a ledger whose `## Run mode` block carries `- skipped: parity` changes no `phase_parity_off` answer.
  - Keep, and re-point if needed, a case showing a refused walk leaves its reason on the host. Use a `phases.parity` value `read_config` resolves to `None` (`records/config.py` → `_phase` names which values those are), with the reason `cannot resolve phases.parity in <root>/devscene.config.json`.
  - Keep Task 19's `ledger_p2_skipped` cases unchanged.
  - Restate the module docstring to match, and drop every `skipped=` keyword.
- [ ] **`tests/test_walking.py`.**
  - Replace `test_the_ledgers_run_mode_wins_over_phases_on_and_the_argument` with a case where a planted ledger carrying `- skipped: parity, qa` and no `- [-] P2.` entry, with `phases.parity` and `phases.qa` true, skips nothing. `business_parity_review` and `ui_writer` are dispatched, and no `SkipPassage` or report carries `passed-by-exclusion` or `run-mode-skipped`.
  - Re-point `test_an_unanswerable_predicate_refuses_and_writes_nothing` at an unresolvable `phases.parity` (as above). Its expected `Refused` names `phase_parity_off` for `business_parity_review`, and `refusal_reason("phase_parity_off")` returns the config reason. Drop `_UNANSWERED_LEDGER_REASON` if nothing else uses it.
  - Drop every `skipped="none"`, and change the module docstring's "phases and the run mode decide each skip" to "phases decide each skip".
  - Write every expected value from the graph and the host's rules, never from a run's output.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_predicates.py` passes. This task edits that file.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_walking.py` passes. This task edits that file.
- `git grep -n -e RUN_MODE_PREDICATE -e read_run_mode -e 'skipped="' -e 'skipped=None' -e 'skipped=invocation' -- devscene-flow-host/src/devscene_flow_host/host devscene-flow-host/src/devscene_flow_host/commands devscene-flow-host/tests` prints nothing outside `devscene-flow-host/tests/test_ledger.py` (Task 15's) and `host/run_exits.py` (Task 14's). `test_store.py`'s `skipped={}` is GraphScene's walk-state field, and this pattern does not reach it.
