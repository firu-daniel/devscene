### 2. State the reporter/outcome table and the reporter constants once, in `records/run_reports.py`

**Site:** `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` → `RECORDED_OUTCOMES`, and `devscene-flow-host/src/devscene_flow_host/commands/run_summary.py` → `REPORTING_OUTCOMES`. Also `host/node_sessions.py` → `PLAN_WRITER_AGENT: Final = "task-plan-writer"` and `STALENESS_FIELD: Final = "corpus_staleness"`, beside `records/run_reports.py` → `PLAN_WRITER` and `CORPUS_STALENESS_KEY`.

**Grade:** Should Fix. The two copies agree today, so no run gives a wrong result yet, and the failure sentence cannot be completed.

**Problem.** The rule "which agent's return, under which outcome, carries a run report" is written twice, as two separately typed tables:
- `host/node_sessions.py` → `RECORDED_OUTCOMES` serves the driver route: `PLAN_WRITER: frozenset({"returned"})`, `BRANCH_REVIEWER: frozenset({"returned"})`, `SKEPTIC_REVIEWER: frozenset({"PASS", "FAIL"})`.
- `commands/run_summary.py` → `REPORTING_OUTCOMES` serves the `report` verb: the same three rows, as tuples.

The story index's Context says *"Both routes reach one record"*. The rule deciding what reaches that record should therefore have one owner. The rule-source documents give that owner two ways:
- `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: *"fixed in-record literals are module-level `Final` constants in the module that reads or writes them, and another module imports them from there."*
- `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one."*

The record's module is `records/run_reports.py`, which already owns `REPORTERS` and `REVIEWERS`. The second copy has a concrete risk. `commands/run_summary.py` takes `<agent>` from `REPORTERS`, then indexes `REPORTING_OUTCOMES[agent]` with no default. So a reporter added to `REPORTERS` but not to this table fails as an internal error, while the driver route skips that reporter silently.

The same doubling holds for two names `host/node_sessions.py` uses:
- `PLAN_WRITER_AGENT` repeats `records/run_reports.py` → `PLAN_WRITER`, which `node_sessions.py` now also imports;
- `STALENESS_FIELD` repeats `records/run_reports.py` → `CORPUS_STALENESS_KEY`.

So one module now carries two names for each of these values.

**Fix.**
1. In `devscene-flow-host/src/devscene_flow_host/records/run_reports.py`, add one table beside `REPORTERS`:
   - `REPORTING_OUTCOMES: Final[Mapping[str, frozenset[str]]] = MappingProxyType({PLAN_WRITER: frozenset({"returned"}), BRANCH_REVIEWER: frozenset({"returned"}), SKEPTIC_REVIEWER: frozenset({"PASS", "FAIL"})})`
   - Its keys must equal `REPORTERS`. State that in the module docstring's rule.
2. In `commands/run_summary.py`, delete the local `REPORTING_OUTCOMES` and import it from `records/run_reports.py`. The membership test `outcome not in REPORTING_OUTCOMES[agent]` works unchanged on a `frozenset`.
3. In `host/node_sessions.py`:
   - delete `RECORDED_OUTCOMES` and use the imported `REPORTING_OUTCOMES` in `_record_report`, as `REPORTING_OUTCOMES.get(agent, frozenset())`;
   - replace `PLAN_WRITER_AGENT` with the imported `PLAN_WRITER`, and `STALENESS_FIELD` with an imported `CORPUS_STALENESS_KEY`;
   - update the module docstring's references to the removed names.
4. Repoint any test import of the removed names (`RECORDED_OUTCOMES`, `PLAN_WRITER_AGENT`, `STALENESS_FIELD`) to the `records/run_reports.py` names.
