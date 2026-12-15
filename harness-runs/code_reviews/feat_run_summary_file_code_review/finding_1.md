### 1. The run driver drops a reviewer's `corpus_staleness` whenever the same return also carries questions

**File:** `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` (`NodeSessions._record_report`, and its call in `NodeSessions._observe`: "self._record_report(launch.agent, result.outcome, paired[1].return_document)")
**Class:** Wrong behaviour
**Failure:** If `branch-reviewer` on the driver's code-review row returns `{"outcome": "returned", "questions": [...], "corpus_staleness": ["stale-rule: …"]}`, the loop re-routes the result as `Completed("questions")` and `_record_report` records nothing. The entry never reaches `<state_dir>/run_summaries/<branch>_reports.json`, so the run summary's `### Owed after branch merge` section omits it. The in-session route (`plugin/instructions/run_reports.md` → `## Recording a report` step 1) records that same return.

`_record_report` checks the **graph's** routing outcome (`result.outcome`) against `records/run_reports.py` → `REPORTING_OUTCOMES`. It does not check the outcome the agent returned. `host/loop_prompts.py` rewrites any `returned` (branch-reviewer) or `PASS`/`FAIL` (skeptic-reviewer) result that carries questions into `Completed("questions", …)`. Neither reviewer's schema has a `questions` outcome (`plugin/schemas/branch-reviewer.return.json`, `plugin/schemas/skeptic-reviewer.return.json`), so on the driver every reviewer return carrying questions is treated as non-reporting, and its staleness entries are silently lost.

The two writing routes therefore disagree on the same return:

- `records/run_reports.py`'s docstring says `REPORTING_OUTCOMES` is the one table "for both writing routes".
- `commands/run_summary.py` → `_entries` tests the return document's own `outcome` field.
- The task prompt's done-when requires "A `branch-reviewer` or `skeptic-reviewer` staleness entry reaches the owed-after-merge section, on the driver's review rows and in the engine session".

A return with questions is exactly the one that parks the run. Nothing guarantees the answer re-dispatch repeats the entry. Task 5's recorded assumption (`harness-runs/task_plans/feat_run_summary_file/task_5_plan.md`, "the outcome tested against the recorded set is the `Launch`'s `Completed` outcome … Reversible by reading the document's own `outcome` instead") is where the divergence was settled. The test `devscene-flow-host/tests/test_node_sessions.py` → `test_a_return_outside_the_recorded_ones_records_nothing`, case `id="questions"`, pins the wrong behaviour.

Confirmed by reading only: the rewrite in `host/loop_prompts.py`'s docstring ("questions then make either `Completed(\"questions\", <detail>)`"), the two schemas' outcome constants, and the pinned test case above. No probe was run.

**Fix:**

1. In `devscene-flow-host/src/devscene_flow_host/records/run_reports.py`, add beside the other keys:

   ```python
   OUTCOME_KEY: Final = "outcome"
   ```

2. In `devscene-flow-host/src/devscene_flow_host/commands/run_summary.py`, delete the local `OUTCOME_KEY: Final = "outcome"` and add `OUTCOME_KEY` to the existing `from devscene_flow_host.records.run_reports import (…)` list.

3. In `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`, add `OUTCOME_KEY` to the `records.run_reports` import, and replace `_record_report` with a version that reads the document's own outcome:

   ```python
   def _record_report(self, agent: str, document: Mapping[str, object] | None) -> None:
       target = self._run_reports
       if target is None or document is None:
           return
       outcome = document.get(OUTCOME_KEY)
       if not isinstance(outcome, str) or outcome not in REPORTING_OUTCOMES.get(agent, frozenset()):
           return
       reported = document.get(CORPUS_STALENESS_KEY)
       entries = (
           [item for item in reported if isinstance(item, str)]
           if isinstance(reported, list)
           else []
       )
       try:
           record_report(
               target.repo_root, target.state_dir, target.branch, agent, entries, target.needles
           )
       except (RecordError, OSError, ValueError) as error:
           self._narrate(NOT_RECORDED_PREFIX + one_line(str(error)))
   ```

   and change its call in `_observe` to:

   ```python
   if isinstance(result, Completed) and paired is not None:
       self._record_report(launch.agent, paired[1].return_document)
   ```

4. In the module docstring of `node_sessions.py`, replace "when its agent and outcome are a `records/run_reports.py` → `REPORTING_OUTCOMES` pair" with "when its agent and the return document's own `outcome` are a `records/run_reports.py` → `REPORTING_OUTCOMES` pair, so a return the loop re-routed as `questions` is still recorded".

5. In `devscene-flow-host/tests/test_node_sessions.py`:
   - Remove the `id="questions"` case from `test_a_return_outside_the_recorded_ones_records_nothing`. The `blocker`, `unrecorded-agent`, `failed` and `no-document` cases stay.
   - Add a parametrized test `test_a_return_rerouted_as_questions_is_still_recorded` with two cases:
     - `("branch-reviewer", {"outcome": "returned", "questions": ["q"], "corpus_staleness": ["stale-rule: a"]})`
     - `("skeptic-reviewer", {"outcome": "FAIL", "questions": ["q"], "corpus_staleness": ["stale-rule: a"]})`

     Each passes `Completed("questions")` through `_returned`. Each asserts `_record(tmp_path) == {"reports": {agent: {"corpus_staleness": ["stale-rule: a"], "returns": 1}}}` and that no narrated line starts with `run-reports:`. The expected values are literals, as the suite's existing cases are.

Verify with the one test file this fix edits:

```
bash scripts/python-service.sh --package devscene-flow-host test tests/test_node_sessions.py
```
